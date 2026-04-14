"""Unit tests: deltas and G-BA logic."""

from __future__ import annotations

import unittest

from kera_progress.deltas import compute_deltas
from kera_progress.g_ba import evaluate_progression
from kera_progress.models import VisitValues


class TestDeltas(unittest.TestCase):
    def test_basic(self) -> None:
        bl = VisitValues(kmax_front_d=45.0, asti_dpt=2.0, pachy_um=500.0)
        fu = VisitValues(kmax_front_d=46.2, asti_dpt=3.1, pachy_um=488.0)
        d = compute_deltas(bl, fu)
        assert d is not None
        self.assertAlmostEqual(d.dkmax_d or 0, 1.2)
        self.assertAlmostEqual(d.dasti_dpt or 0, 1.1)
        self.assertAlmostEqual(d.dpachy_um or 0, -12.0)
        self.assertIsNotNone(d.dpachy_pct)


class TestGBA(unittest.TestCase):
    def test_kmax_progression(self) -> None:
        bl = VisitValues(kmax_front_d=45.0, asti_dpt=1.0, pachy_um=500.0)
        fu = VisitValues(kmax_front_d=46.1, asti_dpt=1.0, pachy_um=500.0)
        d = compute_deltas(bl, fu)
        g = evaluate_progression(bl, fu, d, baseline_date_iso="2024-01-01", followup_date_iso="2024-06-01")
        self.assertIn("Kmax", g.criteria_met)
        self.assertTrue(g.eligible)

    def test_outside_12_months(self) -> None:
        bl = VisitValues(kmax_front_d=45.0, asti_dpt=1.0, pachy_um=500.0)
        fu = VisitValues(kmax_front_d=46.1, asti_dpt=1.0, pachy_um=500.0)
        d = compute_deltas(bl, fu)
        g = evaluate_progression(bl, fu, d, baseline_date_iso="2020-01-01", followup_date_iso="2024-06-01")
        self.assertFalse(g.eligible)

    def test_pachy_10um(self) -> None:
        bl = VisitValues(kmax_front_d=45.0, asti_dpt=1.0, pachy_um=500.0)
        fu = VisitValues(kmax_front_d=45.0, asti_dpt=1.0, pachy_um=489.0)
        d = compute_deltas(bl, fu)
        g = evaluate_progression(bl, fu, d, baseline_date_iso="2024-01-01", followup_date_iso="2024-02-01")
        self.assertIn("Pachymetrie", g.criteria_met)


if __name__ == "__main__":
    unittest.main()
