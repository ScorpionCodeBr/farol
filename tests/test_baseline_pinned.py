"""Pin the published baseline multilateration table to the code.

The 2026-12-18 audit found the baseline table in
docs/SIMULATION_RESULTS.md slightly stale against
``simulate_scenario`` (for example the urban 4G P95 still read
91.94 m after the percentile interpolation fix had moved it to
91.96 m), and nothing failed when code and document drifted apart.
These tests recompute every baseline scenario from the code with its
own defaults, parse the published tables independently, and require
exact agreement -- results, scenario parameters, and the stated
conditions (trials, seed, central cell, no receiver clock bias).
No expected number is copied into this file: changing the code or
the document alone fails the suite.

Scope is deliberately the baseline table only, not the hundreds of
sensitivity sections after it. Recomputing all five scenarios at
their published 2,000 trials takes about a second, so no reduction
of the recomputation was needed.
"""

import inspect
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

from farol_sim import SCENARIOS, simulate_scenario  # noqa: E402

# Scenario code name -> English half of its bilingual row label.
# Labels only; every number comes from the code or the document.
ROW_LABELS = {
    "urban_5g_rtt": "Urban 5G",
    "urban_4g_timing": "Urban 4G",
    "suburban_mixed": "Suburban mixed",
    "rural_sparse": "Sparse rural",
    "eloran_regional": "Regional eLoran",
}


def baseline_section() -> str:
    text = (ROOT / "docs" / "SIMULATION_RESULTS.md").read_text(
        encoding="utf-8")
    start = text.index("## Multilateration / ")
    end = text.index("\n## ", start + 1)
    return text[start:end]


def tables_in(section: str) -> list[list[list[str]]]:
    """Contiguous markdown tables as rows of stripped cells."""
    tables, current = [], []
    for line in section.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                current.append(cells)
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def table_with_header(section: str, needle: str) -> list[list[str]]:
    matches = [t for t in tables_in(section)
                if any(needle in cell for cell in t[0])]
    if len(matches) != 1:
        raise AssertionError(
            f"expected exactly one baseline table with {needle!r} "
            f"in its header, found {len(matches)}")
    return matches[0][1:]  # data rows only


def quantity(cell: str) -> float:
    """'13.28 m' -> 13.28, '2 km' -> 2000.0, '10%' -> 0.10, '6' -> 6.0."""
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(m|km|%)?", cell)
    if not match:
        raise AssertionError(f"unparsable published cell: {cell!r}")
    value, unit = float(match.group(1)), match.group(2)
    if unit == "km":
        return value * 1000.0
    if unit == "%":
        return value / 100.0
    return value


def rows_by_label(rows: list[list[str]]) -> dict[str, list[str]]:
    labels = [row[0].split(" / ")[0] for row in rows]
    if len(labels) != len(set(labels)):
        raise AssertionError(f"duplicate baseline rows: {labels}")
    return dict(zip(labels, rows))


class BaselinePinnedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.section = baseline_section()
        # Code defaults on purpose: the document claims them, so a
        # changed default trial count or seed must show up here.
        cls.computed = {s.name: simulate_scenario(s) for s in SCENARIOS}

    def test_published_results_match_recomputed_baseline(self):
        published = rows_by_label(
            table_with_header(self.section, "Median"))
        self.assertEqual(set(published), set(ROW_LABELS.values()))
        self.assertEqual(set(ROW_LABELS), {s.name for s in SCENARIOS})
        for scenario in SCENARIOS:
            row = published[ROW_LABELS[scenario.name]]
            result = self.computed[scenario.name]
            self.assertEqual(
                [quantity(cell) for cell in row[1:]],
                [result["median_error_m"], result["p80_error_m"],
                 result["p95_error_m"]],
                f"{scenario.name}: published {row[1:]} != code {result}")

    def test_published_parameters_match_scenarios(self):
        published = rows_by_label(
            table_with_header(self.section, "Transmitter spacing"))
        self.assertEqual(set(published), set(ROW_LABELS.values()))
        for scenario in SCENARIOS:
            row = published[ROW_LABELS[scenario.name]]
            self.assertEqual(
                [quantity(cell) for cell in row[1:]],
                [scenario.transmitter_spacing_m,
                 float(scenario.visible_transmitters),
                 scenario.range_noise_sigma_m,
                 scenario.multipath_probability,
                 scenario.multipath_bias_m],
                f"{scenario.name}: published parameters {row[1:]}")

    def test_stated_conditions_match_code_defaults(self):
        defaults = inspect.signature(simulate_scenario).parameters
        trials, seed = defaults["trials"].default, defaults["seed"].default
        self.assertTrue(all(r["trials"] == trials
                            for r in self.computed.values()))
        # Trials in both languages' grouping, and the seed itself.
        self.assertIn(f"{trials:,}", self.section)
        self.assertIn(f"{trials:,}".replace(",", "."), self.section)
        self.assertIn(str(seed), self.section)
        # The two conditions that make the table optimistic must stay
        # stated next to it, in both languages: the user never leaves
        # the central cell, and there is no receiver clock bias.
        for phrase in ("central cell only", "só dentro da célula central",
                       "no receiver clock bias at all",
                       "Não há viés algum de relógio do receptor"):
            self.assertIn(phrase, self.section, phrase)


if __name__ == "__main__":
    unittest.main()
