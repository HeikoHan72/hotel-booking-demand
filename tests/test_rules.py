"""Tests der Regeln mit kleinen, von Hand gebauten Datensätzen (Bereinigung, abgeleitete Spalten, Randfälle)."""
import numpy as np
import pandas as pd
import pytest

import hotel_analysis as ha


def buchung(**werte):
    """Eine Buchung mit sinnvollen Standardwerten; einzelne Spalten werden überschrieben."""
    standard = dict(
        hotel='City Hotel', is_canceled=0, reservation_status='Check-Out', lead_time=10,
        arrival_date_year=2016, arrival_date_month='July', adults=2, children=0.0, babies=0,
        stays_in_weekend_nights=1, stays_in_week_nights=2, adr=100.0, country='PRT', agent=1.0, company=0.0,
    )
    standard.update(werte)
    return standard


def tabelle(*buchungen):
    return pd.DataFrame(list(buchungen))


# --- clean_data -------------------------------------------------------------------------------

def test_clean_data_fills_missing_values():
    df = tabelle(buchung(children=np.nan, country=np.nan, agent=np.nan, company=np.nan))
    ergebnis = ha.clean_data(df)
    zeile = ergebnis.iloc[0]
    assert zeile['children'] == 0 and zeile['country'] == 'Unknown' and zeile['agent'] == 0 and zeile['company'] == 0


def test_clean_data_removes_bookings_without_any_guest():
    df = tabelle(buchung(), buchung(adults=0, children=0.0, babies=0))
    assert len(ha.clean_data(df)) == 1


def test_clean_data_missing_children_counts_as_zero_for_guest_filter():
    # Fehlende children werden zuerst mit 0 gefüllt; ohne Erwachsene und Babys ist die Buchung dann gastlos.
    df = tabelle(buchung(adults=0, children=np.nan, babies=0))
    assert len(ha.clean_data(df)) == 0


@pytest.mark.parametrize('werte', [dict(adults=0, children=1.0, babies=0), dict(adults=0, children=0.0, babies=1)])
def test_clean_data_keeps_bookings_with_only_children_or_babies(werte):
    assert len(ha.clean_data(tabelle(buchung(**werte)))) == 1


def test_clean_data_does_not_modify_input():
    df = tabelle(buchung(children=np.nan), buchung(adults=0, children=0.0, babies=0))
    kopie = df.copy()
    ha.clean_data(df)
    pd.testing.assert_frame_equal(df, kopie)


# --- add_derived_columns ----------------------------------------------------------------------

def test_nights_is_sum_of_weekend_and_week_nights():
    df = tabelle(buchung(stays_in_weekend_nights=2, stays_in_week_nights=3))
    assert ha.add_derived_columns(df)['nights'].tolist() == [5]


def test_adr_basis_is_missing_without_overnight_stay():
    df = tabelle(buchung(stays_in_weekend_nights=0, stays_in_week_nights=0, adr=80.0), buchung(adr=80.0))
    ergebnis = ha.add_derived_columns(df)
    assert pd.isna(ergebnis['adr_basis'].iloc[0])
    assert ergebnis['adr_basis'].iloc[1] == 80.0


def test_adr_basis_keeps_zero_negative_and_extreme_values():
    # ADR-Nullwerte, der negative Wert und positive Extremwerte bleiben bei mindestens einer Übernachtung erhalten.
    df = tabelle(buchung(adr=0.0), buchung(adr=-6.38), buchung(adr=5400.0))
    assert ha.add_derived_columns(df)['adr_basis'].tolist() == [0.0, -6.38, 5400.0]


def test_country_iso3_corrects_only_known_codes():
    df = tabelle(buchung(country='CN'), buchung(country='TMP'), buchung(country='CHN'), buchung(country='Unknown'), buchung(country='DEU'))
    ergebnis = ha.add_derived_columns(df)
    assert ergebnis['country_iso3'].tolist() == ['CHN', 'TLS', 'CHN', 'Unknown', 'DEU']
    assert ergebnis['country'].tolist() == ['CN', 'TMP', 'CHN', 'Unknown', 'DEU']  # Originalspalte bleibt


