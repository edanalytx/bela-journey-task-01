"""Tests for the story, on tiny files in tests/fixtures/."""
from pathlib import Path

import pandas as pd

from src.clean_prices import clean

FIX = Path(__file__).parent / 'fixtures'


def run():
    return clean(pd.read_csv(FIX / 'prices.csv'), pd.read_csv(FIX / 'markets.csv'))


def test_ac2_bad_rows_have_a_reason():
    _, rejected, _ = run()
    assert list(rejected['reason']) == ['unknown_market', 'no_arrival', 'no_arrival', 'bad_price']


def test_ac3_price_per_kg_and_value():
    kept, _, _ = run()
    assert len(kept) == 1
    assert kept.iloc[0]['price_per_kg_inr'] == 21.5
    assert kept.iloc[0]['value_inr'] == 25800
    assert kept.iloc[0]['market_name'] == 'Azadnagar'


def test_ac4_counts_add_up():
    _, _, c = run()
    assert c['rows_read'] == 5
    assert c['rows_read'] == c['repeats_removed'] + c['rejected'] + c['kept']
