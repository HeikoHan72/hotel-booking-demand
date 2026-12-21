#!/usr/bin/env python3
"""
EDA - Explorative Data Analysis - Hotel Bookings Demand
Optimierte & strukturierte Version

Created on Thu May 21 08:10:51 2026

@author: h
"""

# =============================================================================
# 0. GLOBALE IMPORTS & KONFIGURATION
# =============================================================================
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import seaborn as sns
from tabulate import tabulate

# Berechnungsfunktionen: Modul hotel_analysis.py im Skriptordner. Der Pfad wird gesetzt, damit der Import auch in VS-Code-Zellen funktioniert.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hotel_analysis import (
    STATUS_LABELS,
    add_derived_columns,
    cancellation_table,
    clean_data,
    country_ranking,
    estimated_revenue_table,
    guest_segment_tables,
    lead_time_stats,
    monthly_adr_table,
)

# Plotly-Konfiguration für die Anzeige im Webbrowser
pio.renderers.default = 'browser'

# Matplotlib-Auflösung global für alle statischen Plots hochsetzen
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

# Ergebnisordner: liegt wie die Datendatei eine Ebene über dem Skriptordner und wird bei Bedarf angelegt.
# Tabellen werden ungerundet als CSV gespeichert (Grundlage für spätere Tests), Diagramme als PNG bzw. HTML.
RESULTS_DIR = Path(__file__).resolve().parent.parent / 'results'
RESULTS_DIR.mkdir(exist_ok=True)

def speichere_tabelle(tabelle, name, index=False):
    tabelle.to_csv(RESULTS_DIR / f"{name}.csv", index=index)

# =============================================================================
# 1. DATEN-IMPORT (DEFENSIV & RELATIV)
# =============================================================================
#%%
# Datenpfad ausgehend vom Speicherort des Skripts bestimmen (unabhängig vom Arbeitsverzeichnis)
DATA_PATH = Path(__file__).resolve().parent.parent / 'hotel_bookings.csv'

try:
    df = pd.read_csv(DATA_PATH)
    print("Success: dataset loaded!")
    print(f"The dataset has {df.shape[0]} rows and {df.shape[1]} columns.\n")
    print("Available columns:", df.columns.tolist())
except FileNotFoundError:
    print(f"Error: the file '{DATA_PATH}' was not found.")
    print("Make sure it is located in the folder above the script folder!")
    raise

# =============================================================================
# 2. DATENBEREINIGUNG (DATA CLEANING)
# =============================================================================
#%%
# Bereinigung und abgeleitete Spalten sind als Funktionen in hotel_analysis.py umgesetzt (Regeln dort kommentiert)
df_clean = clean_data(df)

print(f"Cleaning finished. Remaining rows: {df_clean.shape[0]} (of {df.shape[0]})")

df_clean = add_derived_columns(df_clean)
anzahl_naechte = df_clean['nights']  # Übernachtungen je Buchung (Wochenend- plus Wochennächte)

# =============================================================================
# 3. ANALYSE 1: TOP 10 HERKUNFTSLÄNDER
# =============================================================================
#%%
# Länderranking (Basis: nur eingecheckte Buchungen). Die Anteile beziehen sich auf alle eingecheckten Buchungen, auch ohne Landesangabe;
# 'Unknown' ist kein Land und wird nicht gerankt.
country_data, total_arrivals, buchungen_ohne_land = country_ranking(df_clean)
speichere_tabelle(country_data, 'table1_countries')

# Top 10 für Tabellenausgabe formatieren
top_10_countries = country_data.head(10)[['Rank', 'Country_ISO3', 'Bookings', 'Percent']].copy()
top_10_countries['Percent'] = top_10_countries['Percent'].map(lambda x: f"{x:.2f} %")