def test_month_is_ordered_categorical():
    df = tabelle(buchung(arrival_date_month='March'), buchung(arrival_date_month='January'))
    monat = ha.add_derived_columns(df)['arrival_date_month']
    assert monat.dtype.ordered and list(monat.cat.categories) == ha.MONATE
    assert monat.min() == 'January'


def test_add_derived_columns_does_not_modify_input():
    df = tabelle(buchung())
    spalten = list(df.columns)
    ha.add_derived_columns(df)
    assert list(df.columns) == spalten


# --- define_guest_type ------------------------------------------------------------------------

@pytest.mark.parametrize('adults, children, babies, erwartet', [
    (1, 0, 0, 'Single'),
    (2, 0, 0, 'Couple'),
    (1, 1, 0, 'Family'),
    (2, 0, 1, 'Family'),
    (3, 1, 0, 'Family'),          # drei Erwachsene mit Kind zählen als Family, nicht als Gruppe
    (0, 1, 0, 'Children only'),
    (0, 0, 2, 'Children only'),
    (3, 0, 0, 'Group (3+ adults)'),
    (10, 0, 0, 'Group (3+ adults)'),
])
def test_define_guest_type(adults, children, babies, erwartet):
    zeile = pd.Series(dict(adults=adults, children=float(children), babies=babies))
    assert ha.define_guest_type(zeile) == erwartet


# --- Auswertungsfunktionen ---------------------------------------------------------------------

def test_country_ranking_counts_only_checked_in_and_excludes_unknown():
    df = ha.add_derived_columns(tabelle(
        buchung(country='PRT'), buchung(country='PRT'), buchung(country='DEU'),
        buchung(country='Unknown'), buchung(country='FRA', is_canceled=1, reservation_status='Canceled'),
    ))
    ranking, gesamt, ohne_land = ha.country_ranking(df)
    assert gesamt == 4                      # eingecheckte Buchungen, auch ohne Landesangabe
    assert ohne_land == 1
    assert ranking['Country_ISO3'].tolist() == ['PRT', 'DEU']
    assert ranking['Percent'].tolist() == [50.0, 25.0]    # Anteil an allen eingecheckten Buchungen


def test_country_ranking_ties_share_the_same_rank():
    df = ha.add_derived_columns(tabelle(buchung(country='PRT'), buchung(country='DEU'), buchung(country='FRA'), buchung(country='FRA')))
    ranking, _, _ = ha.country_ranking(df)
    raenge = dict(zip(ranking['Country_ISO3'], ranking['Rank'], strict=True))
    assert raenge == {'FRA': 1, 'PRT': 2, 'DEU': 2}


def test_country_ranking_merges_cn_into_chn():
    df = ha.add_derived_columns(tabelle(buchung(country='CN'), buchung(country='CHN')))
    ranking, _, _ = ha.country_ranking(df)
    assert ranking['Country_ISO3'].tolist() == ['CHN'] and ranking['Bookings'].tolist() == [2]


def test_cancellation_table_separates_cancellations_and_no_shows():
    df = tabelle(
        buchung(), buchung(),
        buchung(is_canceled=1, reservation_status='Canceled'),
        buchung(is_canceled=1, reservation_status='No-Show'),
        buchung(hotel='Resort Hotel'),
    )
    t = ha.cancellation_table(df)
    city = t.loc['City Hotel']
    assert [city['Checked in'], city['Canceled'], city['No-show'], city['Total bookings']] == [2, 1, 1, 4]
    assert city['Share canceled (%)'] == pytest.approx(25.0)
    assert city['Share no-show (%)'] == pytest.approx(25.0)
    assert city['Share combined (%)'] == pytest.approx(50.0)
    assert t.loc['Resort Hotel', 'Share combined (%)'] == 0.0


