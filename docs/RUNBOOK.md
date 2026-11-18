# MotorMarket runbook

Quick paths for **local dev**, **smoke test**, and **GitHub Pages demo**.

## 1. Local Django (full app)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser   # optional
python manage.py seed_market       # sample listings + bids
python manage.py runserver
```

| URL | What to verify |
|-----|----------------|
| http://127.0.0.1:8000/market/ | Filter bar; cards show **tawaran tertinggi** or starting price + **sisa waktu lelang** |
| http://127.0.0.1:8000/market/motorcycle/1/ | Trust/surat chips, lelang panel, bid form |
| http://127.0.0.1:8000/accounts/signup/ | KYC fields (NIK, DOB, selfie) |

Optional ML:

```bash
python manage.py train_price_model
python manage.py score_listings
```

### Tests

```bash
python manage.py check
python manage.py test market.tests
```

### Realtime bids (optional)

Requires Redis + Daphne:

```bash
daphne -b 0.0.0.0 -p 8000 motormarket.asgi:application
```

## 2. Static GitHub Pages demo

Source: `docs/portfolio/`. Workflow: `.github/workflows/pages.yml`.

- Push to **`main`** (or run **Actions → Deploy portfolio to GitHub Pages**)
- Live: https://arthursetiawan.github.io/motormarket/

See also `docs/portfolio/PUBLISH.md` for copying into `arthursetiawan.github.io`.

## 3. Docker Compose

```bash
docker compose up --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_market
```

App: http://localhost:8000

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `AccountMiddleware` error | Ensure `allauth.account.middleware.AccountMiddleware` in `settings.py` |
| No listings after migrate | Run `python manage.py seed_market` |
| WebSocket bids idle | Start Redis; use Daphne ASGI entrypoint |

Program charter: [`CHARTER.md`](../CHARTER.md) at repo root.