print("\n--- TABLE 1: TOP 10 COUNTRIES OF ORIGIN (RANKING: CHECKED-IN BOOKINGS WITH COUNTRY | PERCENT: BASED ON ALL CHECKED-IN BOOKINGS) ---")
print(tabulate(top_10_countries, headers='keys', tablefmt='grid', showindex=False))
print(f"Total checked-in bookings (base of the percentages): {total_arrivals:,}")
print(f"Of these with country (in ranking and map): {country_data['Bookings'].sum():,} | without country (Unknown, not ranked): {buchungen_ohne_land:,} | Countries: {len(country_data)}")

# Interaktive Weltkarte
fig_map = px.choropleth(
    country_data,
    locations="Country_ISO3",
    color="Bookings",
    hover_name="Country_ISO3", 
    hover_data={
        "Country_ISO3": False, 
        "Bookings": True, 
        "Rank": True, 
        "Percent": ":.2f"
    },
    color_continuous_scale=px.colors.sequential.YlOrRd,
    title=f"<b>Global distribution of bookings</b><br>Base: checked-in bookings with country ({buchungen_ohne_land} without country not shown)",
    labels={'Bookings': 'Number of bookings', 'Rank': 'Rank', 'Percent': 'Share of all checked-in bookings (%)'}
)

fig_map.update_layout(
    margin=dict(l=0, r=0, b=0, t=70),
    geo=dict(showframe=False, projection_type='equirectangular')
)
fig_map.write_html(RESULTS_DIR / 'figure1_booking_map.html', include_plotlyjs='cdn')
fig_map.show()

# =============================================================================
# 4. ANALYSE 2: STORNIERUNGSVERGLEICH NACH HOTELTYP
# =============================================================================
#%%
# Kreuztabelle erstellen und berechnen (Basis: alle Buchungen). Die Spalte is_canceled fasst Stornierungen und
# No-Shows zusammen; reservation_status trennt beide (Check-Out / Canceled / No-Show).
cancel_table = cancellation_table(df_clean)
speichere_tabelle(cancel_table, 'table2_cancellations_by_hotel', index=True)

# Formatierung für Tabulate
cancel_formatted = cancel_table.reset_index()
for col in ['Total bookings', 'Checked in', 'Canceled', 'No-show']:
    cancel_formatted[col] = cancel_formatted[col].map(lambda x: f"{x:,}")
for col in ['Share canceled (%)', 'Share no-show (%)', 'Share combined (%)']:
    cancel_formatted[col] = cancel_formatted[col].map(lambda x: f"{x:.2f} %")
cancel_formatted.rename(columns={'hotel': 'Hotel type'}, inplace=True)
cancel_formatted = cancel_formatted[['Hotel type', 'Total bookings', 'Checked in', 'Canceled', 'No-show', 'Share canceled (%)', 'Share no-show (%)', 'Share combined (%)']]

print("\n--- TABLE 2: CANCELED AND NO-SHOW BOOKINGS PER HOTEL TYPE, SHOWN SEPARATELY (BASE: ALL BOOKINGS) ---")
print(tabulate(cancel_formatted, headers='keys', tablefmt='grid', showindex=False))

# Statistische Visualisierung (Stornierungen und No-Shows getrennt; Legende automatisch aus der Spalte Booking status)
status_namen = {'Check-Out': 'Checked in', 'Canceled': 'Canceled', 'No-Show': 'No-show'}
plt.figure(figsize=(8, 6))
ax = sns.countplot(data=df_clean.assign(**{'Booking status': df_clean['reservation_status'].map(status_namen)}), x='hotel', hue='Booking status', hue_order=list(status_namen.values()), palette='magma')
for container in ax.containers:
    ax.bar_label(container, fmt='{:,.0f}', padding=2)
plt.title('Booking status per hotel type\n(checked in, canceled, no-show; base: all bookings)', fontsize=14)
plt.xlabel('Hotel')
plt.ylabel('Number of bookings')
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'figure2_booking_status_by_hotel.png')
plt.show()

