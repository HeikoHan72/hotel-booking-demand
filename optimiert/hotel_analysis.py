"""
Berechnungsfunktionen der Hotel-Buchungsanalyse (Hotel Booking Demand).

Das Modul enthält nur Berechnungen: kein Einlesen, keine Konsolenausgabe, keine Diagramme.
Das Skript eda_hotel_bookings.py ruft die Funktionen auf und kümmert sich um Ausgabe und Diagramme.
Die Funktionen erwarten die Spalten des Kaggle-Datensatzes "Hotel Booking Demand".
"""
import pandas as pd

# Fehlende Werte werden logisch ersetzt (children: keine Kinder, country: unbekanntes Land, agent und company: 0 = nicht zutreffend).
NAN_ERSETZUNGEN = {"children": 0, "country": "Unknown", "agent": 0, "company": 0}

# Ländercodes vereinheitlichen (die Originalspalte country bleibt unverändert): Der Datensatz enthält neben
# ISO-3166-1-alpha-3-Codes den alpha-2-Code CN für China (daneben existiert CHN) und den veralteten Code TMP
# für Osttimor (heute TLS). Fehlende Länder werden als 'Unknown' markiert und sind kein Land.
ISO3_KORREKTUREN = {'CN': 'CHN', 'TMP': 'TLS'}

MONATE = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]

STATUS_LABELS = {0: 'Checked in (0)', 1: 'Canceled or no-show (1)'}


# Funktion zur Definition der Gästetypen. Die Segmente sind rein analytisch und ergeben sich nur aus der Zahl der
# Erwachsenen und der Kinder/Babys einer Buchung; sie sagen nichts über die tatsächliche Beziehung der Gäste aus.
#   Single            = 1 Erwachsener, keine Kinder/Babys
#   Couple            = 2 Erwachsene, keine Kinder/Babys
#   Family            = mindestens 1 Erwachsener mit mindestens 1 Kind/Baby
#   Children only     = kein Erwachsener, aber Kinder/Babys (im Datensatz nur im City Hotel)
#   Group (3+ adults) = 3 oder mehr Erwachsene, keine Kinder/Babys
# Buchungen ohne jeden Gast wurden bereits in der Datenbereinigung entfernt.
def define_guest_type(row):
    total_kids = row['children'] + row['babies']
    if row['adults'] == 1 and total_kids == 0:
        return 'Single'
    elif row['adults'] == 2 and total_kids == 0:
        return 'Couple'
    elif row['adults'] > 0 and total_kids > 0:
        return 'Family'
    elif row['adults'] == 0 and total_kids > 0:
        return 'Children only'
    else:
        return 'Group (3+ adults)'


def clean_data(df):
    """Ersetzt fehlende Werte und entfernt Buchungen ohne jeden Gast (0 Erwachsene, 0 Kinder, 0 Babys)."""
    df_clean = df.fillna(NAN_ERSETZUNGEN)
    keine_gaeste = (df_clean['adults'] == 0) & (df_clean['children'] == 0) & (df_clean['babies'] == 0)
    return df_clean[~keine_gaeste]


def add_derived_columns(df_clean):
    """Fügt abgeleitete Spalten hinzu und gibt eine Kopie zurück.

    nights        Übernachtungen = Wochenend- plus Wochennächte
    adr_basis     ADR nur bei mindestens einer Übernachtung. Der ADR (Summe der Übernachtungstransaktionen geteilt
                  durch die Anzahl der Übernachtungen) ist bei Buchungen ohne Übernachtung nicht definiert. ADR-Nullwerte
                  bei mindestens einer Übernachtung, der negative Wert und positive Extremwerte bleiben erhalten.
    country_iso3  vereinheitlichter Ländercode (siehe ISO3_KORREKTUREN)
    arrival_date_month  geordnete Kategorie (Januar bis Dezember)
    guest_type    analytisches Gästesegment (siehe define_guest_type)
    """
    df = df_clean.copy()
    df['nights'] = df['stays_in_weekend_nights'] + df['stays_in_week_nights']
    df['adr_basis'] = df['adr'].where(df['nights'] >= 1)
    df['country_iso3'] = df['country'].replace(ISO3_KORREKTUREN)
    df['arrival_date_month'] = pd.Categorical(df['arrival_date_month'], categories=MONATE, ordered=True)
    df['guest_type'] = df.apply(define_guest_type, axis=1)
    return df


def country_ranking(df_clean):
    """Länderranking der eingecheckten Buchungen. Gibt (Tabelle, Anzahl eingecheckter Buchungen, Buchungen ohne Landesangabe) zurück."""
    # Daten vorbereiten (Basis: nur eingecheckte Buchungen)
    arrival_data = df_clean[df_clean['is_canceled'] == 0]
    country_counts = arrival_data['country_iso3'].value_counts()
    buchungen_ohne_land = int(country_counts.get('Unknown', 0))  # 'Unknown' ist kein Land und wird nicht gerankt
    country_data = country_counts.drop('Unknown', errors='ignore').reset_index()
    country_data.columns = ['Country_ISO3', 'Bookings']

    # Ranking und Prozentanteil berechnen
    total_arrivals = len(arrival_data)  # Anteile beziehen sich auf alle eingecheckten Buchungen, auch ohne Landesangabe
    country_data['Percent'] = (country_data['Bookings'] / total_arrivals * 100).round(2)
    country_data['Rank'] = country_data['Bookings'].rank(ascending=False, method='min').astype(int)
    return country_data, total_arrivals, buchungen_ohne_land


