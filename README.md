# Price review for vegetable markets

Cleans the daily vegetable price report.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean rows to `data/processed/market_prices.csv`, the bad rows to `data/processed/rejected_prices.csv` and the counts to `reports/data_quality.json`.
