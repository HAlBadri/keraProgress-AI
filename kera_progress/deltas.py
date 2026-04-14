"""Delta calculations between baseline and follow-up visits."""

from __future__ import annotations

from typing import Optional

from kera_progress.models import DeltaBlock, VisitValues


def compute_deltas(bl: Optional[VisitValues], fu: Optional[VisitValues]) -> Optional[DeltaBlock]:
    if bl is None or fu is None:
        return None
    out = DeltaBlock()
    if bl.kmax_front_d is not None and fu.kmax_front_d is not None:
        out.dkmax_d = round(fu.kmax_front_d - bl.kmax_front_d, 3)
    if bl.asti_dpt is not None and fu.asti_dpt is not None:
        out.dasti_dpt = round(fu.asti_dpt - bl.asti_dpt, 3)
    if bl.pachy_um is not None and fu.pachy_um is not None:
        out.dpachy_um = round(fu.pachy_um - bl.pachy_um, 3)
        if bl.pachy_um != 0:
            out.dpachy_pct = round(100.0 * (fu.pachy_um - bl.pachy_um) / bl.pachy_um, 3)
    return out
