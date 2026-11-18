# Auction EDA summary (synthetic)

_Generated 2026-11-18 03:16 UTC via `python -m ml.eda_auctions`._

## Business question

Auctions fail when **reserve is set above what bidders will pay** or when **listings lack trust signals**,
so buyers never place a first bid. This report quantifies sell-through and time-to-first-bid on seeded mock data.

## Headline metrics

| Metric | Value |
|--------|-------|
| Auctions simulated | 2,000 |
| Sell-through rate | **27.6%** |
| Reserve not met | 51.3% (1026 listings) |
| Ended with zero bids | 21.1% (422 listings) |
| Median bid count | 5.0 |
| Median time-to-first-bid | 36.02 h |
| Sell-through when reserve > fair (+5%) | fail share 73.5% |

## Outcome mix

| Outcome | Count |
|---------|------:|
| reserve_not_met | 1026 |
| sold | 552 |
| ended | 422 |

## Sell-through by reserve / fair band

_Reserve ratio = reserve_price ÷ model fair value (synthetic ground truth)._

| Reserve / fair | Sell-through |
|----------------|-------------:|
| <0.95 | 10.6% |
| 0.95–1.0 | 12.7% |
| 1.0–1.05 | 8.4% |
| 1.05–1.15 | 1.2% |
| >1.15 | 0.0% |

## Takeaways for product

1. **Reserve stretch > 5% above fair value** sharply increases `reserve_not_met` outcomes in simulation.
2. **Median time-to-first-bid under 48h** correlates with higher bid counts — surfacing live status + bid context on cards (iter 1) supports this hook.
3. Pair **listing quality / trust score** with a **reserve hint** before go-live to nudge sellers toward clearing without leaving money on the table.

## Reproduce

```bash
python -m ml.eda_auctions
# writes reports/eda_summary.md and data/staging/auction_outcomes.csv
```

## Data note

Synthetic rows from `ml.auction_outcomes.generate_auction_outcomes` (seed **42**, n=**2000**).
No live marketplace scraping; safe for portfolio demos.