# =============================================================================
# 5. ANALYSE 3: VORLAUFZEIT UND STORNIERUNG
# =============================================================================
#%%
# Statistische Kennzahlen berechnen (Basis: alle Buchungen)
lead_stats = lead_time_stats(df_clean)
speichere_tabelle(lead_stats, 'table3_lead_time')

# Formatierung der Kennzahlen
lead_stats_formatted = lead_stats.copy()
for col in ['Mean', 'Std_dev']:
    lead_stats_formatted[col] = lead_stats_formatted[col].map(lambda x: f"{x:.1f} days")
for col in ['Median', 'Maximum']:
    lead_stats_formatted[col] = lead_stats_formatted[col].map(lambda x: f"{x:.0f} days")

print("\n--- TABLE 3: LEAD TIME STATISTICS: CANCELED OR NO-SHOW VS. CHECKED IN (BASE: ALL BOOKINGS) ---")
print(tabulate(lead_stats_formatted, headers='keys', tablefmt='grid', showindex=False))
print("Note: Lead time = days between booking date and planned arrival date (according to the dataset description). The group 'canceled or no-show' combines cancellations and no-shows. The table describes differences between booking statuses; it does not establish a cause of cancellation.")

# Dichteverteilung (KDE-Plot)
status_labels = STATUS_LABELS
lead_q99 = df_clean['lead_time'].quantile(0.99)  # nur für die Anzeigegrenze der x-Achse
plt.figure(figsize=(10, 6))
sns.kdeplot(
    data=df_clean.assign(**{'Booking status': df_clean['is_canceled'].map(status_labels)}),
    x='lead_time', 
    hue='Booking status',
    hue_order=list(status_labels.values()),
    fill=True, 
    common_norm=False, 
    palette='Set1', 
    alpha=0.4, 
    linewidth=2
)
plt.title('Density distribution: lead time of canceled or\nno-show vs. checked-in bookings\n(base: all bookings; smoothed curves, density near 0 days underestimated)', fontsize=14, pad=15)
plt.xlabel(f'Lead time in days (shown up to the 99th percentile of all bookings: {lead_q99:.0f} days)', fontsize=12)
plt.ylabel('Density (kernel density estimate per booking status)', fontsize=12)
plt.xlim(0, lead_q99)  # Ausreißer ausblenden
# Legende: automatisch aus der Spalte Booking status (seaborn ordnet Farbe und Beschriftung selbst zu)
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'figure3_lead_time_density.png')
plt.show()

# =============================================================================
# 6. ANALYSE 4: PREISENTWICKLUNG ÜBER DAS JAHR (ADR)
# =============================================================================
#%%
# Durchschnittspreis pro Nacht (ADR) pro Monat und Ankunftsjahr berechnen (nur eingecheckte Buchungen mit mindestens einer Übernachtung)
# Die Daten decken je Ankunftsjahr unterschiedliche Monate ab. Jahre werden getrennt ausgewiesen, Monate ohne Daten bleiben leer.
monthly_adr = monthly_adr_table(df_clean)
speichere_tabelle(monthly_adr, 'table4_adr_by_month', index=True)

# Formatierung für die Konsole
monthly_adr_formatted = monthly_adr.map(lambda x: f"{x:.2f} CU" if pd.notnull(x) else "-").reset_index()
monthly_adr_formatted.rename(columns={'arrival_date_month': 'Month'}, inplace=True)

print("\n--- TABLE 4: AVERAGE DAILY RATE (ADR) PER NIGHT BY MONTH, ARRIVAL YEAR AND HOTEL TYPE (BASE: CHECKED-IN BOOKINGS WITH AT LEAST ONE NIGHT) ---")
print(tabulate(monthly_adr_formatted, headers='keys', tablefmt='grid', showindex=False))

