"""Clean the daily vegetable prices: set bad rows aside with a reason and add the price per kg and the value."""
import json
from pathlib import Path

import pandas as pd

RAW = Path('data/raw')
OUT = Path('data/processed')
REPORT = Path('reports/data_quality.json')
KEY = ['price_date', 'market_code', 'vegetable']


def clean(prices, markets):
    """Return (clean rows, rejected rows, counts)."""
    rows = prices.drop_duplicates(KEY, keep='first')
    reason = pd.Series('', index=rows.index)
    modal = rows['modal_price_inr']
    reason[~modal.between(rows['min_price_inr'], rows['max_price_inr'])] = 'bad_price'
    reason[rows['arrival_qtl'].fillna(0) <= 0] = 'no_arrival'
    reason[~rows['market_code'].isin(markets['market_code'])] = 'unknown_market'

    rejected = rows[reason != ''].assign(reason=reason[reason != ''])
    kept = rows[reason == ''].merge(markets[['market_code', 'market_name']], on='market_code', validate='many_to_one')
    kept['price_per_kg_inr'] = (kept['modal_price_inr'] / 100).round(2)
    kept['value_inr'] = (kept['arrival_qtl'] * kept['modal_price_inr']).round(2)
    counts = {'rows_read': len(prices), 'repeats_removed': len(prices) - len(rows),
              'rejected': len(rejected), 'kept': len(kept)}
    return kept, rejected, counts


def main():
    prices = pd.read_csv(RAW / 'market_prices.csv')
    kept, rejected, counts = clean(prices, pd.read_csv(RAW / 'markets.csv'))
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    kept.to_csv(OUT / 'market_prices.csv', index=False)
    rejected.to_csv(OUT / 'rejected_prices.csv', index=False)
    REPORT.write_text(json.dumps(counts, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(counts))


if __name__ == '__main__':
    main()
