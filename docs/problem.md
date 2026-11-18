# Problem brief — MotorMarket auctions (DS iter 2)

## Customer

- **Seller:** Indonesian private owner or small dealer listing a used motorcycle for **timed auction**.
- **Buyer:** Enthusiast or practical rider comparing live lelang on NegoMotor (not just fixed ask).

## Pain

1. **Reserve mis-set** — Reserve above what the market will pay yields `reserve_not_met`; seller thinks the platform “failed” even when bids existed.
2. **Low buyer trust** — Thin photos, missing surat checklist, or undisclosed flaws → **no first bid** before the clock runs out.
3. **Opaque auction state** — Without **live status + bid context** on the index card, shoppers bounce before opening detail.

## Success metrics (measurable)

| Metric | Definition | Iter 2 target (synthetic EDA) |
|--------|------------|-------------------------------|
| **Sell-through** | Share of closed auctions with outcome `sold` | Baseline tracked in `reports/eda_summary.md` |
| **Reserve-not-met rate** | Auctions with bids but reserve unmet | Highlight when reserve/fair > 1.05 |
| **Time-to-first-bid** | Hours from list to first bid | Median reported in EDA; product surfaces countdown + high bid on cards |
| **Listing quality** | Rules score `ready` / `tune` / `risk` | Documented in `docs/listing_quality.md` + unit tests |

## Customer hook (attention moment)

> Open `/market/` — each card shows **status lelang**, **tawaran tertinggi**, and **sisa waktu**; detail adds trust/surat chips and bid panel so buyers bid with context (iter 1: `305f87e`).

## Non-goals (this iteration)

- Production payment or escrow
- Training a new ML reserve model (rules + fair-value model hint only)
- Scraping live third-party marketplaces

## Artifacts

- EDA: `python -m ml.eda_auctions` → `reports/eda_summary.md`
- Listing quality: `ml/listing_quality.py`, `docs/listing_quality.md`
- Charter: [`CHARTER.md`](../CHARTER.md)