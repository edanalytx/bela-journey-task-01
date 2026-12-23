"""One test for each cleaning rule. Each tiny file has one bad row and two good rows."""
import json
from io import StringIO
from pathlib import Path

import pandas as pd

from src.clean_prices import KEY, clean

HEAD = 'price_date,market_code,vegetable,arrival_qtl,min_price_inr,max_price_inr,modal_price_inr\n'
GOOD = '2025-06-02,M01,Onion,12,1900,2400,2150\n2025-06-02,M01,Potato,20,1100,1500,1300\n'
MARKETS = pd.DataFrame({'market_code': ['M01'], 'market_name': ['Azadnagar']})


def run(bad):
    return clean(pd.read_csv(StringIO(HEAD + GOOD + bad)), MARKETS)


def check(bad, vegetable, reason):
    kept, rejected, _ = run(bad)
    assert len(kept) == 2 and vegetable not in set(kept['vegetable'])
    assert list(zip(rejected['vegetable'], rejected['reason'])) == [(vegetable, reason)]


def test_repeated_row_is_kept_once():
    kept, rejected, counts = run('2025-06-02,M01,Onion,12,1900,2400,2150\n')
    assert len(kept) == 2 and len(rejected) == 0 and counts['repeats_removed'] == 1


def test_unknown_market_is_rejected():
    check('2025-06-02,M99,Tomato,5,1000,1400,1200\n', 'Tomato', 'unknown_market')


def test_blank_arrival_is_rejected():
    check('2025-06-02,M01,Tomato,,1000,1400,1200\n', 'Tomato', 'no_arrival')


def test_modal_price_outside_low_and_high_is_rejected():
    check('2025-06-02,M01,Tomato,5,1000,1400,1900\n', 'Tomato', 'bad_price')


def test_real_counts_add_up_and_repeats_are_really_gone():
    c = json.loads(Path('reports/data_quality.json').read_text(encoding='utf-8'))
    raw = pd.read_csv('data/raw/market_prices.csv')
    repeats = int(raw.duplicated(KEY).sum())       # counted again here, straight from the raw file
    shown = f'{c}, repeats in the raw file: {repeats}'
    assert c['rows_read'] == len(raw), shown
    assert c['rows_read'] == c['repeats_removed'] + c['rejected'] + c['kept'], shown
    assert c['repeats_removed'] == repeats, shown
