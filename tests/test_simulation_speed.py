"""Response-speed regressions for the simulation module.

Speed here is proved by showing the work does not happen, not by
asserting wall-clock times (which would be fragile on a loaded or
modest machine): listing sections and running one cheap section must
never execute an expensive one, absurd work requests must be refused
up front with a clear error instead of running for hours, and the
optimised solvers must return exactly what the public solvers return.
"""

import contextlib
import io
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

import farol_sim  # noqa: E402
from farol_sim import (  # noqa: E402
    MAX_ITERATIONS,
    MAX_TRIALS,
    SCENARIOS,
    eloran_asf_grid_sensitivity,
    eloran_asf_sensitivity,
    holdover_table,
    integrity_detection_sensitivity,
    main,
    run_all,
    run_section,
    section_names,
    simulate_nlos_sensitivity,
    simulate_receiver_clock_bias,
    simulate_scenario,
    solve_multilateration,
    solve_multilateration_robust,
    solve_pseudoranges_with_clock_bias,
    transmitter_coordinate_sensitivity,
)

TRANSMITTERS = [(0.0, 0.0), (1_000.0, 0.0), (0.0, 1_000.0), (1_000.0, 1_000.0)]


def _must_not_run():
    raise AssertionError("an unrequested section was executed")


def _run_main(argv):
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class SelectiveExecutionTests(unittest.TestCase):
    def test_list_names_every_section_and_runs_none(self):
        names = section_names()
        self.assertGreater(len(names), 300)
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual(names[0], "multilateration")
        with mock.patch.dict(
            farol_sim._SECTIONS, {name: _must_not_run for name in names}
        ):
            code, stdout, _ = _run_main(["--list"])
        self.assertEqual(code, 0)
        self.assertEqual(stdout.splitlines(), list(names))

    def test_only_runs_exactly_the_requested_section(self):
        # Every other section is booby-trapped, including the Monte
        # Carlo tables that dominate a full run.
        trapped = {
            name: _must_not_run
            for name in section_names()
            if name != "holdover_hours"
        }
        with mock.patch.dict(farol_sim._SECTIONS, trapped):
            code, stdout, _ = _run_main(["--only", "holdover_hours"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout), {"holdover_hours": holdover_table()})

    def test_only_section_is_exactly_the_run_all_section(self):
        # Replace every section with a sentinel except one cheap real
        # section, so run_all() itself is cheap: the selective path
        # and the full report must agree on that section, in order.
        sentinels = {
            name: (lambda name=name: {"sentinel": name})
            for name in section_names()
            if name != "timing_range_equivalents_m"
        }
        with mock.patch.dict(farol_sim._SECTIONS, sentinels):
            full = run_all()
            code, stdout, _ = _run_main(
                ["--only", "timing_range_equivalents_m"]
            )
        self.assertEqual(code, 0)
        self.assertEqual(list(full), list(section_names()))
        self.assertEqual(
            json.loads(stdout),
            {"timing_range_equivalents_m": full["timing_range_equivalents_m"]},
        )

    def test_only_is_repeatable_and_keeps_request_order(self):
        code, stdout, _ = _run_main(
            ["--only", "clock_drift_24h", "--only", "timing_range_equivalents_m"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            list(json.loads(stdout)),
            ["clock_drift_24h", "timing_range_equivalents_m"],
        )

    def test_unknown_section_is_a_clean_error_and_runs_nothing(self):
        with mock.patch.dict(
            farol_sim._SECTIONS,
            {name: _must_not_run for name in section_names()},
        ):
            with self.assertRaises(SystemExit) as exit_:
                _run_main(["--only", "holdover_hour"])
            with self.assertRaisesRegex(ValueError, "did you mean holdover_hours"):
                run_section("holdover_hour")
        self.assertEqual(exit_.exception.code, 2)

    def test_typo_in_last_name_wastes_no_earlier_section(self):
        with mock.patch.dict(
            farol_sim._SECTIONS, {"holdover_hours": _must_not_run}
        ):
            with self.assertRaises(SystemExit) as exit_:
                _run_main(["--only", "holdover_hours", "--only", "nope"])
        self.assertEqual(exit_.exception.code, 2)

    def test_list_and_only_cannot_be_combined(self):
        with self.assertRaises(SystemExit) as exit_:
            _run_main(["--list", "--only", "holdover_hours"])
        self.assertEqual(exit_.exception.code, 2)

    def test_cli_subprocess_only_prints_one_section(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "simulations" / "farol_sim.py"),
                "--only",
                "timing_range_equivalents_m",
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(json.loads(result.stdout)),
                         ["timing_range_equivalents_m"])


