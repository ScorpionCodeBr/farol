"""eLoran + time + integration/pilot cost sensitivity for Farol.

This is an emulation, not a budget -- and, corrected 2026-12-18, it
is NOT the whole Farol programme, despite the historical filename.
The plan's earlier headline priced transmitters only: applying a
published 2020 European unit cost (GBP 4 million capital and
GBP 0.25 million/year per transmitter, plus two control centres;
source in ``docs/SOURCES.md``) to the priced scenarios below gives
GBP 82/126/218 million. Transmitters are not even this narrower
scope. This module adds, as an explicit sensitivity, land, towers,
power and site security; the national ASF survey, differential and
monitoring stations; national time and control hardening;
mobile-network and offline-map integration with pilots; a
critical-fleet receiver population; contingency; and twenty years
of operation -- and states the result per inhabitant, with NPV and
equivalent annual cost at an assumed 6% discount rate.

Scenarios are service geometry, not bare geometry. A time-difference
(TDOA) triad -- three transmitters, two differences -- can give a
bare two-dimensional fix with no redundancy or integrity; one-way
pseudorange with an unknown receiver clock needs four. Availability
arithmetic in the plan (each transmitter assumed 99% available, fix
needs four usable) gives 96.06% with four receivable and 99.90%
with five, so a service prices five-fold receivable coverage:
ceilings at an assumed 70% packing efficiency of 20 stations at
1,000 km effective radius, 31 at 800 km and 54 at 600 km (never
rounded down; see ``eloran_station_sensitivity``). The old
12-station figure (1,000 km, triple) is non-service geometry and is
no longer a priced scenario. A smaller night radius raises the
count (646 km five-fold ceilings at 47; 600 km is the 54 row), and
coastline, borders and maintenance raise a real design further.
The 70%-packing figure is an estimate, not an area lower bound: the
true area bound without packing loss is lower.

Discipline, so nobody mistakes this for a quote:

- The only sourced inputs are the transmitter unit cost above, the
  cross-check that a smaller country's 2025 package put GBP 71
  million into starting eLoran and GBP 68 million into a national
  timing centre inside GBP 155 million total (the non-transmitter
  items are the same order as the transmitters), and Brazil's
  estimated population of 213,421,037 on 1 July 2025 (national
  statistics institute; link in ``docs/SOURCES.md``).
- Every other range below is a **stated assumption chosen to bracket
  ignorance**, not a Brazilian price. Fractions are of transmitter
  plus control-centre capital. The scope of the foreign unit cost
  is itself uncertain (it may already include part of the antenna
  or site), which is one reason the site-works range is wide.
- The mobile line (GBP 20-100 million) is integration and pilots
  only, NOT a national per-site rollout across the more than one
  hundred thousand radio base stations the plan cites: the national
  mobile layer is unpriced here.
- Excluded, by declaration (see ``EXCLUDED``): aviation Layer 3
  completion; port/corridor and interference monitoring beyond the
  differential stations; civil-radio, mesh and indoor anchors;
  certification, training, exercises and transition; spares and
  equipment refresh over twenty years; decommissioning; financing
  and any PPP return; consumer phones; currency conversion;
  Brazilian taxes and logistics pricing.
- Price year: 2020 pounds, with no inflation adjustment. Currencies
  are not converted; a Brazilian study must price in reais with
  taxes, logistics and exchange risk.

The honest conclusion the tests pin: under these stated ranges even
this narrower priced scope is several times the transmitter
headline, its high case crosses GBP 1 billion over twenty years in
every priced scenario (the 54-station low case crosses too), and
"not a multi-billion item" is therefore a claim about transmitters
only. The equivalent annual cost of this priced scope -- never the
transmitter-only figure, and still a floor given the exclusions --
is the number to set against national degradation.
"""

from __future__ import annotations

import json
import math
import sys

