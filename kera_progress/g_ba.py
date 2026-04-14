"""
G-BA-oriented progression flags (CXL reimbursement screening).

Thresholds (within follow-up interval; 12-month window optional when dates provided):
- Kmax: increase >= 1.0 D
- Astigmatism: increase >= 1.0 D
- Pachymetry: decrease >= 2% OR >= 10 µm
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from kera_progress.models import DeltaBlock, GBAResult, VisitValues


def _months_apart(iso_a: Optional[str], iso_b: Optional[str]) -> Optional[float]:
    if not iso_a or not iso_b:
        return None
    try:
        a = datetime.fromisoformat(iso_a.replace("Z", "+00:00"))
        b = datetime.fromisoformat(iso_b.replace("Z", "+00:00"))
    except ValueError:
        return None
    return abs((b - a).days / 30.437)


def evaluate_progression(
    bl: Optional["VisitValues"],
    fu: Optional["VisitValues"],
    deltas: Optional["DeltaBlock"],
    *,
    baseline_date_iso: Optional[str] = None,
    followup_date_iso: Optional[str] = None,
) -> "GBAResult":
    from kera_progress.models import GBAResult

    r = GBAResult(eligible=False, within_12_months=None, criteria_met=[], human_readable=[])

    months = _months_apart(baseline_date_iso, followup_date_iso)
    if months is not None:
        r.within_12_months = months <= 12.0 + 1e-6

    if deltas is None or bl is None or fu is None:
        r.human_readable.append("Unvollständige Messwerte — keine G-BA-Auswertung.")
        return r

    met: list[str] = []

    if deltas.dkmax_d is not None and deltas.dkmax_d >= 1.0:
        met.append("Kmax")
        r.human_readable.append(f"Kmax-Anstieg ≥ 1,0 D (Δ = {deltas.dkmax_d:+.2f} D).")

    if deltas.dasti_dpt is not None and deltas.dasti_dpt >= 1.0:
        met.append("Astigmatismus")
        r.human_readable.append(f"Astigmatismus-Anstieg ≥ 1,0 D (Δ = {deltas.dasti_dpt:+.2f} D).")

    if deltas.dpachy_um is not None:
        thinning_um = -deltas.dpachy_um
        pct_drop = None
        if deltas.dpachy_pct is not None:
            pct_drop = -deltas.dpachy_pct
        if thinning_um >= 10 or (pct_drop is not None and pct_drop >= 2.0):
            met.append("Pachymetrie")
            msg = f"Pachy-Absnahme ≥ 10 µm oder ≥ 2 % (Δ = {deltas.dpachy_um:+.1f} µm"
            if deltas.dpachy_pct is not None:
                msg += f", {deltas.dpachy_pct:+.2f} %"
            msg += ")."
            r.human_readable.append(msg)

    r.criteria_met = met

    if not met:
        r.human_readable.append("Kein G-BA-Progressionskriterium mit den angegebenen Schwellen erreicht.")
        return r

    if r.within_12_months is False:
        r.human_readable.append(
            "Hinweis: Zeitabstand > 12 Monate — G-BA verlangt typischerweise Progression innerhalb von 12 Monaten; bitte klinisch prüfen."
        )
        r.eligible = False
        return r

    # eligible if any criterion met and (no date restriction OR within 12 months)
    r.eligible = r.within_12_months is not False
    if r.within_12_months is None:
        r.eligible = True
        r.human_readable.append(
            "Hinweis: Keine Datumsangabe — Eligible-Flag nur nach Schwellenwerten; 12-Monats-Fenster klinisch verifizieren."
        )

    return r
