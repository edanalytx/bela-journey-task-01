# Price review for vegetable markets

Cleans the daily vegetable price report.

## Run it

```bash
make setup
make data
make test
```

`make data` writes the clean rows to `data/processed/market_prices.csv`, the bad rows to `data/processed/rejected_prices.csv` and the counts to `reports/data_quality.json`.

## Data dictionary

`data/processed/market_prices.csv`: one row for each market, vegetable and day.

| Column | Meaning | Unit |
| --- | --- | --- |
| `price_date` | Day of the price report | Date, YYYY-MM-DD |
| `market_code` | Code of the market | Code, like M01 |
| `vegetable` | Vegetable sold | Name |
| `arrival_qtl` | Quantity that came to the market that day | Quintals (1 quintal = 100 kg) |
| `min_price_inr` | Lowest price of the day | ₹ per quintal |
| `max_price_inr` | Highest price of the day | ₹ per quintal |
| `modal_price_inr` | Price most lots were sold at | ₹ per quintal |
| `market_name` | Name of the market, from `markets.csv` | Name |
| `price_per_kg_inr` | Modal price ÷ 100 | ₹ per kg |
| `value_inr` | Arrival × modal price | ₹ |