def cancellation_table(df_clean):
    """Stornierungen und No-Shows je Hoteltyp, getrennt ausgewiesen (Basis: alle Buchungen)."""
    # Kreuztabelle erstellen und berechnen (Basis: alle Buchungen). Die Spalte is_canceled fasst Stornierungen und
    # No-Shows zusammen; reservation_status trennt beide (Check-Out / Canceled / No-Show).
    cancel_table = pd.crosstab(df_clean['hotel'], df_clean['reservation_status'])[['Check-Out', 'Canceled', 'No-Show']]
    cancel_table.columns = ['Checked in', 'Canceled', 'No-show']
    cancel_table['Total bookings'] = cancel_table.sum(axis=1)
    cancel_table['Share canceled (%)'] = cancel_table['Canceled'] / cancel_table['Total bookings'] * 100
    cancel_table['Share no-show (%)'] = cancel_table['No-show'] / cancel_table['Total bookings'] * 100
    cancel_table['Share combined (%)'] = cancel_table['Share canceled (%)'] + cancel_table['Share no-show (%)']
    return cancel_table


def lead_time_stats(df_clean):
    """Kennzahlen der Vorlaufzeit je Buchungsstatus (Basis: alle Buchungen)."""
    lead_stats = df_clean.groupby('is_canceled')['lead_time'].agg(
        Mean='mean',
        Median='median',
        Std_dev='std',
        Maximum='max'
    ).reset_index()
    lead_stats['is_canceled'] = lead_stats['is_canceled'].map(STATUS_LABELS)
    return lead_stats.rename(columns={'is_canceled': 'Booking status'})


def monthly_adr_table(df_clean):
    """ADR pro Monat, Hoteltyp und Ankunftsjahr (nur eingecheckte Buchungen mit mindestens einer Übernachtung).

    Die Daten decken je Ankunftsjahr unterschiedliche Monate ab. Jahre werden getrennt ausgewiesen, Monate ohne Daten bleiben leer.
    """
    monthly_adr = df_clean[df_clean['is_canceled'] == 0].groupby(['arrival_date_year', 'arrival_date_month', 'hotel'], observed=True)['adr_basis'].mean().unstack(['hotel', 'arrival_date_year'])
    monthly_adr.columns = [f"{hotel} {jahr}" for hotel, jahr in monthly_adr.columns]
    return monthly_adr


def estimated_revenue_table(df_clean):
    """Geschätzter Unterkunftsumsatz (ADR x Übernachtungen). Das ist eine Schätzung und kein tatsächlicher Umsatz.

    Laut Definition des ADR (Summe der Übernachtungstransaktionen geteilt durch die Übernachtungen) ergibt das Produkt die
    Summe der Übernachtungstransaktionen der Buchung. Tatsächlich gezahlte Beträge (Zusatzleistungen, Gebühren bei Stornierung
    oder No-Show, Rückerstattungen) lassen sich daraus nicht ableiten.
    Basis wie beim ADR: eingecheckte Buchungen mit mindestens einer Übernachtung; ADR-Nullwerte und der negative Wert bleiben erhalten.
    """
    umsatz_basis = df_clean[(df_clean['is_canceled'] == 0) & df_clean['adr_basis'].notna()].assign(
        uebernachtungen=df_clean['nights'],
        geschaetzter_umsatz=lambda d: d['adr_basis'] * d['uebernachtungen']
    )

    def umsatz_kennzahlen(teil):
        naechte = int(teil['uebernachtungen'].sum())
        umsatz = float(teil['geschaetzter_umsatz'].sum())
        return [len(teil), naechte, umsatz, umsatz / naechte]

    umsatz_zeilen = []
    for hotel, hotel_teil in umsatz_basis.groupby('hotel'):
        for jahr, jahr_teil in hotel_teil.groupby('arrival_date_year'):
            umsatz_zeilen.append([hotel, str(jahr)] + umsatz_kennzahlen(jahr_teil))
        umsatz_zeilen.append([hotel, 'all years'] + umsatz_kennzahlen(hotel_teil))
    umsatz_zeilen.append(['Both hotels', 'all years'] + umsatz_kennzahlen(umsatz_basis))
    umsatz_tabelle = pd.DataFrame(umsatz_zeilen, columns=['Hotel type', 'Arrival year', 'Bookings', 'Nights', 'Estimated accommodation revenue', 'ADR weighted by nights'])
    return umsatz_tabelle


def guest_segment_tables(df_clean):
    """Verteilung der Gästesegmente je Hoteltyp in % (alle Buchungen) und ADR je Segment (eingecheckt, mindestens eine Übernachtung)."""
    guest_dist = pd.crosstab(df_clean['hotel'], df_clean['guest_type'], normalize='index') * 100
    guest_adr = df_clean[df_clean['is_canceled'] == 0].groupby(['hotel', 'guest_type'], observed=True)['adr_basis'].mean().unstack()
    return guest_dist, guest_adr
