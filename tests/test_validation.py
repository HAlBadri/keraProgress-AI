from __future__ import annotations

import unittest
from pathlib import Path

from kera_progress.validation import FourSlotPaths, validate_four_slots


class TestFourSlots(unittest.TestCase):
    def test_both_eyes_ok(self) -> None:
        p = Path(__file__)
        fp = FourSlotPaths(p, p, p, p)
        err, _ = validate_four_slots(fp)
        self.assertEqual(len(err), 0)

    def test_od_incomplete(self) -> None:
        p = Path(__file__)
        fp = FourSlotPaths(p, None, p, p)
        err, _ = validate_four_slots(fp)
        self.assertTrue(any("OD" in e for e in err))

    def test_neither_eye(self) -> None:
        fp = FourSlotPaths(None, None, None, None)
        err, _ = validate_four_slots(fp)
        self.assertTrue(any("Mindestens" in e for e in err))


if __name__ == "__main__":
    unittest.main()