POPULATION_2025 = 213_421_037  # 1 July 2025 estimate, docs/SOURCES.md
TRANSMITTER_CAPITAL_GBP_M = 4.0
CONTROL_CENTRES_GBP_M = 2.0
TRANSMITTER_OPS_GBP_M_YEAR = 0.25
CONTROL_OPS_GBP_M_YEAR = 0.2
HORIZON_YEARS = 20
DISCOUNT_RATE = 0.06  # assumed, for NPV / equivalent annual cost
PRICED_SCENARIOS = (20, 31, 54)  # five-fold receivable, 1000/800/600 km
# Assumed input bound, not a physical or economic claim. The largest
# priced scenario is 54 transmitters; this ceiling is more than 1,800
# times that and of the same order as the more than one hundred
# thousand mobile radio base stations the plan cites, so no eLoran
# geometry or sensitivity worth pricing comes near it. It exists
# because the arithmetic is closed form and therefore fast at any
# magnitude, but unbounded: before it, a count around 10**301
# returned a cost table containing silent infinities (and, a little
# higher, a NaN ratio and JSON no strict parser accepts), and a still
# larger count raised a bare float-conversion OverflowError. A cost
# table that cannot be priced must say so, not print Infinity.
MAX_STATIONS = 100_000
EXCLUDED = (
    "aviation Layer 3 completion",
    "port/corridor and interference monitoring beyond differential stations",
    "civil-radio, mesh and indoor anchors",
    "certification, training, exercises and transition",
    "spares and equipment refresh over 20 years",
    "decommissioning",
    "financing and PPP return",
    "national per-site mobile rollout (mobile line is integration+pilots)",
    "consumer phone integration",
    "currency conversion, Brazilian taxes and logistics pricing",
    "inflation since the 2020 price year",
)

# Assumed ranges (low, high). Fractions are of transmitter plus
# control-centre capital;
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
    annuity = (1.0 - (1.0 + DISCOUNT_RATE) ** -HORIZON_YEARS) / DISCOUNT_RATE
    npv = capital + ops_year * annuity
    result = {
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
        "npv_gbp_m_at_6_percent": round(npv, 2),
        "equivalent_annual_cost_gbp_m_per_year_at_6_percent":
            round(npv / annuity, 2),
    }
    # Defence in depth behind MAX_STATIONS, checked on the finished
    # cells so the derived ones (per inhabitant, equivalent annual
    # cost) are covered too: the assumption ranges and the discount
    # rate are editable module constants, and an edited non-finite or
    # overflowing one must fail loudly here rather than reach a reader
    # as an Infinity or NaN cell. Negative edited assumptions are not
    # policed; they are source constants the tests pin, not caller
    # input.
    cells = {**result["items_gbp_m"],
             **{k: v for k, v in result.items() if k != "items_gbp_m"}}
    for name, value in cells.items():
        if not math.isfinite(value):
            raise ValueError(
                f"cost arithmetic produced a non-finite {name}; "
                "check the stated assumptions and discount rate")
    return result


def programme_cost(stations: int) -> dict:
    if isinstance(stations, bool) or not isinstance(stations, int):
        raise ValueError("stations must be an integer")
    if not 1 <= stations <= MAX_STATIONS:
        # Never format the rejected count itself: an integer with more
        # than 4,300 digits would make the error message raise its own
        # unrelated ValueError about string conversion.
        raise ValueError(
            f"stations must be between 1 and {MAX_STATIONS} "
            "(assumed input bound, see MAX_STATIONS); "
            f"got a {stations.bit_length()}-bit integer"
            if abs(stations) > MAX_STATIONS else
            f"stations must be between 1 and {MAX_STATIONS}, "
            f"got {stations}")
    return {
        "stations": stations,
        "low_assumptions": _case(stations, 0),
        "high_assumptions": _case(stations, 1),
    }


def table() -> dict:
    return {
        "emulation": ("eLoran + national time + integration/pilot cost "
                      "sensitivity under stated assumptions; not the "
                      "whole programme, not a budget, not a Brazilian "
                      "quote"),
        "price_year": "2020 pounds, no inflation adjustment",
        "scenario_basis": ("five-fold receivable coverage ceilings at "
                           "70% packing: 20 at 1000 km, 31 at 800 km, "
                           "54 at 600 km effective radius"),
        "population_2025": POPULATION_2025,
        "excluded": list(EXCLUDED),
        "assumptions": {k: list(v) for k, v in ASSUMPTIONS.items()},
        "scenarios": [programme_cost(n) for n in PRICED_SCENARIOS],
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    if args:
        # Truncated: echoing an unbounded argument back would let one
        # megabyte of argv become one megabyte of log.
        shown = " ".join(args)
        if len(shown) > 200:
            shown = shown[:200] + "... (truncated)"
        print(f"unknown arguments: {shown}", file=sys.stderr)
        return 2
    print(json.dumps(table(), indent=2, ensure_ascii=False,
                     allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
