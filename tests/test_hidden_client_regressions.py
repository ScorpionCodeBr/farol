"""Regression tests for the hidden-client inspection findings.

Each test pins a defect a strict first-time user found: ``--help``
running the full simulation, solvers returning silent NaN or
accepting negative ranges, scenarios accepting a negative sigma or
a probability of 5.0, and percentiles that were wrong for small
trial counts (p80 below the median with two trials).
"""

import contextlib
import io
import math
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

from farol_sim import (  # noqa: E402
    SCENARIOS,
    Scenario,
    main,
    percentile,
    simulate_nlos_sensitivity,
    simulate_scenario,
    solve_multilateration,
    solve_multilateration_robust,
    solve_pseudoranges_with_clock_bias,
)

TRANSMITTERS = [(0.0, 0.0), (1_000.0, 0.0), (0.0, 1_000.0), (1_000.0, 1_000.0)]
RANGES = [500.0, 500.0, 500.0, 500.0]


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "simulations" / "farol_sim.py"), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_help_shows_usage_and_exits_zero_without_simulating(self):
        for flag in ("--help", "-h"):
            with self.subTest(flag=flag):
                result = self.run_cli(flag)
                self.assertEqual(result.returncode, 0)
                self.assertIn("usage:", result.stdout)
                # The full simulation prints a large JSON document;
                # help must not contain it.
                self.assertNotIn('"multilateration"', result.stdout)
                self.assertLess(len(result.stdout), 2_000)

    def test_unknown_argument_is_a_clean_error_exit_2(self):
        result = self.run_cli("--bogus")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertNotIn('"multilateration"', result.stdout)

    def test_main_help_and_unknown_argument_raise_system_exit(self):
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as help_exit:
                main(["--help"])
        self.assertEqual(help_exit.exception.code, 0)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error_exit:
                main(["--bogus"])
        self.assertEqual(error_exit.exception.code, 2)


class SolverValidationTests(unittest.TestCase):
    def test_negative_range_rejected_by_all_solvers(self):
        bad = [-1.0, 500.0, 500.0, 500.0]
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            solve_multilateration(TRANSMITTERS, bad)
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            solve_multilateration_robust(TRANSMITTERS, bad)
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            solve_pseudoranges_with_clock_bias(TRANSMITTERS, bad)

    def test_nan_and_infinite_ranges_rejected_not_returned_as_nan(self):
        for bad_value in (math.nan, math.inf, -math.inf):
            bad = [bad_value, 500.0, 500.0, 500.0]
            with self.subTest(bad_value=bad_value):
                with self.assertRaisesRegex(ValueError, "must be finite"):
                    solve_multilateration(TRANSMITTERS, bad)
                with self.assertRaisesRegex(ValueError, "must be finite"):
                    solve_multilateration_robust(TRANSMITTERS, bad)
                with self.assertRaisesRegex(ValueError, "must be finite"):
                    solve_pseudoranges_with_clock_bias(TRANSMITTERS, bad)

    def test_non_finite_coordinates_and_initial_guess_rejected(self):
        bad_tx = [(math.inf, 0.0)] + TRANSMITTERS[1:]
        with self.assertRaisesRegex(ValueError, "must be finite"):
            solve_multilateration(bad_tx, RANGES)
        with self.assertRaisesRegex(ValueError, "must be finite"):
            solve_pseudoranges_with_clock_bias(bad_tx, RANGES)
        with self.assertRaisesRegex(ValueError, "must be finite"):
            solve_multilateration(
                TRANSMITTERS, RANGES, initial_guess=(math.nan, 0.0)
            )

    def test_robust_threshold_must_be_finite_and_positive(self):
        for threshold in (math.nan, math.inf, 0.0, -30.0):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    solve_multilateration_robust(
                        TRANSMITTERS, RANGES, threshold_m=threshold
                    )

    def test_valid_inputs_still_solve_to_finite_position(self):
        true_position = (320.0, 410.0)
        ranges = [
            math.hypot(true_position[0] - x, true_position[1] - y)
            for x, y in TRANSMITTERS
        ]
        for solver in (solve_multilateration, solve_multilateration_robust):
            estimated = solver(TRANSMITTERS, ranges)
            self.assertTrue(all(math.isfinite(value) for value in estimated))
            self.assertAlmostEqual(estimated[0], true_position[0], places=4)
            self.assertAlmostEqual(estimated[1], true_position[1], places=4)


