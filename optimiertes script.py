#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Jun 22 18:07:01 2026

@author: h
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu May 21 08:10:51 2026

@author: h
---
EDA - Explorative Data Analysis - Hotel Bookings Demand
Optimierte & strukturierte Version (PEP 8 konform)
"""

# =============================================================================
# 0. GLOBALE IMPORTS & KONFIGURATION
# =============================================================================
import os
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import seaborn as sns
from tabulate import tabulate

# Plotly-Konfiguration für die Anzeige im Webbrowser
pio.renderers.default = 'browser'

# Matplotlib-Auflösung global für alle statischen Plots hochsetzen
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

# =============================================================================
# 1. DATEN-IMPORT (DEFENSIV & RELATIV)
# =============================================================================
#%%
# Arbeitsverzeichnis dynamisch auf den Skriptordner setzen
abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)

try:
    df = pd.read_csv('hotel_bookings.csv')
    print("✅ Erfolg: Datensatz geladen!")
    print(f"Der Datensatz hat {df.shape[0]} Zeilen und {df.shape[1]} Spalten.\n")
    print("Verfügbare Spalten:", df.columns.tolist())
except FileNotFoundError:
    print("❌ Fehler: Die Datei 'hotel_bookings.csv' wurde nicht gefunden.")
    print("Stelle sicher, dass sie im gleichen Ordner wie dein Skript liegt!")
    raise

# =============================================================================
# 2. DATENBEREINIGUNG (DATA CLEANING)
# =============================================================================
#%%
# Fehlende Werte logisch ersetzen
nan_replacements = {"children": 0, "country": "Unknown", "agent": 0, "company": 0}
df_clean = df.fillna(nan_replacements)

# "Null-Gäste"-Einträge entfernen
filter_no_guests = (df_clean['adults'] == 0) & (df_clean['children'] == 0) & (df_clean['babies'] == 0)
df_clean = df_clean[~filter_no_guests]

print(f"Bereinigung abgeschlossen. Verbleibende Zeilen: {df_clean.shape[0]} (von {df.shape[0]})")

# =============================================================================
# 3. ANALYSE 1: TOP 10 HERKUNFTSLÄNDER
# =============================================================================
#%%
# Daten vorbereiten (Nur effektive Anreisen)
arrival_data = df_clean[df_clean['is_canceled'] == 0]
country_data = arrival_data['country'].value_counts().reset_index()
country_data.columns = ['Land_ISO', 'Anzahl_Gäste']

# Ranking und Prozentanteil berechnen
total_arrivals = country_data['Anzahl_Gäste'].sum()
country_data['Prozent'] = (country_data['Anzahl_Gäste'] / total_arrivals * 100).round(2)
country_data['Rang'] = country_data['Anzahl_Gäste'].rank(ascending=False, method='min').astype(int)

# Top 10 für Tabellenausgabe formatieren
top_10_countries = country_data.head(10)[['Rang', 'Land_ISO', 'Anzahl_Gäste', 'Prozent']].copy()
top_10_countries['Prozent'] = top_10_countries['Prozent'].map(lambda x: f"{x:.2f} %")

print("\n--- TABELLE 1: TOP 10 HERKUNFTSLÄNDER (EFFEKTIVE ANREISEN) ---")
print(tabulate(top_10_countries, headers='keys', tablefmt='grid', showindex=False))
print(f"Gesamtzahl der Anreisen über alle Länder: {total_arrivals:,}")

# Interaktive Weltkarte
fig_map = px.choropleth(
    country_data,
    locations="Land_ISO",
    color="Anzahl_Gäste",
    hover_name="Land_ISO", 
    hover_data={
        "Land_ISO": False, 
        "Anzahl_Gäste": True, 
        "Rang": True, 
        "Prozent": ":.2f"
    },
    color_continuous_scale=px.colors.sequential.YlOrRd,
    title="<b>Globale Verteilung der Hotelgäste</b><br>Basierend auf tatsächlichen Anreisen",
    labels={'Anzahl_Gäste': 'Gäste absolut', 'Rang': 'Platzierung', 'Prozent': 'Anteil in %'}
)

fig_map.update_layout(
    margin=dict(l=0, r=0, b=0, t=70),
    geo=dict(showframe=False, projection_type='equirectangular')
)
fig_map.show()

# =============================================================================
# 4. ANALYSE 2: STORNIERUNGSVERGLEICH NACH HOTELTYP
# =============================================================================
#%%
# Kreuztabelle erstellen und berechnen
cancel_table = pd.crosstab(df_clean['hotel'], df_clean['is_canceled'])
cancel_table.columns = ['Eingecheckt (0)', 'Storniert (1)']
cancel_table['Gesamtbuchungen'] = cancel_table['Eingecheckt (0)'] + cancel_table['Storniert (1)']
cancel_table['Stornierungsrate'] = (cancel_table['Storniert (1)'] / cancel_table['Gesamtbuchungen'] * 100).round(2)

# Formatierung für Tabulate
cancel_formatted = cancel_table.reset_index()
for col in ['Eingecheckt (0)', 'Storniert (1)', 'Gesamtbuchungen']:
    cancel_formatted[col] = cancel_formatted[col].map(lambda x: f"{x:,}")
cancel_formatted['Stornierungsrate'] = cancel_formatted['Stornierungsrate'].map(lambda x: f"{x:.2f} %")

cancel_formatted = cancel_formatted[['hotel', 'Gesamtbuchungen', 'Eingecheckt (0)', 'Storniert (1)', 'Stornierungsrate']]
cancel_formatted.rename(columns={'hotel': 'Hoteltyp', 'Stornierungsrate': 'Stornierungsrate (%)'}, inplace=True)

print("\n--- TABELLE 2: STORNIERUNGSVERGLEICH PRO HOTELTYP ---")
print(tabulate(cancel_formatted, headers='keys', tablefmt='grid', showindex=False))

# Statistische Visualisierung
plt.figure(figsize=(8, 6))
sns.countplot(data=df_clean, x='hotel', hue='is_canceled', palette='magma')
plt.title('Stornierungen pro Hoteltyp', fontsize=16)
plt.xlabel('Hotel')
plt.ylabel('Anzahl Buchungen')
plt.legend(title='Storniert', labels=['Nein (0)', 'Ja (1)'])
plt.tight_layout()
plt.show()

# =============================================================================
# 5. ANALYSE 3: VORLAUFZEIT UND STORNIERUNG
# =============================================================================
#%%
# Statistische Kennzahlen berechnen
lead_stats = df_clean.groupby('is_canceled')['lead_time'].agg(
    Mittelwert='mean',
    Median='median',
    Standardabweichung='std',
    Maximum='max'
).reset_index()

lead_stats['is_canceled'] = lead_stats['is_canceled'].map({0: 'Eingecheckt (0)', 1: 'Storniert (1)'})
lead_stats.rename(columns={'is_canceled': 'Buchungsstatus'}, inplace=True)

# Formatierung der Kennzahlen
lead_stats_formatted = lead_stats.copy()
for col in ['Mittelwert', 'Standardabweichung']:
    lead_stats_formatted[col] = lead_stats_formatted[col].map(lambda x: f"{x:.1f} Tage")
for col in ['Median', 'Maximum']:
    lead_stats_formatted[col] = lead_stats_formatted[col].map(lambda x: f"{x:.0f} Tage")

print("\n--- TABELLE 3: STATISTIK VORLAUFZEIT VS. STORNIERUNG ---")
print(tabulate(lead_stats_formatted, headers='keys', tablefmt='grid', showindex=False))

# Dichteverteilung (KDE-Plot)
plt.figure(figsize=(10, 6))
sns.kdeplot(
    data=df_clean, 
    x='lead_time', 
    hue='is_canceled', 
    fill=True, 
    common_norm=False, 
    palette='Set1', 
    alpha=0.4, 
    linewidth=2
)
plt.title('Dichteverteilung: Vorlaufzeit bei stornierten vs. eingecheckten Buchungen', fontsize=14, pad=15)
plt.xlabel('Vorlaufzeit (Tage)', fontsize=12)
plt.ylabel('Dichte (Häufigkeit)', fontsize=12)
plt.xlim(0, df_clean['lead_time'].quantile(0.99)) # Ausreißer ausblenden
plt.legend(title='Buchungsstatus', labels=['Storniert (1)', 'Eingecheckt (0)'])
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()

# =============================================================================
# 6. ANALYSE 4: PREISENTWICKLUNG ÜBER DAS JAHR (ADR)
# =============================================================================
#%%
# Chronologische Sortierung der Monate als kategorialen Typ erzwingen
ordered_months = ["January", "February", "March", "April", "May", "June", 
                  "July", "August", "September", "October", "November", "December"]
df_clean['arrival_date_month'] = pd.Categorical(df_clean['arrival_date_month'], categories=ordered_months, ordered=True)

# Durchschnittliche ADR pro Monat berechnen (nur eingecheckte Gäste)
monthly_revenue = df_clean[df_clean['is_canceled'] == 0].groupby(['arrival_date_month', 'hotel'], observed=True)['adr'].mean().unstack()

# Formatierung für die Konsole
monthly_revenue_formatted = monthly_revenue.map(lambda x: f"{x:.2f} €" if pd.notnull(x) else "-").reset_index()
monthly_revenue_formatted.rename(columns={'arrival_date_month': 'Monat'}, inplace=True)

print("\n--- TABELLE 4: DURCHSCHNITTSPREIS (ADR) PRO MONAT UND HOTELTYP ---")
print(tabulate(monthly_revenue_formatted, headers='keys', tablefmt='grid', showindex=False))

# Linien-Diagramm
plt.figure(figsize=(12, 6))
sns.lineplot(data=df_clean[df_clean['is_canceled'] == 0], x='arrival_date_month', y='adr', hue='hotel', marker='o')
plt.title('Durchschnittspreis pro Nacht (ADR) im Jahresverlauf', fontsize=16)
plt.xlabel('Monat')
plt.ylabel('Preis (Euro/Nacht)')
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.7)
plt.tight_layout()
plt.show()

# =============================================================================
# 7. ANALYSE 5: ZIELGRUPPEN-SEGMENTIERUNG & SUNBURST
# =============================================================================
#%%
# Funktion zur Definition der Gästetypen
def define_guest_type(row):
    total_kids = row['children'] + row['babies']
    if row['adults'] == 1 and total_kids == 0:
        return 'Single'
    elif row['adults'] == 2 and total_kids == 0:
        return 'Couple'
    elif row['adults'] > 0 and total_kids > 0:
        return 'Family'
    else:
        return 'Group / Other'

df_clean['guest_type'] = df_clean.apply(define_guest_type, axis=1)

# Verteilung in % ausgeben
guest_dist = pd.crosstab(df_clean['hotel'], df_clean['guest_type'], normalize='index') * 100
guest_dist_formatted = guest_dist.map(lambda x: f"{x:.2f} %" if pd.notnull(x) else "-")

print("\n--- TABELLE 5: ZIELGRUPPEN-VERTEILUNG PRO HOTELTYP (in %) ---")
print(tabulate(guest_dist_formatted, headers='keys', tablefmt='grid'))

# Umsatz pro Gästetyp berechnen
guest_revenue = df_clean[df_clean['is_canceled'] == 0].groupby(['hotel', 'guest_type'], observed=True)['adr'].mean().unstack()
guest_revenue_formatted = guest_revenue.map(lambda x: f"{x:.2f} €" if pd.notnull(x) else "-")
        
print("\n--- TABELLE 6: DURCHSCHNITTSPREIS (ADR) PRO NACHT NACH GÄSTETYP ---")
print(tabulate(guest_revenue_formatted, headers='keys', tablefmt='grid'))

# Hierarchische Datenaufbereitung für das Sunburst-Diagramm
arrival_guests = df_clean[df_clean['is_canceled'] == 0]
total_count = len(arrival_guests)
global_adr_mean = arrival_guests['adr'].mean()

hotel_data = arrival_guests.groupby('hotel').agg(Anzahl_Buchungen=('adr', 'count'), Durchschnitts_ADR=('adr', 'mean')).reset_index()
guest_data = arrival_guests.groupby(['hotel', 'guest_type'], observed=True).agg(Anzahl_Buchungen=('adr', 'count'), Durchschnitts_ADR=('adr', 'mean')).reset_index()

# Listen initialisieren
ids, labels, parents, values, colors, texts = ["Gesamt"], ["Gesamt"], [""], [total_count], [global_adr_mean], [f"Gesamt<br>100%<br>{global_adr_mean:.2f} €"]

# Innerer Ring: Hotels
for _, row in hotel_data.iterrows():
    pct = (row['Anzahl_Buchungen'] / total_count) * 100
    ids.append(row['hotel'])
    labels.append(row['hotel'])
    parents.append("Gesamt")
    values.append(row['Anzahl_Buchungen'])
    colors.append(row['Durchschnitts_ADR'])
    texts.append(f"{row['hotel']}<br>{pct:.1f}%<br>{row['Durchschnitts_ADR']:.2f} €")

# Äußerer Ring: Gästetypen
for _, row in guest_data.iterrows():
    hotel_total = hotel_data[hotel_data['hotel'] == row['hotel']]['Anzahl_Buchungen'].values[0]
    pct = (row['Anzahl_Buchungen'] / hotel_total) * 100
    
    ids.append(f"{row['hotel']} - {row['guest_type']}")
    labels.append(row['guest_type'])
    parents.append(row['hotel'])
    values.append(row['Anzahl_Buchungen'])
    colors.append(row['Durchschnitts_ADR'])
    texts.append(f"{row['guest_type']}<br>{pct:.1f}%<br>{row['Durchschnitts_ADR']:.2f} €")

# Sunburst generieren
fig_sunburst = go.Figure(go.Sunburst(
    ids=ids, labels=labels, parents=parents, values=values, text=texts,
    hoverinfo="text", branchvalues="total",
    marker=dict(colors=colors, coloraxis="coloraxis")
))

fig_sunburst.update_layout(
    title="<b>Strategische Zielgruppen-Analyse</b><br>Segmentgröße = Buchungen | Farbe = Durchschnittlicher Preis (ADR)",
    coloraxis=dict(colorscale='RdYlBu_r', colorbar=dict(title="ADR (Schnitt)")),
    margin=dict(t=80, l=0, r=0, b=0)
)
fig_sunburst.update_traces(textinfo="text", insidetextorientation="horizontal")
fig_sunburst.show()