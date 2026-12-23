"""One test for each point. The tiny file has 2 vegetables, 2 months and 2 markets, worked out by hand."""
from pathlib import Path

import pandas as pd
import pytest

from src.price_report import average, monthly, price_rise, summary

TINY = pd.read_csv(Path(__file__).parent / 'fixtures' / 'clean.csv')
MARKETS = average(TINY, ['market_code', 'market_name', 'vegetable'])


def test_ac1_average_is_weighted_by_quantity():
    got = monthly(TINY).set_index(['vegetable', 'month'])['avg_price_per_kg_inr']
    assert got[('Onion', '2025-06')] == pytest.approx(27.5)       # not 25


def test_ac2_rise_from_lowest_to_highest_month():
    rise = price_rise(monthly(TINY)).set_index('vegetable')
    assert rise.loc['Tomato', 'rise_pct'] == pytest.approx(125.0)      # 20 to 45
    assert rise.loc['Tomato', 'highest_month'] == '2025-07'


def test_ac3_one_row_for_each_market_and_vegetable():
    got = MARKETS.set_index(['market_code', 'vegetable'])['avg_price_per_kg_inr']
    assert got[('M01', 'Onion')] == pytest.approx(28.0)       # 140000 / 50 / 100
    assert got[('M02', 'Tomato')] == pytest.approx(40.0)      # 60000 / 15 / 100
    assert len(pd.read_csv('reports/prices/market_prices.csv')) == 48


def test_ac4_summary_explains_the_biggest_rise():
    text = summary(price_rise(monthly(TINY)), MARKETS)
    assert 'Tomato, up 125.0%' in text and '2025-07' in text and 'Chandpur (M02)' in text
