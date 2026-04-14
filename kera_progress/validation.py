"""Validation rules for four-slot OD/OS baseline/follow-up uploads."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

SlotKey = Literal["od_baseline", "od_followup", "os_baseline", "os_followup"]


@dataclass
class FourSlotPaths:
    od_baseline: Path | None
    od_followup: Path | None
    os_baseline: Path | None
    os_followup: Path | None


def _present(path: Path | None) -> bool:
    return path is not None and path.is_file()


def validate_four_slots(paths: FourSlotPaths) -> tuple[list[str], list[str]]:
    """
    Returns (errors, warnings).

    Per eye: both baseline and follow-up, or neither.
    At least one eye must be complete.
    """
    errors: list[str] = []
    warnings: list[str] = []

    od_b = _present(paths.od_baseline)
    od_f = _present(paths.od_followup)
    os_b = _present(paths.os_baseline)
    os_f = _present(paths.os_followup)

    if od_b != od_f:
        errors.append(
            "OD: Bitte sowohl Baseline- als auch Follow-up-PDF angeben — oder beide weglassen."
        )
    if os_b != os_f:
        errors.append(
            "OS: Bitte sowohl Baseline- als auch Follow-up-PDF angeben — oder beide weglassen."
        )

    od_ok = od_b and od_f
    os_ok = os_b and os_f
    if not od_ok and not os_ok:
        errors.append("Mindestens ein Auge (OD oder OS) mit Baseline und Follow-up ist erforderlich.")

    if od_ok and not os_ok:
        warnings.append("Nur OD vollständig — OS ohne Paar.")
    if os_ok and not od_ok:
        warnings.append("Nur OS vollständig — OD ohne Paar.")

    return errors, warnings
