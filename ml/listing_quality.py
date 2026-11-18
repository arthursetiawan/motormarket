"""Auction listing quality score and seller reserve hint (rules-based, transparent)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from ml.trust import assess_listing

CHECKLIST_KEYS = (
    "checklist_front",
    "checklist_side",
    "checklist_odometer",
    "checklist_engine",
    "checklist_surat",
)


@dataclass
class QualityFlag:
    code: str
    severity: str  # info | watch | alert
    message: str


@dataclass
class ListingQualityReport:
    quality_score: int
    label: str  # ready | tune | risk
    trust_score: int
    trust_label: str
    flags: list[QualityFlag] = field(default_factory=list)
    reserve_hint_idr: int | None = None
    reserve_hint_note: str = ""
    suggested_has_reserve: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _idr(x: float) -> int:
    return int(Decimal(str(x)).quantize(Decimal("1000"), rounding=ROUND_HALF_UP))


def assess_auction_listing(
    *,
    make: str | None,
    model_name: str | None,
    year: int | None,
    mileage_km: int | None,
    condition: str | None,
    city: str | None,
    owners_count: int | None,
    start_price: float | None,
    predicted_price: float | None = None,
    deal_score: float | None = None,
    engine_cc: int | None = None,
    has_image: bool = False,
    description: str | None = None,
    stnk_status: str | None = None,
    bpkb_status: str | None = None,
    pajak_mati: bool | None = None,
    plate_number: str | None = None,
    tax_valid_through: int | None = None,
    condition_grade: str = "B",
    known_flaws: str | None = None,
    has_reserve: bool = False,
    reserve_price: float | None = None,
    checklist: dict[str, bool] | None = None,
    bid_count: int = 0,
) -> ListingQualityReport:
    """Combine buyer trust with seller auction-readiness and optional reserve hint."""
    trust = assess_listing(
        make=make,
        model_name=model_name,
        year=year,
        mileage_km=mileage_km,
        condition=condition,
        city=city,
        owners_count=owners_count,
        asking_price=start_price,
        predicted_price=predicted_price,
        deal_score=deal_score,
        engine_cc=engine_cc,
        has_image=has_image,
        description=description,
        stnk_status=stnk_status,
        bpkb_status=bpkb_status,
        pajak_mati=pajak_mati,
        plate_number=plate_number,
        tax_valid_through=tax_valid_through,
    )

    flags: list[QualityFlag] = [
        QualityFlag(f.code, f.severity, f.message) for f in trust.flags
    ]
    score = float(trust.score)

    checklist = checklist or {}
    done = sum(1 for k in CHECKLIST_KEYS if checklist.get(k))
    if done < len(CHECKLIST_KEYS):
        flags.append(
            QualityFlag(
                "photo_checklist_incomplete",
                "watch",
                f"Checklist foto/surat {done}/{len(CHECKLIST_KEYS)} — listing kurang meyakinkan untuk lelang.",
            )
        )
        score -= (len(CHECKLIST_KEYS) - done) * 3

    grade = (condition_grade or "B").upper()
    flaws = (known_flaws or "").strip()
    if grade in ("B", "C") and len(flaws) < 20:
        flags.append(
            QualityFlag(
                "flaws_not_disclosed",
                "watch",
                f"Grade {grade} but known flaws belum dijelaskan — buyer trust turun.",
            )
        )
        score -= 8

    reserve_hint: int | None = None
    reserve_note = ""
    suggested_has_reserve = True

    if predicted_price and predicted_price > 0:
        # Base hint: slight discount to fair for faster first bid, adjusted by trust.
        factor = 0.96 if trust.score >= 80 else 0.93 if trust.score >= 55 else 0.90
        if bid_count == 0 and start_price and start_price > predicted_price * 1.05:
            factor -= 0.02
            flags.append(
                QualityFlag(
                    "start_above_fair",
                    "watch",
                    "Harga awal di atas estimasi wajar — risiko lelang sepi.",
                )
            )
            score -= 6
        reserve_hint = _idr(predicted_price * factor)
        reserve_note = (
            f"Saran reserve ~{_fmt_idr(reserve_hint)} ({factor:.0%} estimasi wajar) "
            "agar reserve tercapai tanpa menahan bid pertama."
        )

        if has_reserve and reserve_price:
            ratio = float(reserve_price) / float(predicted_price)
            if ratio > 1.08:
                flags.append(
                    QualityFlag(
                        "reserve_stretch",
                        "alert",
                        f"Reserve ~{ratio:.0%} dari estimasi wajar — tinggi; simulasi EDA menunjukkan sell-through turun.",
                    )
                )
                score -= 14
            elif ratio < 0.88:
                flags.append(
                    QualityFlag(
                        "reserve_low",
                        "info",
                        f"Reserve ~{ratio:.0%} dari estimasi — cepat laku, cek margin seller.",
                    )
                )
        if trust.score < 55:
            suggested_has_reserve = False
            reserve_note += " Pertimbangkan tanpa reserve sampai skor kepercayaan naik."

    quality = int(max(0, min(100, round(score))))
    if quality >= 78 and not any(f.severity == "alert" for f in flags):
        label = "ready"
    elif quality >= 52:
        label = "tune"
    else:
        label = "risk"

    return ListingQualityReport(
        quality_score=quality,
        label=label,
        trust_score=trust.score,
        trust_label=trust.label,
        flags=flags,
        reserve_hint_idr=reserve_hint,
        reserve_hint_note=reserve_note,
        suggested_has_reserve=suggested_has_reserve,
    )


def _fmt_idr(n: int) -> str:
    return f"Rp {n:,.0f}".replace(",", ".")