class DeclaredCapTests(unittest.TestCase):
    def test_absurd_trials_refused_up_front_by_every_monte_carlo(self):
        calls = [
            lambda: simulate_scenario(SCENARIOS[0], trials=10**9),
            lambda: simulate_receiver_clock_bias(trials=10**9),
            lambda: simulate_nlos_sensitivity(trials=10**9),
            lambda: integrity_detection_sensitivity(trials=10**9),
            lambda: transmitter_coordinate_sensitivity(trials=10**9),
            lambda: eloran_asf_sensitivity(trials=10**9),
        ]
        for call in calls:
            with self.assertRaisesRegex(ValueError, "declared cap"):
                call()

    def test_caps_stay_far_above_defaults_and_valid_work_still_runs(self):
        self.assertGreaterEqual(MAX_TRIALS, 50 * 4_000)
        self.assertGreaterEqual(MAX_ITERATIONS, 100 * 30)
        self.assertEqual(simulate_scenario(SCENARIOS[0], trials=2)["trials"], 2)
        self.assertEqual(
            integrity_detection_sensitivity(
                transmitter_counts=(4,), biases_m=(0.0,), trials=2
            )[0]["trials"],
            2,
        )

    def test_integrity_trials_are_validated_at_all(self):
        # This used to be a ZeroDivisionError for 0 and an unbounded
        # loop for a huge value; the other Monte Carlo tables already
        # validated trials.
        for trials in (0, -1, 2.5, True):
            with self.subTest(trials=trials):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    integrity_detection_sensitivity(trials=trials)

    def test_absurd_iterations_refused_by_every_solver(self):
        ranges = [500.0] * 4
        for solver in (
            solve_multilateration,
            solve_multilateration_robust,
            solve_pseudoranges_with_clock_bias,
        ):
            with self.assertRaisesRegex(ValueError, "declared cap"):
                solver(TRANSMITTERS, ranges, iterations=10**9)

    def test_asf_budget_above_asymptote_is_a_clear_error(self):
        # The interpolation error never reaches sigma*sqrt(5/4), so a
        # budget above it has no finite maximum spacing. This used to
        # double the spacing until OverflowError.
        with self.assertRaisesRegex(ValueError, "no finite maximum spacing"):
            eloran_asf_grid_sensitivity(budgets_ns=(300.0,))
        # A budget just below the asymptote still has an answer.
        result = eloran_asf_grid_sensitivity(
            correlation_lengths_km=(50.0,), budgets_ns=(220.0,)
        )
        self.assertGreater(
            result["max_spacing"][0]["max_spacing_km_gaussian"], 0.0
        )


class OptimisationEquivalenceTests(unittest.TestCase):
    def test_robust_refine_reuse_matches_public_solver_exactly(self):
        true = (320.0, 410.0)
        ranges = [
            math.hypot(true[0] - x, true[1] - y) for x, y in TRANSMITTERS
        ]
        ranges[0] += 180.0  # one long, NLOS-like range
        start = solve_multilateration(TRANSMITTERS, ranges)
        self.assertEqual(
            farol_sim._robust_refine(
                TRANSMITTERS, ranges, start[0], start[1], 30.0, 30
            ),
            solve_multilateration_robust(TRANSMITTERS, ranges),
        )

    def test_pseudorange_solver_recovers_position_and_bias(self):
        true, bias = (320.0, 410.0), 137.0
        pseudoranges = [
            math.hypot(true[0] - x, true[1] - y) + bias
            for x, y in TRANSMITTERS
        ]
        x, y, recovered = solve_pseudoranges_with_clock_bias(
            TRANSMITTERS, pseudoranges
        )
        self.assertAlmostEqual(x, true[0], places=6)
        self.assertAlmostEqual(y, true[1], places=6)
        self.assertAlmostEqual(recovered, bias, places=6)


if __name__ == "__main__":
    unittest.main()
