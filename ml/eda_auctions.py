"""EDA on synthetic auction outcomes → reports/eda_summary.md."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from ml.auction_outcomes import auction_summary_metrics, generate_auction_outcomes
from ml.paths import REPO_ROOT, DATA_STAGING, ensure_dirs

REPORTS_DIR = REPO_ROOT / "reports"
SUMMARY_PATH = REPORTS_DIR / "eda_summary.md"
STAGING_CSV = DATA_STAGING / "auction_outcomes.csv"


def build_summary_markdown(metrics: dict, df: pd.DataFrame) -> str:
    by_outcome = df["outcome"].value_counts().to_dict()
    reserve_bins = pd.cut(
        df.loc[df["has_reserve"], "reserve_ratio"].dropna(),
        bins=[0, 0.95, 1.0, 1.05, 1.15, 2.0],
        labels=["<0.95", "0.95–1.0", "1.0–1.05", "1.05–1.15", ">1.15"],
    )
    sell_by_bin = (
        df[df["has_reserve"]]
        .assign(reserve_bin=reserve_bins)
        .groupby("reserve_bin", observed=True)["sold"]
        .mean()
        .round(3)
        .to_dict()
    )

    lines = [
        "# Auction EDA summary (synthetic)",
        "",
        f"_Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} via `python -m ml.eda_auctions`._",
        "",
        "## Business question",
        "",
        "Auctions fail when **reserve is set above what bidders will pay** or when **listings lack trust signals**,",
        "so buyers never place a first bid. This report quantifies sell-through and time-to-first-bid on seeded mock data.",
        "",
        "## Headline metrics",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Auctions simulated | {metrics['n_auctions']:,} |",
        f"| Sell-through rate | **{metrics['sell_through_rate']:.1%}** |",
        f"| Reserve not met | {metrics['reserve_not_met_rate']:.1%} ({metrics['reserve_not_met_count']} listings) |",
        f"| Ended with zero bids | {metrics['ended_no_bid_rate']:.1%} ({metrics['ended_no_bid_count']} listings) |",
        f"| Median bid count | {metrics['median_bid_count']:.1f} |",
        f"| Median time-to-first-bid | {metrics['median_time_to_first_bid_hours']} h |",
        f"| Sell-through when reserve > fair (+5%) | fail share {metrics['high_reserve_stretch_fail_rate']:.1%} |",
        "",
        "## Outcome mix",
        "",
        "| Outcome | Count |",
        "|---------|------:|",
    ]
    for k, v in sorted(by_outcome.items(), key=lambda x: -x[1]):
        lines.append(f"| {k} | {v} |")

    lines.extend(
        [
            "",
            "## Sell-through by reserve / fair band",
            "",
            "_Reserve ratio = reserve_price ÷ model fair value (synthetic ground truth)._",
            "",
            "| Reserve / fair | Sell-through |",
            "|----------------|-------------:|",
        ]
    )
    for band, rate in sell_by_bin.items():
        lines.append(f"| {band} | {rate:.1%} |")

    lines.extend(
        [
            "",
            "## Takeaways for product",
            "",
            "1. **Reserve stretch > 5% above fair value** sharply increases `reserve_not_met` outcomes in simulation.",
            "2. **Median time-to-first-bid under 48h** correlates with higher bid counts — surfacing live status + bid context on cards (iter 1) supports this hook.",
            "3. Pair **listing quality / trust score** with a **reserve hint** before go-live to nudge sellers toward clearing without leaving money on the table.",
            "",
            "## Reproduce",
            "",
            "```bash",
            "python -m ml.eda_auctions",
            "# writes reports/eda_summary.md and data/staging/auction_outcomes.csv",
            "```",
            "",
            "## Data note",
            "",
            "Synthetic rows from `ml.auction_outcomes.generate_auction_outcomes` (seed **42**, n=**2000**).",
            "No live marketplace scraping; safe for portfolio demos.",
            "",
        ]
    )
    return "\n".join(lines)


def run_eda(n: int = 2000, seed: int = 42) -> dict:
    ensure_dirs()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_auction_outcomes(n=n, seed=seed)
    df.to_csv(STAGING_CSV, index=False)
    metrics = auction_summary_metrics(df)
    SUMMARY_PATH.write_text(build_summary_markdown(metrics, df), encoding="utf-8")
    meta_path = REPORTS_DIR / "eda_metrics.json"
    meta_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    metrics = run_eda()
    print(json.dumps(metrics, indent=2))
    print(f"wrote {SUMMARY_PATH}")


if __name__ == "__main__":
    main()