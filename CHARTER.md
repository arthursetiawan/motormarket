# MotorMarket program charter

**Product name:** NegoMotor (package paths: `motormarket` / `market`)

## Business idea (one line)

Enthusiast **motorcycle marketplace and auctions** for Indonesia — discover listings, bid with confidence, and close deals on-platform.

## North star

Recruiters and riders can open a **credible auction UX** in under a minute: browse filtered listings, see live bid state and time-to-close, open detail, and understand trust/fair-value signals without running a full production stack.

## Primary demo

| Surface | URL |
|---------|-----|
| Static recruiter demo (GitHub Pages) | https://arthursetiawan.github.io/motormarket/ |
| Full Django app (this repo) | Clone + [runbook](docs/RUNBOOK.md) → http://127.0.0.1:8000/market/ |

## In scope (this repo)

- Server-rendered **listings index + auction detail** (bid, proxy bid, soft close, watchlist)
- ML-assisted **fair value, trust, and market anomaly** badges on listings
- Indonesia product fit: surat checklist, KYC gate for bid/sell, financing estimator, fleet packs (B2B)
- Optional static Pages demo under `docs/portfolio/` (deployed via Actions)

## Non-goals

- Real payment gateway (Midtrans/Xendit) — simulated platform fee unlock only
- Employer / PACCAR proprietary data or fake production metrics in marketing copy
- Replacing Django templates with a required React SPA (`frontend/` stays optional)
- 24/7 autonomous trading or production SLO claims

## Success checks (definition of done)

```bash
python manage.py check
python manage.py test market.tests
python manage.py runserver
# Listings: http://127.0.0.1:8000/market/ — cards show tawaran tertinggi + sisa waktu lelang
# Detail:   http://127.0.0.1:8000/market/motorcycle/<id>/ — bid panel + lelang panel
```

After pushes to `main`, GitHub Actions publishes the static demo (see `docs/portfolio/PUBLISH.md`).

## Maintainer context

Aligned with the portfolio [repo program registry](https://github.com/arthursetiawan/arthursetiawan.github.io/blob/main/docs/repo-program-registry.md) (MotorMarket row). Update this charter when the business idea or demo URL changes.