# Datenabdeckung je Ankunftsjahr (Basis wie ADR: eingecheckte Buchungen mit mindestens einer Übernachtung)
# Erster und letzter Monat werden chronologisch bestimmt, da die Monate als geordnete Kategorie vorliegen.
adr_daten = df_clean[(df_clean['is_canceled'] == 0) & df_clean['adr_basis'].notna()]
abdeckung = adr_daten.groupby('arrival_date_year')['arrival_date_month'].agg(['min', 'max', 'nunique'])
for jahr, zeile in abdeckung.iterrows():
    print(f"Data coverage {jahr}: {zeile['min']} to {zeile['max']} ({zeile['nunique']} months)")

# Geschätzter Unterkunftsumsatz (ADR x Übernachtungen). Das ist eine Schätzung und kein tatsächlicher Umsatz;
# Herleitung und Einschränkungen stehen in hotel_analysis.estimated_revenue_table.
umsatz_tabelle = estimated_revenue_table(df_clean)
speichere_tabelle(umsatz_tabelle, 'table4b_estimated_accommodation_revenue')

umsatz_formatiert = umsatz_tabelle.copy()
for spalte in ['Bookings', 'Nights']:
    umsatz_formatiert[spalte] = umsatz_formatiert[spalte].map(lambda x: f"{x:,}")
umsatz_formatiert['Estimated accommodation revenue'] = umsatz_formatiert['Estimated accommodation revenue'].map(lambda x: f"{x:,.0f} CU")
umsatz_formatiert['ADR weighted by nights'] = umsatz_formatiert['ADR weighted by nights'].map(lambda x: f"{x:.2f} CU")

print("\n--- TABLE 4B: ESTIMATED ACCOMMODATION REVENUE (ADR x NIGHTS, NOT ACTUAL REVENUE) BY HOTEL TYPE AND ARRIVAL YEAR (BASE: CHECKED-IN BOOKINGS WITH AT LEAST ONE NIGHT) ---")
print(tabulate(umsatz_formatiert, headers='keys', tablefmt='grid', showindex=False, colalign=('left', 'left', 'right', 'right', 'right', 'right')))
print("Note: The arrival years are covered to different extents (see data coverage above); annual totals are not directly comparable.")
print("Note: The ADR weighted by nights differs from the mean of the booking-level ADR (table 6, sunburst) because longer stays carry more weight.")
print(f"Not included: {int(((df_clean['is_canceled'] == 0) & (anzahl_naechte == 0)).sum()):,} checked-in bookings without a night (ADR not defined).")

# Linien-Diagramm
plt.figure(figsize=(12, 6))
sns.lineplot(data=df_clean[df_clean['is_canceled'] == 0].rename(columns={'hotel': 'Hotel', 'arrival_date_year': 'Arrival year'}), x='arrival_date_month', y='adr_basis', hue='Hotel', style='Arrival year', marker='o', seed=42)
plt.title('Average daily rate (ADR) per night over the year by arrival year\n(base: checked-in bookings with at least one night)\n(line: mean ADR per month; shaded band: 95 % confidence interval of the mean)', fontsize=16)
plt.xlabel('Month')
plt.ylabel('Average daily rate (ADR) per night in currency units (CU)')
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.savefig(RESULTS_DIR / 'figure4_adr_by_month.png')
plt.show()

# =============================================================================
# 7. ANALYSE 5: ZIELGRUPPEN-SEGMENTIERUNG & SUNBURST
# =============================================================================
#%%
# Die Gästesegmente (Single, Couple, Family, Children only, Group (3+ adults)) werden in hotel_analysis.define_guest_type festgelegt.
# Sie sind rein analytisch und ergeben sich nur aus der Zahl der Erwachsenen und der Kinder/Babys einer Buchung.

# Verteilung in % ausgeben (Basis: alle Buchungen)
guest_dist, guest_adr = guest_segment_tables(df_clean)
speichere_tabelle(guest_dist, 'table5_guest_segments_by_hotel', index=True)
guest_dist_formatted = guest_dist.map(lambda x: f"{x:.2f} %" if pd.notnull(x) else "-")

