"""Gemeinsame Testgrundlage: Importpfad für das Modul und Fixtures für die echten Daten."""
import sys
from pathlib import Path

import pandas as pd
import pytest

PROJEKT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJEKT / 'optimiert'))

import hotel_analysis as ha  # noqa: E402


@pytest.fixture(scope='session')
def rohdaten():
    """Originaldatei, unverändert eingelesen (Tests benötigen kein Netzwerk)."""
    return pd.read_csv(PROJEKT / 'hotel_bookings.csv')


@pytest.fixture(scope='session')
def df_clean(rohdaten):
    """Bereinigte Daten inklusive abgeleiteter Spalten, wie im Skript."""
    return ha.add_derived_columns(ha.clean_data(rohdaten))
