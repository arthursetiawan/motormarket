# Listing quality score & reserve hint

Rules-based signals for **seller ops** and DS iter 2 — complements buyer-facing `ml/trust.py`.

## Purpose

Before (or during) a timed auction, answer:

1. Is this listing **ready** for buyers to trust and bid?
2. What **reserve** band is likely to clear without choking first bids?

## API (Python)

```python
from ml.listing_quality import assess_auction_listing

report = assess_auction_listing(
    make="Honda",
    model_name="PCX 160",
    year=2022,
    mileage_km=12000,
    condition="good",
    city="Jakarta",
    owners_count=1,
    start_price=28_500_000,
    predicted_price=30_000_000,
    deal_score=5.0,
    has_image=True,
    description="PCX single owner, service record lengkap.",
    stnk_status="lengkap",
    bpkb_status="ada",
    condition_grade="A",
    known_flaws="",
    has_reserve=True,
    reserve_price=31_500_000,
    checklist={
        "checklist_front": True,
        "checklist_side": True,
        "checklist_odometer": True,
        "checklist_engine": True,
        "checklist_surat": True,
    },
)
```

### Fields

| Field | Meaning |
|-------|---------|
| `quality_score` | 0–100 auction readiness (trust + disclosure + checklist) |
| `label` | `ready` · `tune` · `risk` |
| `trust_score` / `trust_label` | Passed through from `assess_listing` |
| `flags` | Actionable codes (`reserve_stretch`, `photo_checklist_incomplete`, …) |
| `reserve_hint_idr` | Suggested reserve (IDR, rounded Rp 1.000) |
| `reserve_hint_note` | Bahasa explanation for seller UI |
| `suggested_has_reserve` | `False` when trust is very low — consider no-reserve badge path |

## Rules summary

1. **Trust base** — Full `ml/trust.py` assessment on listing attributes (surat, mileage, deal vs model fair value).
2. **Photo/surat checklist** — Five booleans (`checklist_*`); −3 points each missing item.
3. **Disclosure** — Grade B/C requires `known_flaws` text (≥ 20 chars) or −8 and `flaws_not_disclosed`.
4. **Reserve stretch** — If `reserve_price / predicted_price > 1.08` → `reserve_stretch` (alert), −14.
5. **Start price** — If `start_price > 1.05 × predicted` → `start_above_fair` (watch).
6. **Reserve hint** — `predicted_price × factor` where factor is 0.96 (high trust), 0.93 (review), or 0.90 (caution); extra −0.02 if zero bids and high start.

## Relationship to product UI

- **Buyers** still see trust badges and surat chips on detail (unchanged).
- **Sellers** can consume `reserve_hint_*` in create/edit flows or ops tooling in a later iter (API/UI chip is iter 3 per program plan).

## Tests

```bash
python manage.py test market.tests.test_listing_quality
```

## References

- EDA motivation: [`reports/eda_summary.md`](../reports/eda_summary.md)
- Problem brief: [`docs/problem.md`](problem.md)