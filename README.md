# Hotel Booking Demand – Exploratory Data Analysis

[![CI](https://github.com/HeikoHan72/hotel-booking-demand/actions/workflows/ci.yml/badge.svg)](https://github.com/HeikoHan72/hotel-booking-demand/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Deutsche Version: [README.de.md](README.de.md)

Exploratory analysis of 119,390 bookings of a city hotel and a resort hotel in Portugal (July 2015 to August 2017): country of origin of bookings, cancellations, lead time, prices and segments by party composition. Each row of the dataset is one booking, not one person; all counts and shares below refer to bookings.

## Origin and use of AI

This is the first project of my AI Engineer programme. It was created in the project week after four weeks of training. The original script versions (`EDA - Hotel Bookings Demand.py`, 21 May 2026, and `optimiertes script.py`, 22 June 2026) were developed with the assistance of Gemini as an AI-supported development tool. They are kept unchanged, together with the original charts in `exportierte_plots/`.

The revision in `optimiert/` (data checks, separation of calculation and script, tests, CI set-up, English output, documentation) was carried out with Claude (Anthropic) as development assistant. ChatGPT (OpenAI) served as an additional assistant for review and assessment. Project decisions and approvals rest with me; all changes were executed and committed by me.

## Results

All numbers below are produced by `optimiert/eda_hotel_bookings.py` and stored in `results/`, unless marked as a one-off check.

**Data and cleaning.** 119,390 rows, 32 columns. 180 bookings without any guest were removed (119,210 remain). Missing values were filled (children, country, agent, company). 75,011 bookings have the status check-out.

**1. Country of origin of bookings** ([interactive map](results/figure1_booking_map.html), [table](results/table1_countries.csv)). Among the 75,011 check-out bookings, 164 countries appear (unknown country excluded). Portugal leads with 20,977 bookings (27.97 %), followed by Great Britain (9,668; 12.89 %) and France (8,468; 11.29 %). The country code `CN` was mapped to `CHN` and `TMP` to `TLS`; 421 check-out bookings with unknown country are excluded from the ranking and the map (percentages relate to all 75,011 check-out bookings). Download the HTML file and open it in a browser; GitHub shows only its source.

**2. Cancellations** ([table](results/table2_cancellations_by_hotel.csv)).

| Hotel | Bookings | Canceled | No-show | Combined |
|---|---|---|---|---|
| City Hotel | 79,163 | 40.63 % | 1.16 % | 41.79 % |
| Resort Hotel | 40,047 | 27.04 % | 0.73 % | 27.77 % |

![Booking status by hotel](results/figure2_booking_status_by_hotel.png)

**3. Lead time** ([table](results/table3_lead_time.csv)). Bookings that were checked in had a mean lead time of 80.1 days (median 45); canceled or no-show bookings 144.9 days (median 113).

![Lead time density](results/figure3_lead_time_density.png)

**4. Price (ADR) by arrival month** ([table](results/table4_adr_by_month.csv)). Prices are strongly seasonal, most clearly at the resort hotel: its mean ADR is highest in August (189.30 CU in 2016, 202.42 CU in 2017) and lowest in winter (46.39 CU in January 2016). The city hotel varies less (75.87 CU in January 2016, 137.87 CU in August 2017). The data covers July 2015 to August 2017, so July and August exist for three years, other months for two or fewer; the chart therefore shows each year separately.

![ADR by month](results/figure4_adr_by_month.png)

**4B. Estimated accommodation revenue** ([table](results/table4b_estimated_accommodation_revenue.csv)). Check-out bookings with at least one night: 74,389 bookings, 254,292 nights, estimated revenue 25,986,912.23 CU, ADR weighted by nights 102.19 CU (City Hotel 106.98 CU, Resort Hotel 96.82 CU). This is ADR × nights, not an accounting figure.

**5. Segments by party composition (guest type)** ([share by hotel](results/table5_guest_segments_by_hotel.csv), [ADR by segment](results/table6_adr_by_guest_segment.csv), [sunburst](results/figure5_guest_segments_sunburst.html)). All bookings: Couple 81,560, Single 22,577, Family 9,109, Group (3+ adults) 5,741, Children only 223 (City Hotel only). Family and group bookings have the highest mean ADR (about 150 CU at the city hotel, about 153 CU at the resort).

## Method and decisions

- **Currency:** the data article does not state a currency. Prices, ADR and revenue are therefore given in currency units (CU).
- **Segments:** Single = 1 adult, no children or babies; Couple = 2 adults, no children or babies; Family = at least 1 adult and at least 1 child or baby; Children only = at least 1 child or baby and no adult recorded (no statement about children actually travelling alone); Group (3+ adults) = all remaining bookings.
- **ADR basis:** ADR (average daily rate) is the sum of all lodging transactions divided by the number of nights (Antonio et al. 2019, Table 1). It is evaluated for check-out bookings with at least one night (74,389 bookings, basis B2). B2 is implemented in the script (`adr_basis`) and covered by the tests. The comparison with B1, B3 and B4 below is a one-off check, not part of the published scripts.

| Basis | Definition | n | Mean ADR (CU) |
|---|---|---|---|
| B1 | all check-out bookings | 75,011 | 100.17 |
| B2 | check-out bookings with at least one night (used) | 74,389 | 101.01 |
| B3 | check-out bookings with ADR not equal to 0 | 73,389 | 102.38 |
| B4 | check-out bookings with ADR greater than 0 | 73,388 | 102.38 |

  B3 and B4 are alternatives to B1, not consecutive filters. Means are unweighted; the night-weighted ADR of B2 is 102.19 CU. Of 1,622 zero values among check-out bookings, 622 are bookings without a night (excluded in B2), 1,000 have a night and are kept.
- **Outliers:** no blanket deletion. The single negative ADR (−6.38) and the high values (maximum among check-out bookings: 510) are kept. The value 5,400 belongs to a canceled booking and is outside the ADR basis. Zero values are not treated as data errors.
- **Identical rows:** 31,980 rows (26.83 % of the 119,210 cleaned rows) repeat an earlier identical row; they are counted from the second occurrence of each identical row onward, not all rows within identical groups. The dataset has no booking ID, so they cannot be told apart from genuine repeat bookings; they were not removed. In a one-off check (not part of the published scripts), removing them lowered the cancellation share to 30.10 % (City) and 23.48 % (Resort) and the mean lead time of checked-in bookings to 70.19 days.
- **Reproducibility:** random seed 42 for the confidence band in figure 4. The HTML figures load Plotly from a CDN (internet needed) and contain random element IDs, so they differ between runs; CSV and PNG files are identical between runs on the same machine and package versions.

## Limitations

- Descriptive analysis of two hotels in one country and period; no causal statements, no external validation.
- Table 3 combines cancellations and no-shows. In a one-off check (not part of the published scripts), no-show bookings were made much later (mean lead time 57.2 days, median 30; 1,206 bookings) than canceled bookings (147.3; 116).
- The density estimate in figure 3 is smoothed and reaches below 0 days; values near 0 days are less reliable than the table.
- Table 5 uses all bookings; tables 4, 4B, 6 and figure 5 use check-out bookings.
- Prices in the dataset are not adjusted for inflation or room type.

## Quick start

Python 3.11 or newer.

```bash
pip install -r requirements.txt
python optimiert/eda_hotel_bookings.py
```

The script prints the tables, writes tables and figures to `results/` and opens the figures.

Tests and style check:

```bash
pip install pytest ruff
pytest
ruff check .
```

The 40 tests check the cleaning and classification rules on synthetic data and reference values on the real dataset (counts, shares, ADR figures). A GitHub Actions workflow (`.github/workflows/ci.yml`) is set up to run the tests and `ruff check .` on Python 3.11, 3.12 and 3.13.

## Layout

```
optimiert/
  hotel_analysis.py          calculation functions (no file access)
  eda_hotel_bookings.py      script: tables, figures, console output
tests/                       pytest tests
results/                     tables (CSV), figures (PNG, HTML)
exportierte_plots/           charts of the original version
EDA - Hotel Bookings Demand.py   original first version
optimiertes script.py            original restructured version
hotel_bookings.csv           data
DATA.md                      data source and license
.github/workflows/ci.yml     CI workflow
pyproject.toml, requirements.txt
```

## Data and license

Data: *Hotel booking demand datasets*, N. Antonio, A. de Almeida, L. Nunes, Data in Brief 22 (2019), DOI 10.1016/j.dib.2018.11.126, license CC BY 4.0. Details in [DATA.md](DATA.md). Code: MIT, see [LICENSE](LICENSE).
