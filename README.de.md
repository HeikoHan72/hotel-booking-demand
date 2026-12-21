# Hotel Booking Demand – Explorative Datenanalyse

[![CI](https://github.com/HeikoHan72/hotel-booking-demand/actions/workflows/ci.yml/badge.svg)](https://github.com/HeikoHan72/hotel-booking-demand/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

English version: [README.md](README.md)

Explorative Analyse von 119.390 Buchungen eines Stadthotels und eines Resorthotels in Portugal (Juli 2015 bis August 2017): Herkunftsland der Buchungen, Stornierungen, Vorlaufzeit, Preise und Segmente nach Gruppenzusammensetzung. Jede Zeile des Datensatzes ist eine Buchung, keine Person; alle Anzahlen und Anteile beziehen sich auf Buchungen.

## Herkunft und Einsatz von KI

Dies ist das erste Projekt meines Lehrgangs zum AI Engineer. Es entstand in der Projektwoche nach vier Wochen Ausbildung. Die ursprünglichen Skriptversionen (`EDA - Hotel Bookings Demand.py`, 21. Mai 2026, und `optimiertes script.py`, 22. Juni 2026) wurden mit Unterstützung von Gemini als KI-gestütztem Entwicklungswerkzeug erstellt. Sie sind unverändert erhalten, ebenso die ursprünglichen Grafiken in `exportierte_plots/`.

Die Überarbeitung in `optimiert/` (Datenprüfungen, Trennung von Berechnung und Skript, Tests, Einrichtung der CI, englische Ausgabe, Dokumentation) erfolgte mit Claude (Anthropic) als Entwicklungsassistent. ChatGPT (OpenAI) diente als zusätzlicher Assistent für Prüfung und Bewertung. Projektentscheidungen und Freigaben liegen bei mir; alle Änderungen habe ich selbst ausgeführt und committet.

## Ergebnisse

Alle folgenden Zahlen werden von `optimiert/eda_hotel_bookings.py` erzeugt und in `results/` gespeichert, sofern sie nicht als einmalige Prüfung gekennzeichnet sind.

**Daten und Bereinigung.** 119.390 Zeilen, 32 Spalten. 180 Buchungen ohne jeden Gast wurden entfernt (119.210 verbleiben). Fehlende Werte wurden ersetzt (children, country, agent, company). 75.011 Buchungen haben den Status Check-out.

**1. Herkunftsland der Buchungen** ([interaktive Karte](results/figure1_booking_map.html), [Tabelle](results/table1_countries.csv)). Unter den 75.011 Check-out-Buchungen kommen 164 Länder vor (unbekanntes Land ausgenommen). Portugal führt mit 20.977 Buchungen (27,97 %), gefolgt von Großbritannien (9.668; 12,89 %) und Frankreich (8.468; 11,29 %). Der Ländercode `CN` wurde auf `CHN` und `TMP` auf `TLS` abgebildet; 421 Check-out-Buchungen mit unbekanntem Land sind von Rangliste und Karte ausgeschlossen (die Prozentwerte beziehen sich auf alle 75.011 Check-out-Buchungen). Die HTML-Datei herunterladen und im Browser öffnen; GitHub zeigt nur den Quelltext.

**2. Stornierungen** ([Tabelle](results/table2_cancellations_by_hotel.csv)).

| Hotel | Buchungen | Storniert | No-show | Zusammen |
|---|---|---|---|---|
| City Hotel | 79.163 | 40,63 % | 1,16 % | 41,79 % |
| Resort Hotel | 40.047 | 27,04 % | 0,73 % | 27,77 % |

![Buchungsstatus nach Hotel](results/figure2_booking_status_by_hotel.png)

**3. Vorlaufzeit** ([Tabelle](results/table3_lead_time.csv)). Buchungen mit Check-in hatten eine mittlere Vorlaufzeit von 80,1 Tagen (Median 45); stornierte oder No-show-Buchungen 144,9 Tage (Median 113).

![Dichte der Vorlaufzeit](results/figure3_lead_time_density.png)

**4. Preis (ADR) nach Anreisemonat** ([Tabelle](results/table4_adr_by_month.csv)). Die Preise sind stark saisonal, am deutlichsten im Resorthotel: Der mittlere ADR ist dort im August am höchsten (189,30 WE im Jahr 2016, 202,42 WE im Jahr 2017) und im Winter am niedrigsten (46,39 WE im Januar 2016). Das Stadthotel schwankt weniger (75,87 WE im Januar 2016, 137,87 WE im August 2017). Die Daten reichen von Juli 2015 bis August 2017; Juli und August liegen daher für drei Jahre vor, die übrigen Monate für höchstens zwei. Die Grafik zeigt deshalb jedes Jahr getrennt.

![ADR nach Monat](results/figure4_adr_by_month.png)

**4B. Geschätzter Beherbergungsumsatz** ([Tabelle](results/table4b_estimated_accommodation_revenue.csv)). Check-out-Buchungen mit mindestens einer Nacht: 74.389 Buchungen, 254.292 Nächte, geschätzter Umsatz 25.986.912,23 WE, nach Nächten gewichteter ADR 102,19 WE (City Hotel 106,98 WE, Resort Hotel 96,82 WE). Das ist ADR × Nächte, keine Buchhaltungsgröße.

**5. Segmente nach Gruppenzusammensetzung (Gästetyp)** ([Anteile je Hotel](results/table5_guest_segments_by_hotel.csv), [ADR je Segment](results/table6_adr_by_guest_segment.csv), [Sunburst](results/figure5_guest_segments_sunburst.html)). Alle Buchungen: Couple 81.560, Single 22.577, Family 9.109, Group (3+ adults) 5.741, Children only 223 (nur City Hotel). Buchungen von Familien und Gruppen haben den höchsten mittleren ADR (etwa 150 WE im Stadthotel, etwa 153 WE im Resort).

## Methode und Festlegungen

- **Währung:** Der Datenartikel nennt keine Währung. Preise, ADR und Umsatz sind daher in Währungseinheiten (WE) angegeben.
- **Segmente:** Single = 1 Erwachsener, keine Kinder oder Babys; Couple = 2 Erwachsene, keine Kinder oder Babys; Family = mindestens 1 Erwachsener und mindestens 1 Kind oder Baby; Children only = mindestens 1 Kind oder Baby und kein erfasster Erwachsener (keine Aussage über tatsächlich allein reisende Kinder); Group (3+ adults) = alle übrigen Buchungen.
- **ADR-Basis:** Der ADR (Average Daily Rate) ist die Summe aller Übernachtungstransaktionen geteilt durch die Zahl der Nächte (Antonio et al. 2019, Tabelle 1). Er wird für Check-out-Buchungen mit mindestens einer Nacht ausgewertet (74.389 Buchungen, Basis B2). B2 ist im Skript umgesetzt (`adr_basis`) und durch die Tests abgedeckt. Der folgende Vergleich mit B1, B3 und B4 ist eine einmalige Prüfung und nicht Teil der veröffentlichten Skripte.

| Basis | Definition | n | Mittlerer ADR (WE) |
|---|---|---|---|
| B1 | alle Check-out-Buchungen | 75.011 | 100,17 |
| B2 | Check-out-Buchungen mit mindestens einer Nacht (verwendet) | 74.389 | 101,01 |
| B3 | Check-out-Buchungen mit ADR ungleich 0 | 73.389 | 102,38 |
| B4 | Check-out-Buchungen mit ADR größer als 0 | 73.388 | 102,38 |

  B3 und B4 sind Alternativen zu B1, keine aufeinanderfolgenden Filter. Die Mittelwerte sind ungewichtet; der nach Nächten gewichtete ADR von B2 beträgt 102,19 WE. Von 1.622 Nullwerten unter den Check-out-Buchungen sind 622 Buchungen ohne Nacht (in B2 ausgeschlossen), 1.000 haben eine Nacht und bleiben erhalten.
- **Ausreißer:** keine pauschale Löschung. Der einzelne negative ADR (−6,38) und die hohen Werte (Maximum unter den Check-out-Buchungen: 510) bleiben erhalten. Der Wert 5.400 gehört zu einer stornierten Buchung und liegt außerhalb der ADR-Basis. Nullwerte werden nicht als Datenfehler behandelt.
- **Identische Zeilen:** 31.980 Zeilen (26,83 % der 119.210 bereinigten Zeilen) wiederholen eine frühere identische Zeile; gezählt wird ab dem jeweils zweiten Auftreten, nicht alle Zeilen innerhalb identischer Gruppen. Der Datensatz hat keine Buchungs-ID, daher sind sie von echten Wiederholungsbuchungen nicht zu unterscheiden; sie wurden nicht entfernt. In einer einmaligen Prüfung (nicht Teil der veröffentlichten Skripte) senkte ihr Entfernen den Stornoanteil auf 30,10 % (City) und 23,48 % (Resort) und die mittlere Vorlaufzeit der Buchungen mit Check-in auf 70,19 Tage.
- **Reproduzierbarkeit:** Zufallsstartwert 42 für das Konfidenzband in Abbildung 4. Die HTML-Grafiken laden Plotly über ein CDN (Internet nötig) und enthalten zufällige Element-IDs, sie unterscheiden sich daher zwischen Läufen; CSV- und PNG-Dateien sind zwischen Läufen auf derselben Maschine mit denselben Paketversionen identisch.

## Einschränkungen

- Deskriptive Analyse von zwei Hotels in einem Land und Zeitraum; keine kausalen Aussagen, keine externe Validierung.
- Tabelle 3 fasst Stornierungen und No-shows zusammen. In einer einmaligen Prüfung (nicht Teil der veröffentlichten Skripte) wurden No-show-Buchungen deutlich später gebucht (mittlere Vorlaufzeit 57,2 Tage, Median 30; 1.206 Buchungen) als stornierte Buchungen (147,3; 116).
- Die Dichteschätzung in Abbildung 3 ist geglättet und reicht unter 0 Tage; Werte nahe 0 Tagen sind weniger verlässlich als die Tabelle.
- Tabelle 5 verwendet alle Buchungen; die Tabellen 4, 4B, 6 und Abbildung 5 verwenden Check-out-Buchungen.
- Preise im Datensatz sind nicht um Inflation oder Zimmertyp bereinigt.

## Schnellstart

Python 3.11 oder neuer.

```bash
pip install -r requirements.txt
python optimiert/eda_hotel_bookings.py
```

Das Skript gibt die Tabellen aus, schreibt Tabellen und Grafiken nach `results/` und öffnet die Grafiken.

Tests und Stilprüfung:

```bash
pip install pytest ruff
pytest
ruff check .
```

Die 40 Tests prüfen die Bereinigungs- und Klassifikationsregeln an synthetischen Daten sowie Referenzwerte am echten Datensatz (Anzahlen, Anteile, ADR-Werte). Ein GitHub-Actions-Workflow (`.github/workflows/ci.yml`) ist eingerichtet und führt die Tests und `ruff check .` unter Python 3.11, 3.12 und 3.13 aus.

## Aufbau

```
optimiert/
  hotel_analysis.py          Berechnungsfunktionen (kein Dateizugriff)
  eda_hotel_bookings.py      Skript: Tabellen, Grafiken, Konsolenausgabe
tests/                       pytest-Tests
results/                     Tabellen (CSV), Grafiken (PNG, HTML)
exportierte_plots/           Grafiken der ursprünglichen Version
EDA - Hotel Bookings Demand.py   ursprüngliche erste Version
optimiertes script.py            ursprüngliche umstrukturierte Version
hotel_bookings.csv           Daten
DATA.md                      Datenquelle und Lizenz
.github/workflows/ci.yml     CI-Workflow
pyproject.toml, requirements.txt
```

## Daten und Lizenz

Daten: *Hotel booking demand datasets*, N. Antonio, A. de Almeida, L. Nunes, Data in Brief 22 (2019), DOI 10.1016/j.dib.2018.11.126, Lizenz CC BY 4.0. Einzelheiten in [DATA.md](DATA.md). Code: MIT, siehe [LICENSE](LICENSE).
