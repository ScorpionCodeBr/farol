"""Input bounds for the eLoran + time + integration/pilot cost module.

Measured 2026-12-18: the arithmetic is closed form, with no loop per
station or per year, so it was fast at every magnitude -- and
unbounded. A station count around 10**301 returned a cost table
containing silent infinities, a little higher a NaN ratio and JSON no
strict parser accepts, and a still larger count raised a bare
float-conversion OverflowError; a huge negative count made even the
error message raise, because formatting an integer with more than
4,300 digits is itself refused. Response speed is quality, but a
silent Infinity in a cost table is a correctness defect first: a
count that cannot be priced must say so. These tests pin the assumed
bound, the loud non-finite failure behind it, and that legitimate
scenarios are untouched.
"""

import contextlib
import io
import json
import math
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

import farol_programme_cost as cost  # noqa: E402
from farol_programme_cost import (  # noqa: E402
    MAX_STATIONS,
    PRICED_SCENARIOS,
    main,
    programme_cost,
    table,
)


class StationBoundTests(unittest.TestCase):
    def test_absurd_counts_are_refused_not_priced_as_infinity(self):
        # Every magnitude that used to return Infinity/NaN cells or a
        # bare OverflowError, plus the first count past the bound.
        for bad in (MAX_STATIONS + 1, 10 ** 18, 10 ** 301, 10 ** 308,
                    10 ** 400, 2 ** 100_000):
            with self.assertRaisesRegex(ValueError, "stations must be"):
                programme_cost(bad)

    def test_huge_negative_count_gets_the_real_error_message(self):
        # Formatting the rejected integer used to raise an unrelated
        # ValueError about the 4,300-digit string-conversion limit.
        with self.assertRaisesRegex(ValueError, "stations must be"):
            programme_cost(-(2 ** 100_000))
        with self.assertRaisesRegex(ValueError, "got 0"):
            programme_cost(0)

    def test_bound_is_generous_and_its_edge_still_prices_finitely(self):
        # Assumed bound, not a physical claim: more than 1,800 times
        # the largest priced scenario, and the edge itself is finite,
        # strict-JSON serialisable and ordered low below high.
        self.assertGreater(MAX_STATIONS, 1800 * max(PRICED_SCENARIOS))
        edge = programme_cost(MAX_STATIONS)
        json.dumps(edge, allow_nan=False)
        for case in ("low_assumptions", "high_assumptions"):
            cells = {**edge[case]["items_gbp_m"],
                     **{k: v for k, v in edge[case].items()
                        if k != "items_gbp_m"}}
            self.assertTrue(all(math.isfinite(v) for v in cells.values()),
                            case)
        self.assertLess(edge["low_assumptions"]["capital_gbp_m"],
                        edge["high_assumptions"]["capital_gbp_m"])

    def test_non_finite_edited_assumption_fails_loudly(self):
        # The ranges and the discount rate are editable module
        # constants, not caller input; the finished-cell check is what
        # stops an edited one reaching a reader as Infinity or NaN,
        # including through a derived cell.
        with mock.patch.dict(cost.ASSUMPTIONS,
                             {"site_works_fraction": (math.inf, 1.5)}):
            with self.assertRaisesRegex(ValueError, "non-finite"):
                programme_cost(31)
        with mock.patch.object(cost, "DISCOUNT_RATE", math.nan):
            with self.assertRaisesRegex(ValueError, "non-finite"):
                programme_cost(31)

    def test_legitimate_table_is_unchanged_and_strict_json(self):
        # The bound must not move any published number: the priced
        # scenarios and the middle scenario's comparable figure stay
        # exactly where the plan tables them.
        result = table()
        self.assertEqual([s["stations"] for s in result["scenarios"]],
                         [20, 31, 54])
        middle = result["scenarios"][1]
        self.assertEqual(middle["low_assumptions"]["npv_gbp_m_at_6_percent"],
                         503.85)
        self.assertEqual(
            middle["high_assumptions"]
            ["equivalent_annual_cost_gbp_m_per_year_at_6_percent"], 102.94)
        json.dumps(result, allow_nan=False)

    def test_unknown_arguments_are_not_echoed_without_bound(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(main(["x" * 1_000_000]), 2)
        self.assertLess(len(err.getvalue()), 300)
        self.assertIn("truncated", err.getvalue())
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(main(["--stations", "5"]), 2)
        self.assertEqual(err.getvalue(),
                         "unknown arguments: --stations 5\n")


if __name__ == "__main__":
    unittest.main()