def test_lead_time_stats_labels_and_values():
    df = tabelle(buchung(lead_time=10), buchung(lead_time=30), buchung(lead_time=100, is_canceled=1, reservation_status='Canceled'))
    t = ha.lead_time_stats(df)
    assert t['Booking status'].tolist() == [ha.STATUS_LABELS[0], ha.STATUS_LABELS[1]]
    assert t['Mean'].tolist() == [20.0, 100.0]
    assert t['Median'].tolist() == [20.0, 100.0]
    assert t['Maximum'].tolist() == [30, 100]


def test_monthly_adr_excludes_zero_night_and_canceled_and_keeps_calendar_order():
    df = ha.add_derived_columns(tabelle(
        buchung(arrival_date_month='March', adr=100.0),
        buchung(arrival_date_month='March', adr=200.0),
        buchung(arrival_date_month='March', adr=999.0, stays_in_weekend_nights=0, stays_in_week_nights=0),   # keine Übernachtung
        buchung(arrival_date_month='March', adr=999.0, is_canceled=1, reservation_status='Canceled'),        # nicht eingecheckt
        buchung(arrival_date_month='January', adr=50.0),
    ))
    t = ha.monthly_adr_table(df)
    assert list(t.index) == ['January', 'March']            # Kalenderreihenfolge, nicht alphabetisch
    assert t.loc['March', 'City Hotel 2016'] == 150.0
    assert t.loc['January', 'City Hotel 2016'] == 50.0


def test_monthly_adr_leaves_months_without_data_empty():
    df = ha.add_derived_columns(tabelle(buchung(arrival_date_year=2015, arrival_date_month='July'), buchung(arrival_date_year=2016, arrival_date_month='May')))
    t = ha.monthly_adr_table(df)
    assert pd.isna(t.loc['May', 'City Hotel 2015']) and pd.isna(t.loc['July', 'City Hotel 2016'])


def test_estimated_revenue_uses_nights_weighted_adr():
    # 1 Nacht zu 100 und 3 Nächte zu 200: gewichteter ADR = 700 / 4 = 175, einfacher Mittelwert wäre 150.
    df = ha.add_derived_columns(tabelle(
        buchung(stays_in_weekend_nights=0, stays_in_week_nights=1, adr=100.0),
        buchung(stays_in_weekend_nights=1, stays_in_week_nights=2, adr=200.0),
    ))
    t = ha.estimated_revenue_table(df)
    assert t['Arrival year'].tolist() == ['2016', 'all years', 'all years']
    assert t['Hotel type'].tolist() == ['City Hotel', 'City Hotel', 'Both hotels']
    zeile = t.iloc[-1]
    assert (zeile['Bookings'], zeile['Nights']) == (2, 4)
    assert zeile['Estimated accommodation revenue'] == pytest.approx(700.0)
    assert zeile['ADR weighted by nights'] == pytest.approx(175.0)


def test_estimated_revenue_excludes_zero_night_and_canceled_bookings():
    df = ha.add_derived_columns(tabelle(
        buchung(adr=100.0, stays_in_weekend_nights=0, stays_in_week_nights=2),
        buchung(adr=500.0, stays_in_weekend_nights=0, stays_in_week_nights=0),
        buchung(adr=500.0, is_canceled=1, reservation_status='No-Show'),
    ))
    zeile = ha.estimated_revenue_table(df).iloc[-1]
    assert (zeile['Bookings'], zeile['Nights'], zeile['Estimated accommodation revenue']) == (1, 2, 200.0)


def test_guest_segment_tables_shares_sum_to_100_and_adr_only_checked_in():
    df = ha.add_derived_columns(tabelle(
        buchung(adults=1, adr=60.0), buchung(adults=2, adr=100.0), buchung(adults=2, adr=120.0),
        buchung(adults=2, adr=900.0, is_canceled=1, reservation_status='Canceled'),
    ))
    verteilung, adr = ha.guest_segment_tables(df)
    assert verteilung.loc['City Hotel'].sum() == pytest.approx(100.0)
    assert verteilung.loc['City Hotel', 'Couple'] == pytest.approx(75.0)    # Basis: alle Buchungen, auch stornierte
    assert adr.loc['City Hotel', 'Couple'] == pytest.approx(110.0)          # Basis: nur eingecheckte
