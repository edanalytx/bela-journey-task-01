"""Average prices by month and market. An average is always total value / total quantity."""
from pathlib import Path

import pandas as pd

CLEAN = Path('data/processed/market_prices.csv')
OUT = Path('reports/prices')


def average(prices, by):
    """Exact average price per kg for each group, from the two totals."""
    out = prices.groupby(by, as_index=False)[['arrival_qtl', 'value_inr']].sum()
    out['avg_price_per_kg_inr'] = out['value_inr'] / out['arrival_qtl'] / 100
    return out.drop(columns='value_inr')


def monthly(prices):
    return average(prices.assign(month=prices['price_date'].str[:7]), ['vegetable', 'month'])


def price_rise(months):
    rows = []
    for vegetable, g in months.groupby('vegetable'):
        top = g.loc[g['avg_price_per_kg_inr'].idxmax()]
        low, high = g['avg_price_per_kg_inr'].min(), top['avg_price_per_kg_inr']
        rows.append({'vegetable': vegetable, 'lowest_price_inr': low, 'highest_price_inr': high,
                     'highest_month': top['month'], 'rise_pct': (high - low) / low * 100})
    return pd.DataFrame(rows)


def summary(rise, markets):
    top = rise.loc[rise['rise_pct'].idxmax()]
    m = markets[markets['vegetable'] == top['vegetable']]
    m = m.loc[m['avg_price_per_kg_inr'].idxmax()]
    return '\n'.join(['# Vegetable prices, June to September 2025', '',
                      f"- **Biggest rise:** {top['vegetable']}, up {top['rise_pct']:.1f}% "
                      f"(₹{top['lowest_price_inr']:.2f} to ₹{top['highest_price_inr']:.2f} per kg).",
                      f"- **Costliest month:** {top['highest_month']}.",
                      f"- **Costliest market for {top['vegetable']}:** {m['market_name']} ({m['market_code']}), "
                      f"₹{m['avg_price_per_kg_inr']:.2f} per kg over the four months.", ''])


def main():
    prices = pd.read_csv(CLEAN)
    months = monthly(prices)
    rise = price_rise(months)
    markets = average(prices, ['market_code', 'market_name', 'vegetable'])
    OUT.mkdir(parents=True, exist_ok=True)
    months.round({'avg_price_per_kg_inr': 2}).to_csv(OUT / 'monthly_prices.csv', index=False)
    rise.round({'lowest_price_inr': 2, 'highest_price_inr': 2, 'rise_pct': 1}).to_csv(OUT / 'price_rise.csv', index=False)
    markets.drop(columns='arrival_qtl').round(2).to_csv(OUT / 'market_prices.csv', index=False)
    (OUT / 'summary.md').write_text(summary(rise, markets), encoding='utf-8')
    print(summary(rise, markets))


if __name__ == '__main__':
    main()
