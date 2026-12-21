"""Referenztests gegen die echten Daten (hotel_bookings.csv). Die Werte wurden unabhängig aus der CSV nachgerechnet."""
import pandas as pd
import pytest

import hotel_analysis as ha


def test_cleaning_reference_counts(rohdaten, df_clean):
    assert len(rohdaten) == 119390
    assert len(df_clean) == 119210                      # 180 Buchungen ohne Gäste entfernt
    assert rohdaten[['children', 'country', 'agent', 'company']].isna().sum().tolist() == [4, 488, 16340, 112593]
    assert df_clean[['children', 'country', 'agent', 'company']].isna().sum().sum() == 0


def test_cleaning_leaves_raw_data_unchanged(rohdaten):
    ha.add_derived_columns(ha.clean_data(rohdaten))
    assert len(rohdaten) == 119390 and rohdaten['children'].isna().sum() == 4 and 'nights' not in rohdaten.columns


def test_adr_basis_reference(df_clean):
    eingecheckt = df_clean[df_clean['is_canceled'] == 0]
    assert len(eingecheckt) == 75011
    assert eingecheckt['adr_basis'].notna().sum() == 74389      # 622 eingecheckte Buchungen ohne Übernachtung
    assert (eingecheckt['adr_basis'] == 0).sum() == 1000        # ADR-Nullwerte bleiben erhalten
    assert df_clean['adr_basis'].min() == pytest.approx(-6.38)
    assert df_clean['adr_basis'].max() == 5400.0


def test_country_ranking_reference(df_clean):
    ranking, gesamt, ohne_land = ha.country_ranking(df_clean)
    assert (gesamt, ohne_land, len(ranking), ranking['Bookings'].sum()) == (75011, 421, 164, 74590)
    assert not {'CN', 'TMP', 'Unknown'} & set(ranking['Country_ISO3'])
    zahlen = dict(zip(ranking['Country_ISO3'], ranking['Bookings'], strict=True))
    assert (zahlen['PRT'], zahlen['GBR'], zahlen['FRA'], zahlen['CHN'], zahlen['TLS']) == (20977, 9668, 8468, 1562, 2)
    assert ranking.loc[ranking['Country_ISO3'] == 'PRT', 'Rank'].iloc[0] == 1


def test_cancellation_table_reference(df_clean):
    t = ha.cancellation_table(df_clean)
    spalten = ['Checked in', 'Canceled', 'No-show', 'Total bookings']
    assert t.loc['City Hotel', spalten].tolist() == [46084, 32164, 915, 79163]
    assert t.loc['Resort Hotel', spalten].tolist() == [28927, 10829, 291, 40047]
    assert t.loc['City Hotel', 'Share combined (%)'] == pytest.approx(41.79, abs=0.005)
    assert t.loc['Resort Hotel', 'Share combined (%)'] == pytest.approx(27.77, abs=0.005)


def test_lead_time_reference(df_clean):
    t = ha.lead_time_stats(df_clean).set_index('Booking status')
    eingecheckt, storniert = t.loc[ha.STATUS_LABELS[0]], t.loc[ha.STATUS_LABELS[1]]
    assert eingecheckt['Mean'] == pytest.approx(80.082, abs=0.001) and eingecheckt['Median'] == 45
    assert storniert['Mean'] == pytest.approx(144.886, abs=0.001) and storniert['Median'] == 113
    assert (eingecheckt['Maximum'], storniert['Maximum']) == (737, 629)


def test_monthly_adr_reference(df_clean):
    t = ha.monthly_adr_table(df_clean)
    assert t.shape == (12, 6) and list(t.index) == ha.MONATE
    assert t.loc['January', 'City Hotel 2016'] == pytest.approx(75.872, abs=0.001)
    assert t.loc['August', 'Resort Hotel 2017'] == pytest.approx(202.416, abs=0.001)
    assert pd.isna(t.loc['January', 'City Hotel 2015'])            # Daten beginnen im Juli 2015
    assert pd.isna(t.loc['September', 'City Hotel 2017'])          # Daten enden im August 2017


def test_estimated_revenue_reference(df_clean):
    t = ha.estimated_revenue_table(df_clean).set_index(['Hotel type', 'Arrival year'])
    gesamt = t.loc[('Both hotels', 'all years')]
    assert (gesamt['Bookings'], gesamt['Nights']) == (74389, 254292)
    assert gesamt['Estimated accommodation revenue'] == pytest.approx(25986912.23, abs=0.01)
    assert gesamt['ADR weighted by nights'] == pytest.approx(102.19, abs=0.005)
    city, resort = t.loc[('City Hotel', 'all years')], t.loc[('Resort Hotel', 'all years')]
    assert (city['Bookings'], city['Nights']) == (45833, 134468)
    assert (resort['Bookings'], resort['Nights']) == (28556, 119824)
    assert city['Estimated accommodation revenue'] == pytest.approx(14385342.00, abs=0.01)
    assert resort['Estimated accommodation revenue'] == pytest.approx(11601570.23, abs=0.01)
    assert city['Estimated accommodation revenue'] + resort['Estimated accommodation revenue'] == pytest.approx(gesamt['Estimated accommodation revenue'])


def test_guest_segments_reference(df_clean):
    anzahl = df_clean.groupby(['hotel', 'guest_type']).size()
    assert anzahl[('City Hotel', 'Children only')] == 223            # Segment kommt nur im City Hotel vor
    assert ('Resort Hotel', 'Children only') not in anzahl.index
    assert df_clean['guest_type'].value_counts().to_dict() == {
        'Couple': 81560, 'Single': 22577, 'Family': 9109, 'Group (3+ adults)': 5741, 'Children only': 223}
    verteilung, adr = ha.guest_segment_tables(df_clean)
    assert verteilung.sum(axis=1).tolist() == pytest.approx([100.0, 100.0])
    assert verteilung.loc['City Hotel', 'Couple'] == pytest.approx(67.615, abs=0.001)
    assert adr.loc['City Hotel', 'Family'] == pytest.approx(150.156, abs=0.001)
    assert adr.loc['City Hotel', 'Children only'] == pytest.approx(78.771, abs=0.001)
    assert pd.isna(adr.loc['Resort Hotel', 'Children only'])
