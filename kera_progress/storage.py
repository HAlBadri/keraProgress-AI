"""Optional SQLite persistence for confirmed visits."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from kera_progress.models import ConfirmRequest, VisitValues

_SCHEMA = """
CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT,
    eye TEXT NOT NULL,
    visit_type TEXT NOT NULL,
    exam_date_iso TEXT,
    kmax_front_d REAL,
    asti_dpt REAL,
    pachy_um REAL,
    created_at TEXT NOT NULL
);
"""


def init_db(path: Optional[Path] = None) -> Path:
    db_path = path or Path.home() / ".kera_progress" / "visits.sqlite3"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.executescript(_SCHEMA)
    return db_path


def save_confirm_request(req: ConfirmRequest, db_path: Optional[Path] = None) -> list[int]:
    """Insert one row per provided visit; returns new row ids."""
    path = init_db(db_path)
    ids: list[int] = []
    now = datetime.now(timezone.utc).isoformat()
    pid = req.patient_id or ""

    def one(eye: str, visit_type: str, v: VisitValues, exam_iso: Optional[str]) -> None:
        with sqlite3.connect(path) as con:
            cur = con.execute(
                """INSERT INTO visits (patient_id, eye, visit_type, exam_date_iso,
                    kmax_front_d, asti_dpt, pachy_um, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    pid,
                    eye,
                    visit_type,
                    exam_iso,
                    v.kmax_front_d,
                    v.asti_dpt,
                    v.pachy_um,
                    now,
                ),
            )
            ids.append(int(cur.lastrowid))

    for eye in ("od", "os"):
        cp = req.od if eye == "od" else req.os
        if cp is None:
            continue
        if cp.baseline is not None:
            one(eye, "baseline", cp.baseline, req.baseline_date_iso)
        if cp.followup is not None:
            one(eye, "followup", cp.followup, req.followup_date_iso)
    return ids