print("Guest types: Single = 1 adult | Couple = 2 adults | Family = adults with children/babies | Children only = no adult, only children/babies | Group (3+ adults) = 3 or more adults without children/babies")
print("\n--- TABLE 5: TARGET GROUP DISTRIBUTION PER HOTEL TYPE (in %, BASE: ALL BOOKINGS) ---")
print(tabulate(guest_dist_formatted, headers='keys', tablefmt='grid'))

# Durchschnittspreis pro Nacht (ADR) pro Gästetyp (nur eingecheckte Buchungen mit mindestens einer Übernachtung; berechnet in guest_segment_tables)
speichere_tabelle(guest_adr, 'table6_adr_by_guest_segment', index=True)
guest_adr_formatted = guest_adr.map(lambda x: f"{x:.2f} CU" if pd.notnull(x) else "-")
        
print("\n--- TABLE 6: AVERAGE DAILY RATE (ADR) PER NIGHT BY GUEST TYPE (BASE: CHECKED-IN BOOKINGS WITH AT LEAST ONE NIGHT) ---")
print(tabulate(guest_adr_formatted, headers='keys', tablefmt='grid'))

# Hierarchische Datenaufbereitung für das Sunburst-Diagramm (Segmentgrößen: alle eingecheckten Buchungen, ADR: nur mit mindestens einer Übernachtung)
checked_in = df_clean[df_clean['is_canceled'] == 0]
total_count = len(checked_in)
global_adr_mean = checked_in['adr_basis'].mean()

hotel_data = checked_in.groupby('hotel').agg(Bookings=('adr', 'count'), Mean_ADR=('adr_basis', 'mean')).reset_index()
guest_data = checked_in.groupby(['hotel', 'guest_type'], observed=True).agg(Bookings=('adr', 'count'), Mean_ADR=('adr_basis', 'mean')).reset_index()

# Listen initialisieren
ids, labels, parents, values, colors, texts = ["Total"], ["Total"], [""], [total_count], [global_adr_mean], [f"Total<br>100%<br>{global_adr_mean:.2f} CU"]

# Innerer Ring: Hotels
for _, row in hotel_data.iterrows():
    pct = (row['Bookings'] / total_count) * 100
    ids.append(row['hotel'])
    labels.append(row['hotel'])
    parents.append("Total")
    values.append(row['Bookings'])
    colors.append(row['Mean_ADR'])
    texts.append(f"{row['hotel']}<br>{pct:.1f}%<br>{row['Mean_ADR']:.2f} CU")

# Äußerer Ring: Gästetypen
for _, row in guest_data.iterrows():
    hotel_total = hotel_data[hotel_data['hotel'] == row['hotel']]['Bookings'].values[0]
    pct = (row['Bookings'] / hotel_total) * 100
    
    ids.append(f"{row['hotel']} - {row['guest_type']}")
    labels.append(row['guest_type'])
    parents.append(row['hotel'])
    values.append(row['Bookings'])
    colors.append(row['Mean_ADR'])
    texts.append(f"{row['guest_type']}<br>{pct:.1f}%<br>{row['Mean_ADR']:.2f} CU")

# Sunburst generieren
fig_sunburst = go.Figure(go.Sunburst(
    ids=ids, labels=labels, parents=parents, values=values, text=texts,
    hoverinfo="text", branchvalues="total",
    marker=dict(colors=colors, coloraxis="coloraxis")
))

fig_sunburst.update_layout(
    title="<b>Strategic target group analysis</b><br>Segment size = bookings (base: checked-in bookings only)<br>Color = average daily rate per night (ADR, base: only bookings with at least one night)",
    coloraxis=dict(colorscale='RdYlBu_r', colorbar=dict(title="Average daily rate per night (ADR)")),
    margin=dict(t=110, l=0, r=0, b=0)
)
fig_sunburst.update_traces(textinfo="text", insidetextorientation="horizontal")
fig_sunburst.write_html(RESULTS_DIR / 'figure5_guest_segments_sunburst.html', include_plotlyjs='cdn')
fig_sunburst.show()