class ScenarioValidationTests(unittest.TestCase):
    def test_negative_sigma_rejected(self):
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            Scenario("bad", 500.0, 6, -15.0, 0.10, 40.0)

    def test_probability_outside_unit_interval_rejected(self):
        for probability in (5.0, -0.1, math.nan, math.inf):
            with self.subTest(probability=probability):
                with self.assertRaises(ValueError):
                    Scenario("bad", 500.0, 6, 15.0, probability, 40.0)

    def test_simulate_scenario_revalidates_mutated_scenario(self):
        scenario = SCENARIOS[0]
        object.__setattr__(scenario, "range_noise_sigma_m", -15.0)
        try:
            with self.assertRaisesRegex(ValueError, "must not be negative"):
                simulate_scenario(scenario, trials=5)
        finally:
            object.__setattr__(scenario, "range_noise_sigma_m", 15.0)

    def test_nlos_probability_outside_unit_interval_rejected(self):
        for probability in (5.0, -0.5, math.nan):
            with self.subTest(probability=probability):
                with self.assertRaisesRegex(
                    ValueError, r"\[0, 1\]|must be finite"
                ):
                    simulate_nlos_sensitivity(
                        probabilities=(probability,), trials=2
                    )

    def test_zero_sigma_and_boundary_probabilities_are_valid(self):
        scenario = Scenario("exact", 500.0, 6, 0.0, 0.0, 0.0)
        result = simulate_scenario(scenario, trials=5)
        self.assertEqual(result["median_error_m"], 0.0)
        rows = simulate_nlos_sensitivity(probabilities=(0.0, 1.0), trials=2)
        self.assertEqual(len(rows), 4)


class PercentileTests(unittest.TestCase):
    def test_single_value_is_its_own_percentile(self):
        for quantile in (0.0, 0.5, 0.8, 0.95, 1.0):
            self.assertEqual(percentile([42.0], quantile), 42.0)

    def test_linear_interpolation_small_samples(self):
        # rank = q * (n - 1); the old int(q * n) - 1 index returned
        # the smaller of two values as both p80 and p95.
        self.assertAlmostEqual(percentile([0.0, 10.0], 0.8), 8.0)
        self.assertAlmostEqual(percentile([0.0, 10.0], 0.95), 9.5)
        self.assertAlmostEqual(percentile([0.0, 10.0, 20.0, 30.0], 0.8), 24.0)
        self.assertAlmostEqual(
            percentile([0.0, 10.0, 20.0, 30.0, 40.0], 0.95), 38.0
        )
        self.assertEqual(percentile([1.0, 2.0, 3.0], 0.0), 1.0)
        self.assertEqual(percentile([1.0, 2.0, 3.0], 1.0), 3.0)
        self.assertEqual(percentile([1.0, 2.0, 3.0], 0.5), 2.0)

    def test_percentile_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            percentile([], 0.8)
        with self.assertRaises(ValueError):
            percentile([1.0, 2.0], 1.5)
        with self.assertRaises(ValueError):
            percentile([1.0, math.nan], 0.8)

    def test_small_trial_scenario_percentiles_are_ordered(self):
        for trials in (1, 2, 3, 5):
            with self.subTest(trials=trials):
                result = simulate_scenario(SCENARIOS[0], trials=trials)
                self.assertLessEqual(
                    result["median_error_m"], result["p80_error_m"]
                )
                self.assertLessEqual(
                    result["p80_error_m"], result["p95_error_m"]
                )


if __name__ == "__main__":
    unittest.main()
