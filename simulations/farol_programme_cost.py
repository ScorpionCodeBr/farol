"""Whole-programme cost sensitivity for Farol (emulation, not a budget).

The plan's earlier headline priced transmitters only: applying a
published 2020 European unit cost (GBP 4 million capital and
GBP 0.25 million/year per transmitter, plus two control centres;
source in ``docs/SOURCES.md``) to 12/25/44 stations gives
GBP 50/102/178 million. Transmitters are not the programme. This
module prices, as an explicit sensitivity, the items that headline
excluded -- land, towers, power and site security; the national ASF
survey, differential and monitoring stations; national time and
control hardening; mobile-network and offline-map integration with
pilots; a critical-fleet receiver population; contingency; and
twenty years of operation -- and states the result per inhabitant.

Discipline, so nobody mistakes this for a quote:

- The only sourced inputs are the transmitter unit cost above, the
  cross-check that a smaller country's 2025 package put GBP 71
  million into starting eLoran and GBP 68 million into a national
  timing centre inside GBP 155 million total (the non-transmitter
  programme is the same order as the transmitters), and Brazil's
  estimated population of 213,421,037 on 1 July 2025 (national
  statistics institute; link in ``docs/SOURCES.md``).
- Every other range below is a **stated assumption chosen to bracket
  ignorance**, not a Brazilian price. The scope of the foreign unit
  cost is itself uncertain (it may already include part of the
  antenna or site), which is one reason the site-works range is
  wide. A real number needs Brazilian site surveys and procurement.
- Consumer phone integration is **excluded**: subsidizing a receiver
  into every phone would dominate everything here, and its cost
  belongs to device policy, not to this network sensitivity.
- Currencies are not converted. Pounds stay pounds; a Brazilian
  study must price in reais with taxes, logistics and exchange risk.

The honest conclusion the tests pin: under these stated ranges the
whole programme is several times the transmitter headline, the high
case crosses GBP 1 billion over twenty years, and "not a
multi-billion item" is therefore a claim about transmitters only --
never about the programme. Per inhabitant it remains a few pounds
over twenty years, which is the comparison that matters against a
single day of national degradation.
"""

from __future__ import annotations

import json
import sys

POPULATION_2025 = 213_421_037  # 1 July 2025 estimate, docs/SOURCES.md
TRANSMITTER_CAPITAL_GBP_M = 4.0
CONTROL_CENTRES_GBP_M = 2.0
TRANSMITTER_OPS_GBP_M_YEAR = 0.25
CONTROL_OPS_GBP_M_YEAR = 0.2
HORIZON_YEARS = 20

# Assumed ranges (low, high). Fractions are of transmitter capital;
# fixed items are GBP million. See the module docstring: assumptions
# bracketing ignorance, not prices.
ASSUMPTIONS = {
    "site_works_fraction": (0.5, 1.5),       # land, tower, power, security
    "asf_differential_monitoring_fraction": (0.15, 0.5),
    "national_time_and_control_gbp_m": (20.0, 70.0),
    "mobile_offline_integration_and_pilots_gbp_m": (20.0, 100.0),
    "critical_receivers_count": (200_000, 200_000),
    "critical_receiver_unit_gbp": (100.0, 500.0),
    "contingency_fraction": (0.20, 0.40),
    "programme_ops_multiplier": (2.0, 3.0),  # on transmitter-only ops
}


def _case(stations: int, index: int) -> dict:
    def pick(name):
        return ASSUMPTIONS[name][index]

    transmitters = stations * TRANSMITTER_CAPITAL_GBP_M + CONTROL_CENTRES_GBP_M
    items = {
        "transmitters_and_control": transmitters,
        "site_works_land_tower_power_security":
            pick("site_works_fraction") * transmitters,
        "asf_survey_differential_monitoring":
            pick("asf_differential_monitoring_fraction") * transmitters,
        "national_time_and_control_hardening":
            pick("national_time_and_control_gbp_m"),
        "mobile_offline_integration_and_pilots":
            pick("mobile_offline_integration_and_pilots_gbp_m"),
        "critical_fleet_receivers":
            pick("critical_receivers_count")
            * pick("critical_receiver_unit_gbp") / 1e6,
    }
    subtotal = sum(items.values())
    items["contingency"] = pick("contingency_fraction") * subtotal
    capital = subtotal + items["contingency"]
    transmitter_ops = (stations * TRANSMITTER_OPS_GBP_M_YEAR
                       + CONTROL_OPS_GBP_M_YEAR)
    ops_year = pick("programme_ops_multiplier") * transmitter_ops
    total_20y = capital + HORIZON_YEARS * ops_year
    return {
        "items_gbp_m": {k: round(v, 2) for k, v in items.items()},
        "capital_gbp_m": round(capital, 2),
        "operations_gbp_m_per_year": round(ops_year, 2),
        "total_20_years_undiscounted_gbp_m": round(total_20y, 2),
        "capital_per_inhabitant_gbp":
            round(capital * 1e6 / POPULATION_2025, 2),
        "total_20_years_per_inhabitant_gbp":
            round(total_20y * 1e6 / POPULATION_2025, 2),
        "per_inhabitant_per_year_gbp":
            round(total_20y * 1e6 / POPULATION_2025 / HORIZON_YEARS, 3),
        "programme_to_transmitter_capital_ratio":
            round(capital / transmitters, 2),
    }


def programme_cost(stations: int) -> dict:
    if isinstance(stations, bool) or not isinstance(stations, int):
        raise ValueError("stations must be an integer")
    if stations < 1:
        raise ValueError(f"stations must be >= 1, got {stations}")
    return {
        "stations": stations,
        "low_assumptions": _case(stations, 0),
        "high_assumptions": _case(stations, 1),
    }


def table() -> dict:
    return {
        "emulation": ("whole-programme cost sensitivity under stated "
                      "assumptions; not a budget, not a Brazilian quote"),
        "population_2025": POPULATION_2025,
        "excluded": ("consumer phone integration, currency conversion, "
                     "Brazilian taxes and logistics pricing"),
        "assumptions": {k: list(v) for k, v in ASSUMPTIONS.items()},
        "scenarios": [programme_cost(n) for n in (12, 25, 44)],
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    if args:
        print(f"unknown arguments: {' '.join(args)}", file=sys.stderr)
        return 2
    print(json.dumps(table(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
