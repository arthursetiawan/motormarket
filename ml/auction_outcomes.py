"""Synthetic closed-auction outcomes for EDA (portfolio-safe, no live scraping)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from ml.generate import generate_sold_listings

AUCTION_DURATION_HOURS = 168  # 7 days


@dataclass
class AuctionOutcomeRow:
    auction_id: str
    listing_id: str
    make: str
    model_name: str
    city: str
    condition: str
    fair_value_idr: float
    start_price_idr: float
    has_reserve: bool
    reserve_price_idr: float | None
    reserve_ratio: float | None
    bid_count: int
    time_to_first_bid_hours: float | None
    high_bid_idr: float
    outcome: str  # sold | reserve_not_met | ended
    sold: bool


def _simulate_high_bid(
    rng: np.random.Generator,
    fair: float,
    start: float,
    reserve: float | None,
    has_reserve: bool,
    trust_prior: float,
) -> tuple[int, float | None, float]:
    """Return bid_count, time_to_first_bid (hours), high_bid."""
    # More trust + lower reserve → more bidders and higher close.
    reserve_stretch = 1.0
    if has_reserve and reserve and fair > 0:
        reserve_stretch = float(reserve) / fair

    interest = trust_prior * (1.15 - 0.35 * max(reserve_stretch - 0.95, 0))
    interest = float(np.clip(interest, 0.08, 0.95))
    if rng.random() > interest:
        return 0, None, float(start)

    bid_count = int(rng.integers(1, 14))
    if bid_count == 1:
        bid_count = 1
    ttf = float(rng.uniform(0.5, 72.0))
    lift = float(rng.uniform(0.02, 0.22))
    if reserve_stretch > 1.08:
        lift *= max(0.35, 1.4 - reserve_stretch)
    high = max(start, fair * (1 - 0.06 + lift))
    if has_reserve and reserve:
        high = min(high, float(reserve) * float(rng.uniform(0.88, 1.02)))
    return bid_count, ttf, high


def generate_auction_outcomes(n: int = 2000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    base = generate_sold_listings(n=n, seed=seed)
    rows: list[dict] = []

    for i, row in base.iterrows():
        fair = float(row["sold_price"])
        start = float(round(fair * float(rng.uniform(0.62, 0.88)), -3))
        has_reserve = bool(rng.random() < 0.72)
        reserve_ratio = None
        reserve_price = None
        if has_reserve:
            reserve_ratio = float(rng.choice([0.88, 0.94, 0.98, 1.02, 1.08, 1.15, 1.22], p=[0.12, 0.18, 0.22, 0.18, 0.14, 0.10, 0.06]))
            reserve_price = float(round(fair * reserve_ratio, -3))

        # Trust proxy from papers + condition (synthetic).
        trust_prior = 0.55
        if row["condition"] in ("excellent", "good"):
            trust_prior += 0.12
        if row["owners_count"] <= 2:
            trust_prior += 0.08
        trust_prior = float(np.clip(trust_prior + rng.normal(0, 0.06), 0.2, 0.95))

        bid_count, ttf, high = _simulate_high_bid(rng, fair, start, reserve_price, has_reserve, trust_prior)

        outcome = "ended"
        sold = False
        if bid_count == 0:
            outcome = "ended"
        elif not has_reserve or reserve_price is None:
            outcome = "sold"
            sold = True
        elif high >= reserve_price:
            outcome = "sold"
            sold = True
        else:
            outcome = "reserve_not_met"

        listed = datetime.fromisoformat(str(row["listed_at"]))
        ends = listed + timedelta(hours=AUCTION_DURATION_HOURS)

        payload = AuctionOutcomeRow(
            auction_id=f"auc-{i:05d}",
            listing_id=str(row["listing_id"]),
            make=str(row["make"]),
            model_name=str(row["model_name"]),
            city=str(row["city"]),
            condition=str(row["condition"]),
            fair_value_idr=fair,
            start_price_idr=start,
            has_reserve=has_reserve,
            reserve_price_idr=reserve_price,
            reserve_ratio=reserve_ratio,
            bid_count=bid_count,
            time_to_first_bid_hours=ttf,
            high_bid_idr=high,
            outcome=outcome,
            sold=sold,
        )
        d = asdict(payload)
        d["listed_at"] = listed.isoformat()
        d["ended_at"] = ends.isoformat()
        rows.append(d)

    return pd.DataFrame(rows)


def auction_summary_metrics(df: pd.DataFrame) -> dict[str, float | int]:
    n = len(df)
    sold = int(df["sold"].sum())
    sell_through = sold / n if n else 0.0
    rnm = int((df["outcome"] == "reserve_not_met").sum())
    ended = int((df["outcome"] == "ended").sum())
    with_bids = df[df["bid_count"] > 0]
    ttf = with_bids["time_to_first_bid_hours"].dropna()
    med_ttf = float(ttf.median()) if len(ttf) else float("nan")
    med_bids = float(df["bid_count"].median())
    reserve_df = df[df["has_reserve"] & df["reserve_ratio"].notna()]
    stretch = reserve_df[reserve_df["reserve_ratio"] > 1.05]
    stretch_fail = stretch[stretch["outcome"] == "reserve_not_met"]
    stretch_fail_rate = len(stretch_fail) / len(stretch) if len(stretch) else 0.0
    return {
        "n_auctions": n,
        "sell_through_rate": round(sell_through, 4),
        "reserve_not_met_count": rnm,
        "reserve_not_met_rate": round(rnm / n, 4) if n else 0.0,
        "ended_no_bid_count": ended,
        "ended_no_bid_rate": round(ended / n, 4) if n else 0.0,
        "median_bid_count": med_bids,
        "median_time_to_first_bid_hours": round(med_ttf, 2) if med_ttf == med_ttf else None,
        "high_reserve_stretch_fail_rate": round(stretch_fail_rate, 4),
    }