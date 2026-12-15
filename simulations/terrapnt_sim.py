"""Reproducible feasibility simulations for the TerraPNT Brazil proposal.

These are deliberately transparent order-of-magnitude models, not field
measurements. They test three claims used in the plan:

1. Range-based multilateration from terrestrial transmitters can produce
   useful urban positions when several transmitters are visible, and it
   degrades when geometry is sparse.
2. Timing errors translate directly into range errors at the speed of
   light, so independent synchronization is a core requirement.
3. A low-frequency terrestrial layer needs tens of stations for Brazil,
   not thousands, under explicit coverage assumptions.
4. One-way pseudoranges carry an unknown receiver clock bias: it must be
   estimated (or cancelled by differencing / round-trip methods), which
   raises the minimum transmitter count from three to four.
5. Non-line-of-sight (NLOS) measurements are biased long, never short:
   a robust estimator that downweights only implausibly long ranges
   helps while a minority of measurements is contaminated, and fails
   when half are -- so redundancy and honest degradation are required,
   not just a better solver.
6. International unit costs, applied to the station-count bounds above,
   put an eLoran layer in the tens-to-hundreds of millions, not the
   billions -- but they are foreign, dated, differently-scoped figures,
   so they bound the conversation; they are not a Brazilian budget.
7. Transmitter count is not coverage: when receivable transmitters
   occupy a narrow angular sector (a street canyon, a highway
   corridor, a coastline), an unknown receiver clock bias is almost
   indistinguishable from moving along the sector, so one-way
   pseudoranges degrade far faster than round-trip true ranges.
   Angular spread, not just count, must be a coverage metric.
8. Coverage at exactly the minimum transmitter count is fragile:
   with four receivable transmitters each available 99% of the time,
   a fix needing all four exists only about 96% of the time. One or
   two spare transmitters in range fix that arithmetic, but a
   common-cause outage (shared power, backhaul or a regional event)
   caps availability no matter how many transmitters are counted,
   so diversity matters as much as redundancy.
9. Residual monitoring alone cannot be trusted to catch a single
   biased or spoofed measurement: at a 0.1% false-alarm rate, a
   60 m bias (four times the urban noise sigma) is detected only
   about 10-20% of the time however many transmitters are in
   range, while still pulling the median position by tens of
   metres at the minimum count. Integrity needs authentication
   and cross-layer checks, plus enough redundancy to exclude a
   suspect measurement and retest -- not just an alarm threshold.
10. Between fixes, dead reckoning drifts in proportion to distance
    travelled: a constant heading error and a speed/step scale
    error grow the position error by a fixed share of every metre
    travelled, so the 30 m urban budget is consumed after a
    bounded distance (and, at highway speed, in well under a
    minute). Sensor continuity therefore needs a specified
    correction interval and an uncertainty that grows with the
    age and distance since the last fix, not a frozen point.
11. The transmitter coordinates in the assistance data are part of
    the measurement: independent per-transmitter coordinate errors
    behave like extra range noise and redundancy dilutes them, but
    a common shift of every coordinate (a datum/frame mismatch, a
    stale database after antennas moved) shifts the computed
    position by the same amount, leaves residuals unchanged, and
    no transmitter count dilutes it. Geodetic audit, an explicit
    reference frame and versioned assistance data are therefore
    positioning requirements, not paperwork.
12. An eLoran groundwave does not travel at the free-space speed
    over land: the extra delay (the additional secondary factor,
    ASF) depends on ground conductivity along each path and varies
    with season and weather, so it must be mapped and corrected,
    not assumed away. A residual ASF error that differs per
    station is a range error at the speed of light (100 ns is
    about 30 m) and quickly spends the tens-of-metres target,
    while an ASF error common to every station is absorbed into
    the receiver clock estimate -- invisible in position, but it
    corrupts the timing output by the full amount. ASF mapping,
    differential reference stations and seasonal re-measurement
    are therefore part of the station network, not an afterthought.
13. Terrestrial transmitters are nearly coplanar, so the layer
    is a 2-D-plus-time service, not a 3-D one: with equal-height
    urban towers the vertical direction is exactly confounded
    with the receiver clock bias in one-way pseudoranges, and
    even round-trip ranges leave a vertical sigma of about
    108 m where the horizontal RMS is about 12 m. Height must
    come from a barometer, terrain/floor data or another layer,
    with its own stated uncertainty; freely estimating height
    from the ranges also degrades the horizontal fix.

Only the Python standard library is used so anyone can rerun the checks.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import dataclass

SPEED_OF_LIGHT_M_S = 299_792_458.0
BRAZIL_AREA_KM2 = 8_514_877.0


@dataclass(frozen=True)
class Scenario:
    name: str
    transmitter_spacing_m: float
    visible_transmitters: int
    range_noise_sigma_m: float
    multipath_probability: float
    multipath_bias_m: float


SCENARIOS = (
    Scenario("urban_5g_rtt", 500.0, 6, 15.0, 0.10, 40.0),
    Scenario("urban_4g_timing", 500.0, 6, 50.0, 0.15, 80.0),
    Scenario("suburban_mixed", 2_000.0, 5, 50.0, 0.10, 100.0),
    Scenario("rural_sparse", 15_000.0, 4, 100.0, 0.05, 200.0),
    Scenario("eloran_regional", 700_000.0, 4, 10.0, 0.02, 30.0),
)


def solve_multilateration(
    transmitters: list[tuple[float, float]],
    measured_ranges_m: list[float],
    initial_guess: tuple[float, float] = (0.0, 0.0),
    iterations: int = 30,
) -> tuple[float, float]:
    """Estimate a 2-D position from ranges using Gauss-Newton iterations."""
    if len(transmitters) != len(measured_ranges_m):
        raise ValueError("transmitters and ranges must have the same length")
    if len(transmitters) < 3:
        raise ValueError("at least three transmitters are required")

    x, y = initial_guess
    for _ in range(iterations):
        # Normal equations for J^T J delta = -J^T residual.
        a00 = a01 = a11 = b0 = b1 = 0.0
        for (tx, ty), measured in zip(transmitters, measured_ranges_m):
            dx = x - tx
            dy = y - ty
            predicted = max(math.hypot(dx, dy), 1e-9)
            residual = predicted - measured
            jx = dx / predicted
            jy = dy / predicted
            a00 += jx * jx
            a01 += jx * jy
            a11 += jy * jy
            b0 += jx * residual
            b1 += jy * residual

        determinant = a00 * a11 - a01 * a01
        if abs(determinant) < 1e-12:
            raise ValueError("degenerate transmitter geometry")

        step_x = -(a11 * b0 - a01 * b1) / determinant
        step_y = -(-a01 * b0 + a00 * b1) / determinant
        x += step_x
        y += step_y
        if math.hypot(step_x, step_y) < 1e-7:
            break
    return x, y


def _transmitter_grid(spacing_m: float, extent: int = 3) -> list[tuple[float, float]]:
    return [
        (i * spacing_m, j * spacing_m)
        for i in range(-extent, extent + 1)
        for j in range(-extent, extent + 1)
    ]


def simulate_scenario(
    scenario: Scenario, trials: int = 2_000, seed: int = 20261212
) -> dict[str, float | str | int]:
    """Monte Carlo position errors for one transmitter geometry scenario."""
    rng = random.Random(seed)
    grid = _transmitter_grid(scenario.transmitter_spacing_m)
    errors: list[float] = []

    for _ in range(trials):
        # Keep the user inside the central cell so edge effects do not
        # dominate the comparison between scenarios.
        true_x = rng.uniform(-0.5, 0.5) * scenario.transmitter_spacing_m
        true_y = rng.uniform(-0.5, 0.5) * scenario.transmitter_spacing_m
        nearest = sorted(
            grid, key=lambda point: math.hypot(true_x - point[0], true_y - point[1])
        )[: scenario.visible_transmitters]

        measured_ranges = []
        for tx, ty in nearest:
            true_range = math.hypot(true_x - tx, true_y - ty)
            noise = rng.gauss(0.0, scenario.range_noise_sigma_m)
            if rng.random() < scenario.multipath_probability:
                # Reflected paths are longer than the direct path.
                noise += abs(rng.gauss(scenario.multipath_bias_m, scenario.multipath_bias_m / 3))
            measured_ranges.append(max(true_range + noise, 0.0))

        estimated_x, estimated_y = solve_multilateration(nearest, measured_ranges)
        errors.append(math.hypot(estimated_x - true_x, estimated_y - true_y))

    errors.sort()
    return {
        "scenario": scenario.name,
        "trials": trials,
        "median_error_m": round(statistics.median(errors), 2),
        "p80_error_m": round(errors[int(0.80 * trials) - 1], 2),
        "p95_error_m": round(errors[int(0.95 * trials) - 1], 2),
    }



def _solve_linear_system(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small systems."""
    n = len(vector)
    rows = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(rows[r][col]))
        if abs(rows[pivot][col]) < 1e-12:
            raise ValueError("degenerate transmitter geometry")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(col + 1, n):
            factor = rows[r][col] / rows[col][col]
            for c in range(col, n + 1):
                rows[r][c] -= factor * rows[col][c]
    solution = [0.0] * n
    for i in range(n - 1, -1, -1):
        solution[i] = (rows[i][n] - sum(rows[i][j] * solution[j] for j in range(i + 1, n))) / rows[i][i]
    return solution


def solve_pseudoranges_with_clock_bias(
    transmitters: list[tuple[float, float]],
    pseudoranges_m: list[float],
    initial_guess: tuple[float, float] = (0.0, 0.0),
    iterations: int = 30,
) -> tuple[float, float, float]:
    """Estimate 2-D position plus a common receiver clock bias, in metres.

    One-way timing measurements are pseudoranges: every measurement is
    shifted by the same unknown amount (receiver clock offset times the
    speed of light). Estimating that bias as a third unknown absorbs it,
    at the price of needing at least four transmitters instead of three
    and of somewhat worse geometry. Time-difference (TDOA/OTDOA) and
    round-trip (RTT) methods cancel the same bias by construction; what
    they cannot cancel is a *different* timing error at each transmitter,
    which is why transmitter synchronization stays a core requirement.
    """
    if len(transmitters) != len(pseudoranges_m):
        raise ValueError("transmitters and pseudoranges must have the same length")
    if len(transmitters) < 4:
        raise ValueError("at least four transmitters are required with an unknown clock bias")

    x, y = initial_guess
    bias_m = 0.0
    for _ in range(iterations):
        normal = [[0.0] * 3 for _ in range(3)]
        gradient = [0.0] * 3
        for (tx, ty), measured in zip(transmitters, pseudoranges_m):
            dx = x - tx
            dy = y - ty
            predicted_range = max(math.hypot(dx, dy), 1e-9)
            residual = predicted_range + bias_m - measured
            jacobian = (dx / predicted_range, dy / predicted_range, 1.0)
            for i in range(3):
                gradient[i] += jacobian[i] * residual
                for j in range(3):
                    normal[i][j] += jacobian[i] * jacobian[j]
        step = _solve_linear_system(normal, [-value for value in gradient])
        x += step[0]
        y += step[1]
        bias_m += step[2]
        if math.hypot(step[0], step[1]) < 1e-7 and abs(step[2]) < 1e-7:
            break
    return x, y, bias_m


def simulate_receiver_clock_bias(
    biases_m: tuple[float, ...] = (0.0, 30.0, 100.0, 300.0),
    trials: int = 2_000,
    seed: int = 20261212,
) -> list[dict[str, float | int]]:
    """Naive ranges vs. bias-estimating pseudoranges, same noisy trials.

    Urban geometry (500 m grid, six nearest transmitters, 15 m range
    noise, no multipath, so the bias effect is isolated). A common bias
    of 30 m is a 100 ns receiver clock offset; 300 m is about 1 us. The
    naive solver, which treats pseudoranges as true ranges, is pulled
    off position as the bias grows; the bias-estimating solver is almost
    indifferent to it, paying only a small geometry penalty at zero bias.
    """
    rng = random.Random(seed)
    spacing_m = 500.0
    noise_sigma_m = 15.0
    grid = _transmitter_grid(spacing_m)
    naive_errors: dict[float, list[float]] = {bias: [] for bias in biases_m}
    aware_errors: dict[float, list[float]] = {bias: [] for bias in biases_m}

    for _ in range(trials):
        true_x = rng.uniform(-0.5, 0.5) * spacing_m
        true_y = rng.uniform(-0.5, 0.5) * spacing_m
        nearest = sorted(
            grid, key=lambda point: math.hypot(true_x - point[0], true_y - point[1])
        )[:6]
        base_ranges = [
            math.hypot(true_x - tx, true_y - ty) + rng.gauss(0.0, noise_sigma_m)
            for tx, ty in nearest
        ]
        for bias in biases_m:
            pseudoranges = [value + bias for value in base_ranges]
            naive_x, naive_y = solve_multilateration(nearest, pseudoranges)
            naive_errors[bias].append(math.hypot(naive_x - true_x, naive_y - true_y))
            aware_x, aware_y, _ = solve_pseudoranges_with_clock_bias(nearest, pseudoranges)
            aware_errors[bias].append(math.hypot(aware_x - true_x, aware_y - true_y))

    rows = []
    for bias in biases_m:
        naive = sorted(naive_errors[bias])
        aware = sorted(aware_errors[bias])
        rows.append(
            {
                "receiver_clock_bias_m": bias,
                "receiver_clock_bias_ns": round(bias / SPEED_OF_LIGHT_M_S * 1e9, 1),
                "trials": trials,
                "naive_median_error_m": round(statistics.median(naive), 2),
                "naive_p80_error_m": round(naive[int(0.80 * trials) - 1], 2),
                "bias_estimating_median_error_m": round(statistics.median(aware), 2),
                "bias_estimating_p80_error_m": round(aware[int(0.80 * trials) - 1], 2),
            }
        )
    return rows


def solve_multilateration_robust(
    transmitters: list[tuple[float, float]],
    measured_ranges_m: list[float],
    threshold_m: float = 30.0,
    iterations: int = 30,
) -> tuple[float, float]:
    """Least squares refined by asymmetric Huber reweighting.

    A reflected (NLOS) path is longer than the direct path, so a
    contaminated range is biased *long*: its residual
    (predicted - measured) goes strongly negative, while honest noise
    is symmetric. The refinement therefore downweights only large
    negative residuals (weight threshold/|residual| beyond the
    threshold, here 30 m = 2 sigma of the urban scenario) and leaves
    positive residuals at full weight. This uses the physics of the
    error instead of treating outliers as symmetric; it is a
    mitigation, not a cure, as the sensitivity table shows.
    """
    if threshold_m <= 0:
        raise ValueError("threshold must be positive")
    x, y = solve_multilateration(transmitters, measured_ranges_m)
    for _ in range(iterations):
        a00 = a01 = a11 = b0 = b1 = 0.0
        for (tx, ty), measured in zip(transmitters, measured_ranges_m):
            dx = x - tx
            dy = y - ty
            predicted = max(math.hypot(dx, dy), 1e-9)
            residual = predicted - measured
            weight = 1.0 if residual >= -threshold_m else threshold_m / abs(residual)
            jx = dx / predicted
            jy = dy / predicted
            a00 += weight * jx * jx
            a01 += weight * jx * jy
            a11 += weight * jy * jy
            b0 += weight * jx * residual
            b1 += weight * jy * residual
        determinant = a00 * a11 - a01 * a01
        if abs(determinant) < 1e-12:
            raise ValueError("degenerate transmitter geometry")
        step_x = -(a11 * b0 - a01 * b1) / determinant
        step_y = -(-a01 * b0 + a00 * b1) / determinant
        x += step_x
        y += step_y
        if math.hypot(step_x, step_y) < 1e-7:
            break
    return x, y


def simulate_nlos_sensitivity(
    probabilities: tuple[float, ...] = (0.0, 0.10, 0.25, 0.50),
    transmitter_counts: tuple[int, ...] = (6, 10),
    trials: int = 2_000,
    seed: int = 20261212,
) -> list[dict[str, float | int]]:
    """Position error vs. share of NLOS-contaminated ranges.

    Urban geometry (500 m grid, 15 m range noise). Each measurement is
    independently NLOS with the given probability and then carries an
    extra positive bias of |N(80 m, 27 m)| -- an assumed extra path
    length, not a Brazilian measurement; the pilot must measure the
    real bias distribution and NLOS share per stratum (open street,
    urban canyon, indoors). The same underlying trials are reused at
    every probability and transmitter count, so rows are paired.
    Independent contamination is optimistic: in a canyon, several
    paths can be reflected by the same buildings at once.
    """
    rng = random.Random(seed)
    spacing_m = 500.0
    noise_sigma_m = 15.0
    max_transmitters = max(transmitter_counts)
    grid = _transmitter_grid(spacing_m)
    errors: dict[tuple[float, int, str], list[float]] = {
        (p, count, solver): []
        for p in probabilities
        for count in transmitter_counts
        for solver in ("least_squares", "robust")
    }

    for _ in range(trials):
        true_x = rng.uniform(-0.5, 0.5) * spacing_m
        true_y = rng.uniform(-0.5, 0.5) * spacing_m
        nearest = sorted(
            grid, key=lambda point: math.hypot(true_x - point[0], true_y - point[1])
        )[:max_transmitters]
        base_ranges = []
        nlos_draws = []
        for tx, ty in nearest:
            base_ranges.append(
                math.hypot(true_x - tx, true_y - ty)
                + rng.gauss(0.0, noise_sigma_m)
            )
            nlos_draws.append(
                (rng.random(), abs(rng.gauss(80.0, 80.0 / 3.0)))
            )
        for probability in probabilities:
            ranges = [
                max(base + (bias if draw < probability else 0.0), 0.0)
                for base, (draw, bias) in zip(base_ranges, nlos_draws)
            ]
            for count in transmitter_counts:
                subset_tx = nearest[:count]
                subset_ranges = ranges[:count]
                est_x, est_y = solve_multilateration(subset_tx, subset_ranges)
                errors[(probability, count, "least_squares")].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )
                est_x, est_y = solve_multilateration_robust(
                    subset_tx, subset_ranges
                )
                errors[(probability, count, "robust")].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )

    rows = []
    for probability in probabilities:
        for count in transmitter_counts:
            row: dict[str, float | int] = {
                "nlos_probability": probability,
                "transmitters": count,
                "trials": trials,
            }
            for solver in ("least_squares", "robust"):
                values = sorted(errors[(probability, count, solver)])
                row[f"{solver}_median_error_m"] = round(
                    statistics.median(values), 2
                )
                row[f"{solver}_p80_error_m"] = round(
                    values[int(0.80 * trials) - 1], 2
                )
                row[f"{solver}_p95_error_m"] = round(
                    values[int(0.95 * trials) - 1], 2
                )
            rows.append(row)
    return rows


def timing_error_to_range_m(timing_error_seconds: float) -> float:
    """Convert a one-way timing error into an equivalent range error."""
    return abs(timing_error_seconds) * SPEED_OF_LIGHT_M_S


def clock_drift_after_seconds(drift_ppb: float, elapsed_seconds: float) -> float:
    """Accumulated clock offset for a constant fractional frequency drift."""
    return abs(drift_ppb) * 1e-9 * elapsed_seconds


def holdover_seconds_to_budget(drift_ppb: float, budget_ns: float) -> float:
    """Seconds until a constant frequency drift exhausts a timing budget.

    A drift of 1 ppb accumulates 1 ns of offset per second, so the time
    to spend a budget is simply budget_ns / drift_ppb. This is a lower
    bound on real degradation only if the drift stays constant; ageing,
    temperature and initial offset make real holdover shorter, which is
    why the plan requires tested, declared holdover rather than a
    datasheet number.
    """
    if drift_ppb <= 0 or budget_ns <= 0:
        raise ValueError("drift and budget must be positive")
    return budget_ns / drift_ppb


def holdover_table(
    drifts_ppb: tuple[float, ...] = (1.0, 0.1, 0.01, 0.001),
    budgets_ns: tuple[float, ...] = (100.0, 1_000.0, 10_000.0),
) -> list[dict[str, float]]:
    """Holdover duration across drift rates and timing budgets.

    The 100 ns budget is the plan's positioning-grade target (~30 m of
    range error); 1 us (~300 m) and 10 us are coarser synchronization
    budgets. Even at 0.01 ppb, 100 ns lasts under three hours: holdover
    alone cannot keep time-difference positioning alive for days, so
    fibre/eLoran redistribution or round-trip methods are mandatory.
    """
    return [
        {
            "drift_ppb": drift,
            "budget_ns": budget,
            "holdover_hours": round(
                holdover_seconds_to_budget(drift, budget) / 3_600.0, 3
            ),
        }
        for drift in drifts_ppb
        for budget in budgets_ns
    ]


def estimate_eloran_stations(
    area_km2: float = BRAZIL_AREA_KM2,
    effective_radius_km: float = 1_000.0,
    required_overlap: int = 3,
    packing_efficiency: float = 0.70,
) -> float:
    """Lower-bound station count for overlapping circular coverage.

    This is a planning bound, not a site design. Coastline, borders,
    terrain, propagation over land, redundancy and maintenance access
    push a real network above this number.
    """
    if effective_radius_km <= 0 or not (0 < packing_efficiency <= 1):
        raise ValueError("invalid coverage assumptions")
    return (
        area_km2
        * required_overlap
        / (math.pi * effective_radius_km**2 * packing_efficiency)
    )


def eloran_station_sensitivity(
    radii_km: tuple[float, ...] = (600.0, 800.0, 1_000.0, 1_200.0),
    overlaps: tuple[int, ...] = (3, 4),
) -> list[dict[str, float | int]]:
    """Station lower bound across effective-radius / overlap assumptions.

    The headline ~12 stations assumes a 1,000 km effective radius and
    triple coverage. This table shows how sensitive that bound is: a
    shorter real propagation radius or quadruple coverage (so one station
    can fail without losing a fix) pushes the bound into the dozens.
    """
    return [
        {
            "effective_radius_km": radius,
            "required_overlap": overlap,
            "station_lower_bound": round(
                estimate_eloran_stations(
                    effective_radius_km=radius, required_overlap=overlap
                ),
                2,
            ),
        }
        for radius in radii_km
        for overlap in overlaps
    ]


def pilot_sample_size(
    margin: float,
    proportion: float = 0.80,
    z: float = 1.96,
) -> int:
    """Independent fixes needed to estimate a share within a margin.

    The plan's headline target is a percentile (error <= 30 m at the
    80th percentile), which is the same statement as "at least 80% of
    fixes fall within 30 m". Estimating that share to within +/-5
    percentage points at 95% confidence (normal approximation) needs
    z^2 * p * (1 - p) / margin^2 independent fixes. Consecutive fixes
    along one route are correlated, so the effective sample is smaller
    than the raw count: pilots must spread measurements across routes,
    times, devices and environments, and report per stratum.
    """
    if not (0 < margin < 1):
        raise ValueError("margin must be between 0 and 1")
    if not (0 < proportion < 1):
        raise ValueError("proportion must be between 0 and 1")
    if z <= 0:
        raise ValueError("z must be positive")
    return math.ceil(z**2 * proportion * (1 - proportion) / margin**2)


def pilot_sample_table(
    margins: tuple[float, ...] = (0.10, 0.05, 0.03, 0.02),
    proportion: float = 0.80,
) -> list[dict[str, float | int]]:
    """Sample size per stratum across estimation margins (95% confidence)."""
    return [
        {
            "margin_percentage_points": round(margin * 100, 1),
            "independent_fixes_per_stratum": pilot_sample_size(margin, proportion),
        }
        for margin in margins
    ]


def eloran_cost_sensitivity(
    station_counts: tuple[int, ...] = (12, 25, 44),
    years: int = 20,
) -> list[dict[str, float | int]]:
    """Foreign unit costs applied to the station-count bounds.

    Station counts are the ceilings of earlier geometric bounds:
    12 = 1,000 km radius, triple coverage; 25 = 800 km, quadruple;
    44 = 600 km, quadruple (one station can fail). Two published
    unit-cost references, kept in their own currencies with no
    conversion, because scope and date differ:

    - A 2020 European maritime cost-benefit study (for a space
      agency programme) assumed GBP 4 million capital and
      GBP 0.25 million/year per eLoran transmitter, plus GBP 1
      million and GBP 0.1 million/year per control centre; two
      control centres are assumed here for redundancy.
    - A 2009 United States assessment put a new transmitter at
      about USD 15 million, in a network reusing existing sites.

    Neither is a Brazilian budget: land, towers, power autonomy,
    security, propagation (ASF) calibration, differential stations,
    receivers and mobile-network integration may be partly or
    wholly outside those scopes, and Brazilian prices, taxes and
    Amazon logistics are unmeasured. The 20-year total is
    undiscounted (capital + years x operations) so the arithmetic
    stays auditable; a real appraisal must discount and price
    Brazilian inputs. What this rejects is only the claim that the
    transmitter layer alone must cost many billions.
    """
    if years <= 0 or any(count <= 0 for count in station_counts):
        raise ValueError("station counts and years must be positive")
    rows = []
    for count in station_counts:
        capex_gbp_m = count * 4.0 + 2 * 1.0
        opex_gbp_m_per_year = count * 0.25 + 2 * 0.1
        rows.append(
            {
                "stations": count,
                "european_2020_capex_gbp_millions": round(capex_gbp_m, 2),
                "european_2020_opex_gbp_millions_per_year": round(
                    opex_gbp_m_per_year, 2
                ),
                "european_2020_undiscounted_total_gbp_millions": round(
                    capex_gbp_m + years * opex_gbp_m_per_year, 2
                ),
                "years": years,
                "us_2009_transmitter_capex_usd_millions": round(count * 15.0, 2),
            }
        )
    return rows


def _geometry_dilution(
    directions_rad: list[float], estimate_clock_bias: bool
) -> float:
    """GDOP for unit-vector range geometry, optionally with clock bias.

    Position covariance for equal range noise sigma is
    sigma^2 * (J^T J)^-1, where each row of J is the unit vector
    toward a transmitter, plus a column of ones when a common
    receiver clock bias (in metres) is also estimated. GDOP here is
    sqrt(trace of the position block), so RMS position error is
    GDOP * sigma under linearised, unbiased, equal-noise assumptions.
    """
    rows = [
        [math.cos(angle), math.sin(angle)]
        + ([1.0] if estimate_clock_bias else [])
        for angle in directions_rad
    ]
    size = len(rows[0])
    normal = [
        [sum(row[i] * row[j] for row in rows) for j in range(size)]
        for i in range(size)
    ]
    inverse_columns = [
        _solve_linear_system(
            normal, [1.0 if i == column else 0.0 for i in range(size)]
        )
        for column in range(size)
    ]
    return math.sqrt(inverse_columns[0][0] + inverse_columns[1][1])


def geometry_dilution_sensitivity(
    spreads_deg: tuple[float, ...] = (360.0, 180.0, 120.0, 90.0, 60.0, 30.0),
    transmitter_counts: tuple[int, ...] = (6, 10),
    range_noise_sigma_m: float = 15.0,
) -> list[dict[str, float | int]]:
    """RMS error vs. angular spread of receivable transmitters.

    Transmitters are spread evenly over a sector of the given width
    centred on one direction (360 degrees = evenly all around).
    Distances do not enter linearised GDOP; only directions do, which
    is the point: six transmitters down one street are not the same
    coverage as six around the user.

    Two measurement types are compared at the urban scenario's 15 m
    range noise. Round-trip (RTT) ranges are true ranges. One-way
    pseudoranges must also estimate the receiver clock bias; in a
    narrow sector that bias is nearly confounded with position along
    the sector, so the pseudorange RMS explodes (about 54 m at a
    90-degree sector with six transmitters, against 14 m for RTT)
    even though the same six transmitters all around give about
    12 m either way. Adding transmitters inside the same narrow
    sector barely helps: ten at 60 degrees still give about 100 m.

    Linearised, equal-noise, no-multipath arithmetic: it isolates
    geometry, so real canyon errors (NLOS on top) are worse. The
    design consequence is that coverage and pilot strata must be
    specified by angular spread / GDOP, one-way timing must not be
    the only method where transmitters are one-sided (canyons,
    corridors, coast), and the uncertainty shown to the user must be
    an elongated ellipse, not a circle.
    """
    if range_noise_sigma_m <= 0:
        raise ValueError("range noise sigma must be positive")
    if any(count < 4 for count in transmitter_counts):
        raise ValueError("at least four transmitters are required")
    if any(not (0 < spread <= 360) for spread in spreads_deg):
        raise ValueError("angular spread must be in (0, 360] degrees")
    rows = []
    for count in transmitter_counts:
        for spread in spreads_deg:
            if spread >= 360:
                directions = [2 * math.pi * i / count for i in range(count)]
            else:
                width = math.radians(spread)
                directions = [
                    -width / 2 + width * i / (count - 1)
                    for i in range(count)
                ]
            gdop_rtt = _geometry_dilution(directions, False)
            gdop_pseudo = _geometry_dilution(directions, True)
            rows.append(
                {
                    "transmitters": count,
                    "angular_spread_deg": spread,
                    "range_noise_sigma_m": range_noise_sigma_m,
                    "gdop_round_trip": round(gdop_rtt, 3),
                    "rms_round_trip_m": round(
                        gdop_rtt * range_noise_sigma_m, 2
                    ),
                    "gdop_pseudorange": round(gdop_pseudo, 3),
                    "rms_pseudorange_m": round(
                        gdop_pseudo * range_noise_sigma_m, 2
                    ),
                }
            )
    return rows


def service_availability(
    transmitters_in_range: int,
    required: int = 4,
    per_transmitter_availability: float = 0.99,
    common_cause_outage_probability: float = 0.0,
) -> float:
    """Probability that enough transmitters are up to compute a fix.

    Exact binomial arithmetic: with n transmitters in range, each
    independently available with probability p, the service exists
    when at least `required` are up (four for one-way pseudoranges
    with an unknown receiver clock bias, three for round-trip or
    time-difference methods). A common-cause term multiplies the
    result by (1 - q): shared power, backhaul, a regional blackout
    or a maintenance error can take every counted transmitter down
    together, and no amount of same-cause redundancy lifts the
    service above that ceiling.

    The per-transmitter figures are assumptions for sensitivity, not
    measured Brazilian availability; the pilot and the operator
    contracts must measure and publish the real ones, counting
    planned maintenance as unavailability.
    """
    if required < 1 or transmitters_in_range < required:
        raise ValueError("transmitters in range must be at least the required count")
    if not (0 < per_transmitter_availability <= 1):
        raise ValueError("per-transmitter availability must be in (0, 1]")
    if not (0 <= common_cause_outage_probability < 1):
        raise ValueError("common-cause probability must be in [0, 1)")
    p = per_transmitter_availability
    independent = sum(
        math.comb(transmitters_in_range, up)
        * p**up
        * (1 - p) ** (transmitters_in_range - up)
        for up in range(required, transmitters_in_range + 1)
    )
    return (1 - common_cause_outage_probability) * independent


def service_availability_sensitivity(
    availabilities: tuple[float, ...] = (0.95, 0.99),
    transmitter_counts: tuple[int, ...] = (4, 5, 6, 8),
    required: int = 4,
    common_cause_probabilities: tuple[float, ...] = (0.0, 0.01),
) -> list[dict[str, float | int]]:
    """Service availability vs. spare transmitters and common cause.

    Headline rows: at 99% per transmitter, exactly the minimum four
    in range gives about 96.06% service (~345 hours a year with no
    fix); five gives 99.90% (~8.6 hours) and six 99.998% (~0.17
    hours). At 95% per transmitter the minimum gives only 81.45%
    (~1,625 hours) and even six gives 99.78% (~19.5 hours). A 1%
    common-cause outage caps every row at 99% (~88 hours a year),
    however many transmitters are counted. Coverage must therefore
    be specified as an availability target with spare transmitters
    above the minimum, staggered maintenance, and diverse power,
    backhaul and operators -- not as a bare transmitter count.
    """
    rows = []
    for availability in availabilities:
        for count in transmitter_counts:
            for common_cause in common_cause_probabilities:
                service = service_availability(
                    count,
                    required=required,
                    per_transmitter_availability=availability,
                    common_cause_outage_probability=common_cause,
                )
                rows.append(
                    {
                        "per_transmitter_availability": availability,
                        "transmitters_in_range": count,
                        "required": required,
                        "common_cause_outage_probability": common_cause,
                        "service_availability_percent": round(service * 100, 4),
                        "downtime_hours_per_year": round(
                            (1 - service) * 8_760.0, 2
                        ),
                    }
                )
    return rows


# Chi-square 99.9th percentiles by degrees of freedom: the residual
# test below is calibrated to a 0.1% false-alarm rate.
_CHI_SQUARE_999 = {1: 10.828, 2: 13.816, 3: 16.266, 4: 18.467, 5: 20.515}


def integrity_detection_sensitivity(
    transmitter_counts: tuple[int, ...] = (4, 5, 6, 8),
    biases_m: tuple[float, ...] = (0.0, 60.0, 100.0, 150.0),
    range_noise_sigma_m: float = 15.0,
    trials: int = 4_000,
    seed: int = 20261212,
) -> list[dict[str, float | int]]:
    """Can residuals catch one biased/spoofed measurement?

    Linearised pseudoranges from transmitters evenly all around
    (favourable geometry), estimating x, y and the receiver clock
    bias -- three unknowns, so n transmitters leave n-3 residual
    degrees of freedom. One measurement carries an extra bias
    (a spoofed, miscalibrated or badly reflected signal); the
    others carry only Gaussian noise at the urban scenario's
    15 m sigma. Detection is the standard residual chi-square
    test at a 0.1% false-alarm rate.

    Headline rows: a 60 m bias (4 sigma) is detected only about
    10% of the time at the four-transmitter minimum and about
    20% with eight, yet it pulls the median position to about
    32 m at the minimum. A 100 m bias is caught about 52% of
    the time at the minimum, 88% with eight. Four transmitters
    can raise an alarm but cannot identify the culprit --
    excluding one leaves an untestable remainder; five allow
    exclusion and retest. A coordinated spoof that shifts every
    measurement consistently is invisible to residuals at any
    count, which is why authentication and cross-layer checks
    are requirements, not extras. Assumed bias sizes, not
    measured attack data.
    """
    if range_noise_sigma_m <= 0:
        raise ValueError("range noise sigma must be positive")
    if any(count - 3 not in _CHI_SQUARE_999 for count in transmitter_counts):
        raise ValueError("transmitter counts must be between 4 and 8")
    rows = []
    for count in transmitter_counts:
        directions = [
            (math.cos(2 * math.pi * i / count), math.sin(2 * math.pi * i / count))
            for i in range(count)
        ]
        design = [[ux, uy, 1.0] for ux, uy in directions]
        normal = [
            [sum(row[i] * row[j] for row in design) for j in range(3)]
            for i in range(3)
        ]
        threshold = _CHI_SQUARE_999[count - 3]
        for bias in biases_m:
            rng = random.Random(seed + count)
            detected = 0
            errors = []
            for _ in range(trials):
                measured = [
                    rng.gauss(0.0, range_noise_sigma_m)
                    + (bias if i == 0 else 0.0)
                    for i in range(count)
                ]
                gradient = [
                    sum(design[r][i] * measured[r] for r in range(count))
                    for i in range(3)
                ]
                estimate = _solve_linear_system(normal, gradient)
                residual_ss = sum(
                    (
                        measured[r]
                        - sum(design[r][j] * estimate[j] for j in range(3))
                    )
                    ** 2
                    for r in range(count)
                )
                if residual_ss / range_noise_sigma_m**2 > threshold:
                    detected += 1
                errors.append(math.hypot(estimate[0], estimate[1]))
            rows.append(
                {
                    "transmitters": count,
                    "residual_degrees_of_freedom": count - 3,
                    "single_measurement_bias_m": bias,
                    "range_noise_sigma_m": range_noise_sigma_m,
                    "false_alarm_rate_percent": 0.1,
                    "detection_percent": round(detected / trials * 100, 2),
                    "median_position_error_m": round(
                        statistics.median(errors), 2
                    ),
                    "trials": trials,
                }
            )
    return rows


def dead_reckoning_sensitivity(
    heading_errors_deg: tuple[float, ...] = (1.0, 3.0, 10.0),
    scale_errors_percent: tuple[float, ...] = (0.0, 2.0, 5.0),
    speeds_m_s: tuple[float, ...] = (1.4, 10.0, 30.0),
    error_budget_m: float = 30.0,
) -> list[dict[str, float]]:
    """How far can sensors carry a position between fixes?

    Exact straight-line arithmetic: travelling a true distance d
    while the estimated heading is off by a constant angle and
    the estimated speed/step length is off by a constant scale
    factor puts the estimated position a distance
    d * sqrt(1 + (1+s)^2 - 2(1+s)cos(theta)) from the truth --
    error grows in proportion to distance travelled, however
    good the last fix was. The table reports that growth per
    kilometre, the distance at which it consumes the 30 m urban
    budget on its own, and the time that takes at walking
    (1.4 m/s), urban driving (10 m/s) and highway (30 m/s)
    speeds. Heading and scale errors are assumptions for
    sensitivity (a disturbed compass in a steel-and-concrete
    city is the 10-degree row), not measured phone data; turns,
    map matching and zero-velocity updates can do better, and
    gyro bias that itself drifts can do worse. The plan
    consequence: correction interval is a service parameter,
    and displayed uncertainty must grow with distance and time
    since the last trustworthy fix.
    """
    if error_budget_m <= 0:
        raise ValueError("error budget must be positive")
    if any(speed <= 0 for speed in speeds_m_s):
        raise ValueError("speeds must be positive")
    if any(heading < 0 for heading in heading_errors_deg):
        raise ValueError("heading errors must not be negative")
    rows = []
    for heading_deg in heading_errors_deg:
        theta = math.radians(heading_deg)
        for scale_percent in scale_errors_percent:
            scale = scale_percent / 100.0
            growth_per_m = math.sqrt(
                1.0
                + (1.0 + scale) ** 2
                - 2.0 * (1.0 + scale) * math.cos(theta)
            )
            if growth_per_m == 0:
                raise ValueError("zero heading and scale error never drifts")
            distance_to_budget_m = error_budget_m / growth_per_m
            row: dict[str, float] = {
                "heading_error_deg": heading_deg,
                "scale_error_percent": scale_percent,
                "error_growth_m_per_km": round(growth_per_m * 1_000.0, 2),
                "distance_to_budget_m": round(distance_to_budget_m, 1),
                "error_budget_m": error_budget_m,
            }
            for speed in speeds_m_s:
                row[f"seconds_to_budget_at_{speed:g}_m_s"] = round(
                    distance_to_budget_m / speed, 1
                )
            rows.append(row)
    return rows


def transmitter_coordinate_sensitivity(
    independent_sigmas_m: tuple[float, ...] = (0.0, 3.0, 10.0, 30.0),
    common_shifts_m: tuple[float, ...] = (0.0, 10.0, 30.0),
    transmitter_counts: tuple[int, ...] = (6, 10),
    trials: int = 2_000,
    seed: int = 20261212,
) -> list[dict[str, float | int | str]]:
    """Position error vs. error in the assumed transmitter coordinates.

    Urban geometry (500 m grid, 15 m range noise, no multipath, so
    the coordinate effect is isolated); the same trials are reused
    for every row. Two failure shapes are compared:

    - Independent errors: each assumed coordinate is off by a
      Gaussian error of the stated sigma per axis (a sloppy survey,
      a rooftop antenna recorded at the building centroid). This
      acts like extra range noise, so more transmitters dilute it:
      at 30 m sigma the P80 error is about 35.5 m with six
      transmitters and about 27.6 m with ten.
    - Common shift: every assumed coordinate is displaced by the
      same vector (a datum/frame mismatch between the assistance
      database and the map, or a whole database in the wrong
      frame). The solver then returns a position displaced by
      exactly that vector, residuals unchanged -- residual
      integrity monitoring cannot see it at any count. A 30 m
      common shift puts the median error at about 31 m with six
      transmitters and about 30.9 m with ten: the whole urban
      budget, spent before any radio effect.

    Sigmas and shifts are assumptions for sensitivity, not a survey
    of any real antenna database; the pilot must audit the actual
    coordinates it uses. The design consequence is a stated
    coordinate-accuracy tolerance (a few metres keeps the
    independent term negligible), an explicit reference frame and
    epoch in signed, versioned assistance data, re-survey after
    any antenna move, and independent ground-control checks --
    known reference receivers whose computed position must match
    their surveyed position -- because only an outside reference
    can catch a common shift.
    """
    if trials <= 0:
        raise ValueError("trials must be positive")
    if any(count < 3 for count in transmitter_counts):
        raise ValueError("at least three transmitters are required")
    if any(sigma < 0 for sigma in independent_sigmas_m):
        raise ValueError("coordinate sigmas must not be negative")
    if any(shift < 0 for shift in common_shifts_m):
        raise ValueError("common shifts must not be negative")
    rng = random.Random(seed)
    spacing_m = 500.0
    noise_sigma_m = 15.0
    max_transmitters = max(transmitter_counts)
    grid = _transmitter_grid(spacing_m)
    errors: dict[tuple[str, float, int], list[float]] = {
        (mode, magnitude, count): []
        for mode, magnitudes in (
            ("independent", independent_sigmas_m),
            ("common_shift", common_shifts_m),
        )
        for magnitude in magnitudes
        for count in transmitter_counts
    }
    for _ in range(trials):
        true_x = rng.uniform(-0.5, 0.5) * spacing_m
        true_y = rng.uniform(-0.5, 0.5) * spacing_m
        nearest = sorted(
            grid, key=lambda point: math.hypot(true_x - point[0], true_y - point[1])
        )[:max_transmitters]
        ranges = [
            math.hypot(true_x - tx, true_y - ty)
            + rng.gauss(0.0, noise_sigma_m)
            for tx, ty in nearest
        ]
        unit_errors = [
            (rng.gauss(0.0, 1.0), rng.gauss(0.0, 1.0)) for _ in nearest
        ]
        for count in transmitter_counts:
            for sigma in independent_sigmas_m:
                assumed = [
                    (tx + sigma * ux, ty + sigma * uy)
                    for (tx, ty), (ux, uy) in zip(
                        nearest[:count], unit_errors[:count]
                    )
                ]
                est_x, est_y = solve_multilateration(
                    assumed, ranges[:count]
                )
                errors[("independent", sigma, count)].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )
            for shift in common_shifts_m:
                assumed = [
                    (tx + shift, ty) for tx, ty in nearest[:count]
                ]
                est_x, est_y = solve_multilateration(
                    assumed, ranges[:count]
                )
                errors[("common_shift", shift, count)].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )
    rows = []
    for (mode, magnitude, count), values in errors.items():
        ordered = sorted(values)
        rows.append(
            {
                "error_mode": mode,
                "coordinate_error_m": magnitude,
                "transmitters": count,
                "trials": trials,
                "median_error_m": round(statistics.median(ordered), 2),
                "p80_error_m": round(ordered[int(0.80 * trials) - 1], 2),
                "p95_error_m": round(ordered[int(0.95 * trials) - 1], 2),
            }
        )
    return rows


def eloran_asf_sensitivity(
    residual_sigmas_ns: tuple[float, ...] = (0.0, 30.0, 65.0, 100.0, 300.0),
    common_offsets_ns: tuple[float, ...] = (100.0, 1_000.0),
    station_counts: tuple[int, ...] = (4, 5),
    trials: int = 2_000,
    seed: int = 20261212,
) -> list[dict[str, float | int | str]]:
    """Position and timing error vs. residual eLoran ASF error.

    Regional geometry: stations evenly around the user at 500 km,
    user within 100 km of the centre, 10 m receiver range noise,
    pseudoranges solved with the receiver clock bias estimated.
    The same trials are reused for every row. Two failure shapes:

    - Independent residual: after ASF maps and differential
      corrections, each station's remaining ASF error is a
      Gaussian of the stated sigma. Published Loran/eLoran work
      puts the uncorrected ASF itself at roughly 1-8 microseconds
      over a continental landmass, varying by 1-2 microseconds
      even locally, with diurnal temporal variation under 100 ns
      and larger seasonal variation; 10 ns is about 3 m of range,
      so a 20 m class target needs total variation under roughly
      65 ns. Here a 65 ns residual sigma already gives a P80
      position error of about 28 m with four stations, and 100 ns
      about 40 m -- past the tens-of-metres target before any
      other error source.
    - Common offset: every station's ASF is wrong by the same
      fixed amount (a stale seasonal map, a regional weather
      shift). The clock-bias estimate absorbs it, so position is
      unchanged, but the recovered receiver clock -- the timing
      output -- is wrong by the full offset: a common 1 us ASF
      error is a 1 us timing error with a perfectly good-looking
      position.

    Sigmas and offsets are assumptions for sensitivity, anchored
    to the published magnitudes above, not measurements over
    Brazilian soil. The design consequence is that ASF must be
    surveyed per path, published as signed, versioned,
    season-aware correction grids, refreshed by differential
    reference stations, and re-measured across seasons and
    biomes in the pilot -- coverage circles alone say nothing
    about whether the delay over that ground is known to the
    tens of nanoseconds the accuracy target requires.
    """
    if trials <= 0:
        raise ValueError("trials must be positive")
    if any(count < 4 for count in station_counts):
        raise ValueError("at least four stations are required with an unknown clock bias")
    if any(sigma < 0 for sigma in residual_sigmas_ns):
        raise ValueError("ASF residual sigmas must not be negative")
    if any(offset < 0 for offset in common_offsets_ns):
        raise ValueError("ASF common offsets must not be negative")
    rng = random.Random(seed)
    station_radius_m = 500_000.0
    noise_sigma_m = 10.0
    clock_bias_m = 300.0
    max_stations = max(station_counts)
    # Station subsets must stay evenly spread, so build per count.
    stations_by_count = {
        count: [
            (
                station_radius_m * math.cos(2.0 * math.pi * i / count),
                station_radius_m * math.sin(2.0 * math.pi * i / count),
            )
            for i in range(count)
        ]
        for count in station_counts
    }
    position_errors: dict[tuple[str, float, int], list[float]] = {
        (mode, magnitude, count): []
        for mode, magnitudes in (
            ("independent_residual", residual_sigmas_ns),
            ("common_offset", common_offsets_ns),
        )
        for magnitude in magnitudes
        for count in station_counts
    }
    timing_errors: dict[tuple[str, float, int], list[float]] = {
        key: [] for key in position_errors
    }
    for _ in range(trials):
        true_x = rng.uniform(-100_000.0, 100_000.0)
        true_y = rng.uniform(-100_000.0, 100_000.0)
        unit_asf = [rng.gauss(0.0, 1.0) for _ in range(max_stations)]
        unit_noise = [rng.gauss(0.0, 1.0) for _ in range(max_stations)]
        for count in station_counts:
            subset = stations_by_count[count]
            base_ranges = [
                math.hypot(true_x - sx, true_y - sy)
                + clock_bias_m
                + noise_sigma_m * unit_noise[i]
                for i, (sx, sy) in enumerate(subset)
            ]
            for sigma_ns in residual_sigmas_ns:
                sigma_m = timing_error_to_range_m(sigma_ns * 1e-9)
                pseudoranges = [
                    value + sigma_m * unit_asf[i]
                    for i, value in enumerate(base_ranges)
                ]
                est_x, est_y, est_bias = solve_pseudoranges_with_clock_bias(
                    subset, pseudoranges
                )
                key = ("independent_residual", sigma_ns, count)
                position_errors[key].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )
                timing_errors[key].append(
                    abs(est_bias - clock_bias_m) / SPEED_OF_LIGHT_M_S * 1e9
                )
            for offset_ns in common_offsets_ns:
                offset_m = timing_error_to_range_m(offset_ns * 1e-9)
                pseudoranges = [value + offset_m for value in base_ranges]
                est_x, est_y, est_bias = solve_pseudoranges_with_clock_bias(
                    subset, pseudoranges
                )
                key = ("common_offset", offset_ns, count)
                position_errors[key].append(
                    math.hypot(est_x - true_x, est_y - true_y)
                )
                timing_errors[key].append(
                    abs(est_bias - clock_bias_m) / SPEED_OF_LIGHT_M_S * 1e9
                )
    rows = []
    for (mode, magnitude, count), values in position_errors.items():
        ordered = sorted(values)
        rows.append(
            {
                "error_mode": mode,
                "asf_error_ns": magnitude,
                "stations": count,
                "trials": trials,
                "median_position_error_m": round(statistics.median(ordered), 2),
                "p80_position_error_m": round(ordered[int(0.80 * trials) - 1], 2),
                "median_timing_error_ns": round(
                    statistics.median(timing_errors[(mode, magnitude, count)]), 1
                ),
            }
        )
    return rows


def vertical_observability_sensitivity(
    height_prior_sigma_m: float = 5.0,
) -> list[dict[str, float | int | str | bool | None]]:
    """Horizontal RMS and vertical sigma vs. transmitter height geometry.

    Linearised covariance at the true position, transmitters evenly
    around the user at a fixed radius, equal range noise. Unknowns
    are x, y, z and, for one-way pseudoranges, the receiver clock
    bias in metres. A height prior (barometer, terrain model or
    floor database, stated sigma) adds one pseudo-measurement of z.

    Terrestrial transmitters sit near one plane, so the vertical
    component of every line-of-sight unit vector is tiny and nearly
    equal. With equal-height urban towers (30 m, 500 m away, user
    at 1.5 m, 15 m range noise) that component is identical in
    every row, hence exactly collinear with the clock-bias column:
    height and clock are not separately identifiable from
    pseudoranges at all. Round-trip ranges remove the clock column
    but still leave a vertical sigma of about 108 m against a
    horizontal RMS of about 12 m. Varied tower heights (10-60 m)
    break the exact collinearity yet leave a vertical sigma near
    505 m for pseudoranges -- and estimating that free height
    degrades the horizontal RMS from about 12 m to about 25 m.
    A 5 m height prior restores the horizontal RMS and makes the
    vertical sigma essentially the prior itself: the ranges
    contribute almost nothing to height. The eLoran geometry
    (200 m masts 500 km away, 10 m noise) is the extreme: height
    is unidentifiable with a clock bias and has a 12.5 km sigma
    even with true ranges. Only short-range anchors with real
    height diversity (20 m away, 1-4 m heights, 0.3 m noise) get
    a vertical sigma near 1.8 m, still several times the
    horizontal RMS.

    Radii, heights and sigmas are assumptions for sensitivity, not
    a survey of any real network. The design consequence is that
    the terrestrial service must be specified and displayed as
    2-D position plus time, with height supplied by a named
    source (barometer calibrated at known points, terrain/floor
    data) carrying its own uncertainty and pilot metric (for
    example floor identification indoors). Promising a 3-D fix
    from the ranges alone would repeat, vertically, the false
    precision the plan rejects horizontally.
    """
    if height_prior_sigma_m <= 0:
        raise ValueError("height prior sigma must be positive")
    varied_towers_m = (10.0, 20.0, 30.0, 45.0, 60.0, 25.0)
    # name, radius m, transmitter heights m, user height m,
    # range noise sigma m, estimate clock bias, use height prior
    scenarios = (
        ("urban_equal_height_pseudorange", 500.0, (30.0,) * 6, 1.5, 15.0, True, False),
        ("urban_equal_height_round_trip", 500.0, (30.0,) * 6, 1.5, 15.0, False, False),
        ("urban_varied_height_pseudorange", 500.0, varied_towers_m, 1.5, 15.0, True, False),
        ("urban_varied_height_round_trip", 500.0, varied_towers_m, 1.5, 15.0, False, False),
        ("urban_equal_height_pseudorange_height_prior", 500.0, (30.0,) * 6, 1.5, 15.0, True, True),
        ("eloran_equal_mast_pseudorange", 500_000.0, (200.0,) * 4, 0.0, 10.0, True, False),
        ("eloran_equal_mast_round_trip", 500_000.0, (200.0,) * 4, 0.0, 10.0, False, False),
        ("eloran_pseudorange_height_prior", 500_000.0, (200.0,) * 4, 0.0, 10.0, True, True),
        ("indoor_varied_anchor_round_trip", 20.0, (1.0, 2.0, 3.0, 4.0, 2.5, 3.5), 1.5, 0.3, False, False),
    )
    rows = []
    for name, radius_m, heights_m, user_z_m, sigma_m, clock, prior in scenarios:
        jacobian = []
        for index, height_m in enumerate(heights_m):
            angle = 2.0 * math.pi * index / len(heights_m)
            dx = -radius_m * math.cos(angle)
            dy = -radius_m * math.sin(angle)
            dz = user_z_m - height_m
            slant = math.sqrt(dx * dx + dy * dy + dz * dz)
            jacobian.append(
                [dx / slant, dy / slant, dz / slant] + ([1.0] if clock else [])
            )
        size = len(jacobian[0])
        normal = [
            [sum(row[i] * row[j] for row in jacobian) for j in range(size)]
            for i in range(size)
        ]
        if prior:
            # Pseudo-measurement of z with the stated sigma, scaled
            # into the same dimensionless normal equations.
            normal[2][2] += (sigma_m / height_prior_sigma_m) ** 2
        try:
            inverse_columns = [
                _solve_linear_system(
                    normal, [1.0 if i == column else 0.0 for i in range(size)]
                )
                for column in range(size)
            ]
        except ValueError:
            rows.append(
                {
                    "scenario": name,
                    "measurement": "pseudorange" if clock else "round_trip",
                    "transmitters": len(heights_m),
                    "range_noise_sigma_m": sigma_m,
                    "height_prior_sigma_m": height_prior_sigma_m if prior else None,
                    "height_identifiable": False,
                    "horizontal_rms_m": None,
                    "vertical_sigma_m": None,
                }
            )
            continue
        rows.append(
            {
                "scenario": name,
                "measurement": "pseudorange" if clock else "round_trip",
                "transmitters": len(heights_m),
                "range_noise_sigma_m": sigma_m,
                "height_prior_sigma_m": height_prior_sigma_m if prior else None,
                "height_identifiable": True,
                "horizontal_rms_m": round(
                    sigma_m
                    * math.sqrt(inverse_columns[0][0] + inverse_columns[1][1]),
                    2,
                ),
                "vertical_sigma_m": round(
                    sigma_m * math.sqrt(inverse_columns[2][2]), 2
                ),
            }
        )
    return rows


def velocity_estimation_sensitivity(
    position_sigma_m: float = 10.0,
    difference_intervals_s: tuple[float, ...] = (1.0, 5.0, 10.0, 30.0),
    slope_windows_fixes: tuple[int, ...] = (11, 31, 61),
    fix_interval_s: float = 1.0,
    correlated_rho: float = 0.9,
) -> list[dict[str, object]]:
    """Velocity/heading noise from differentiating noisy position fixes.

    Position accuracy does not imply velocity accuracy: differencing
    two fixes divides their noise by the interval, so a 10 m per-axis
    fix differenced at 1 Hz carries ~14 m/s of velocity noise.
    Averaging (least-squares slope over a window) buys velocity
    precision with estimate age -- the slope describes the window
    centre, not now -- and with blindness to acceleration inside the
    window. Correlated fix errors (a slowly varying common bias)
    partly cancel in a difference, but that cancellation is a
    property of the error process, not something to promise.
    Heading from velocity inherits sigma_v / speed, so it is poor
    exactly at walking speed. Sigmas are assumptions for
    sensitivity, not measurements of any real network.
    """
    if position_sigma_m <= 0 or fix_interval_s <= 0:
        raise ValueError("sigmas and intervals must be positive")
    if any(dt <= 0 for dt in difference_intervals_s):
        raise ValueError("difference intervals must be positive")
    if any(n < 2 for n in slope_windows_fixes):
        raise ValueError("slope windows need at least two fixes")
    if not 0.0 <= correlated_rho < 1.0:
        raise ValueError("correlation must be in [0, 1)")

    def row(scenario: str, method: str, window_s: float, age_s: float,
            sigma_v: float) -> dict[str, object]:
        return {
            "scenario": scenario,
            "method": method,
            "window_s": round(window_s, 2),
            "estimate_age_s": round(age_s, 2),
            "velocity_sigma_mps": round(sigma_v, 3),
            "velocity_sigma_kmh": round(sigma_v * 3.6, 2),
            "heading_sigma_deg_walking_1_4_mps": round(
                math.degrees(math.atan(sigma_v / 1.4)), 2
            ),
            "heading_sigma_deg_vehicle_15_mps": round(
                math.degrees(math.atan(sigma_v / 15.0)), 2
            ),
        }

    rows: list[dict[str, object]] = []
    for dt in difference_intervals_s:
        sigma_v = math.sqrt(2.0) * position_sigma_m / dt
        rows.append(row(f"difference_{dt:g}s", "difference", dt, dt / 2.0, sigma_v))
    for n in slope_windows_fixes:
        window_s = (n - 1) * fix_interval_s
        sigma_v = (
            position_sigma_m
            * math.sqrt(12.0 / (n * (n * n - 1)))
            / fix_interval_s
        )
        rows.append(
            row(f"slope_{n}_fixes", "least_squares_slope", window_s,
                window_s / 2.0, sigma_v)
        )
    dt = 10.0
    sigma_v = position_sigma_m * math.sqrt(2.0 * (1.0 - correlated_rho)) / dt
    rows.append(
        row("difference_10s_correlated", "difference_correlated", dt,
            dt / 2.0, sigma_v)
    )
    return rows


def _noncentral_chi2_df2_survival(threshold: float, noncentrality: float) -> float:
    """P(X > threshold) for noncentral chi-square with 2 degrees of freedom.

    Exact series: a Poisson mixture of central chi-squares with even
    degrees of freedom, summed in log space so large noncentrality
    (a gross spoof offset) does not underflow.
    """
    mu = noncentrality / 2.0
    x = threshold / 2.0
    if mu == 0.0:
        return math.exp(-x)
    terms: list[float] = []
    k_max = int(mu + 12.0 * math.sqrt(mu + 1.0) + 50)
    for k in range(k_max + 1):
        log_poisson = -mu + k * math.log(mu) - math.lgamma(k + 1)
        log_inner_terms = [
            -x + j * math.log(x) - math.lgamma(j + 1) for j in range(k + 1)
        ]
        peak = max(log_inner_terms)
        log_inner = peak + math.log(
            sum(math.exp(value - peak) for value in log_inner_terms)
        )
        terms.append(log_poisson + log_inner)
    peak = max(terms)
    return min(1.0, math.exp(peak) * sum(math.exp(value - peak) for value in terms))


def cross_layer_disagreement_sensitivity(
    cases: tuple[tuple[float, float, float, int], ...] = (
        (10.0, 10.0, 30.0, 1),
        (10.0, 10.0, 50.0, 1),
        (10.0, 10.0, 100.0, 1),
        (15.0, 15.0, 50.0, 1),
        (15.0, 15.0, 100.0, 1),
        (10.0, 30.0, 100.0, 1),
        (10.0, 30.0, 200.0, 1),
        (10.0, 10.0, 30.0, 10),
    ),
    false_alarm_rate: float = 0.001,
) -> list[dict[str, object]]:
    """How large a spoof offset cross-layer comparison can actually see.

    Two independent 2-D fixes with per-axis sigmas a and b differ by a
    vector with per-axis sigma sqrt(a^2 + b^2); alarming when the
    difference exceeds a radius set for the stated false-alarm rate is
    a chi-square test with 2 degrees of freedom. A coordinated spoof
    that shifts one layer by a fixed offset is detected with the
    noncentral chi-square probability below. Averaging N comparisons
    divides the difference sigma by sqrt(N) only if the errors are
    independent across comparisons -- a slowly varying bias in either
    layer does not average away, and the fixes must be aligned in
    time, since misalignment at speed looks exactly like an offset.
    Sigmas are assumptions for sensitivity, not measurements.
    """
    if not 0.0 < false_alarm_rate < 1.0:
        raise ValueError("false-alarm rate must be in (0, 1)")
    threshold_statistic = -2.0 * math.log(false_alarm_rate)

    def detection(offset_m: float, difference_sigma_m: float) -> float:
        ratio = offset_m / difference_sigma_m
        if ratio >= 12.0:
            return 1.0  # miss probability is far below double precision here
        return _noncentral_chi2_df2_survival(
            threshold_statistic, ratio**2
        )

    def min_detectable_offset(difference_sigma_m: float) -> float:
        low, high = 0.0, 10.0 * difference_sigma_m
        for _ in range(60):
            mid = (low + high) / 2.0
            if detection(mid, difference_sigma_m) < 0.90:
                low = mid
            else:
                high = mid
        return high

    rows: list[dict[str, object]] = []
    for sigma_a, sigma_b, offset_m, averaged in cases:
        if sigma_a <= 0 or sigma_b <= 0 or offset_m < 0 or averaged < 1:
            raise ValueError("sigmas positive, offset non-negative, averaged >= 1")
        difference_sigma = math.hypot(sigma_a, sigma_b) / math.sqrt(averaged)
        rows.append(
            {
                "scenario": (
                    f"sigma_{sigma_a:g}_{sigma_b:g}_offset_{offset_m:g}"
                    f"_averaged_{averaged}"
                ),
                "layer_a_sigma_m": sigma_a,
                "layer_b_sigma_m": sigma_b,
                "spoof_offset_m": offset_m,
                "comparisons_averaged": averaged,
                "difference_sigma_m": round(difference_sigma, 2),
                "alarm_threshold_m": round(
                    math.sqrt(threshold_statistic) * difference_sigma, 2
                ),
                "detection_probability_percent": round(
                    100.0 * detection(offset_m, difference_sigma), 2
                ),
                "min_detectable_offset_90pct_m": round(
                    min_detectable_offset(difference_sigma), 2
                ),
            }
        )
    return rows


def _binomial_cdf_le(k: int, n: int, q: float) -> float:
    """P(X <= k) for X ~ Binomial(n, q), summed in log space."""
    terms = []
    for i in range(k + 1):
        terms.append(
            math.lgamma(n + 1)
            - math.lgamma(i + 1)
            - math.lgamma(n - i + 1)
            + i * math.log(q)
            + (n - i) * math.log1p(-q)
        )
    peak = max(terms)
    return min(1.0, math.exp(peak) * sum(math.exp(t - peak) for t in terms))


def rare_event_demonstration_sensitivity(
    failure_rates: tuple[float, ...] = (0.01, 0.001, 0.0001, 0.00001),
    allowed_failures: tuple[int, ...] = (0, 1),
    pilot_hours: tuple[int, ...] = (168, 720, 2160, 8760),
    confidence: float = 0.95,
) -> dict[str, list[dict[str, object]]]:
    """How long a pilot must run to demonstrate a rare-failure target.

    Availability and integrity targets are claims about rare events:
    "at most 0.1% of epochs fail". With zero failures in n independent
    epochs, the exact one-sided binomial bound only excludes failure
    rates q with (1 - q)^n <= 1 - confidence, so demonstrating
    q <= 0.1% at 95% confidence needs about 2,995 failure-free
    independent epochs, and q <= 0.01% needs about 29,956. Allowing
    one failure makes the required run longer, not shorter. Epochs
    must be independent: consecutive seconds of one outage, or fixes
    along one route, are one event wearing many timestamps, so the
    calendar translation below counts one independent epoch per hour
    as an illustration, not as a sampling promise. A short pilot can
    therefore measure accuracy percentiles (hundreds of fixes) long
    before it can demonstrate availability or integrity rates; those
    claims need continuous monitoring over months, staged targets, or
    both, and must be published with the epoch definition and the
    bound actually demonstrated, not the target hoped for.
    """
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be in (0, 1)")
    alpha = 1.0 - confidence

    def epochs_needed(q: float, k: int) -> int:
        low, high = 1, 1
        while _binomial_cdf_le(k, high, q) > alpha:
            high *= 2
        while low < high:
            mid = (low + high) // 2
            if _binomial_cdf_le(k, mid, q) <= alpha:
                high = mid
            else:
                low = mid + 1
        return low

    requirements: list[dict[str, object]] = []
    for q in failure_rates:
        if not 0.0 < q < 1.0:
            raise ValueError("failure rates must be in (0, 1)")
        for k in allowed_failures:
            if k < 0:
                raise ValueError("allowed failures must be non-negative")
            n = epochs_needed(q, k)
            requirements.append(
                {
                    "scenario": f"q_{q:g}_allowed_{k}",
                    "max_failure_rate_percent": round(100.0 * q, 4),
                    "allowed_failures": k,
                    "independent_epochs_needed": n,
                    "days_at_one_epoch_per_hour": round(n / 24.0, 1),
                }
            )

    bounds: list[dict[str, object]] = []
    for hours in pilot_hours:
        if hours <= 0:
            raise ValueError("pilot hours must be positive")
        # Zero failures in `hours` hourly epochs: largest q not
        # excluded at the stated confidence.
        q_max = 1.0 - alpha ** (1.0 / hours)
        bounds.append(
            {
                "scenario": f"zero_failures_{hours}_hourly_epochs",
                "hourly_epochs": hours,
                "days": round(hours / 24.0, 1),
                "demonstrated_max_failure_rate_percent": round(
                    100.0 * q_max, 4
                ),
                "demonstrated_min_availability_percent": round(
                    100.0 * (1.0 - q_max), 4
                ),
            }
        )
    return {
        "demonstration_requirements": requirements,
        "pilot_duration_bounds": bounds,
    }


def ground_truth_error_sensitivity(
    target_p80_m: float = 30.0,
    truth_ratios: tuple[float, ...] = (0.0, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0),
    inflation_budgets: tuple[float, ...] = (0.02, 0.05, 0.10),
    speeds_kmh: tuple[float, ...] = (5.0, 30.0, 60.0, 100.0),
    time_offsets_s: tuple[float, ...] = (0.1, 0.5, 1.0),
) -> dict[str, list[dict[str, object]]]:
    """How accurate pilot ground truth must be to judge a P80 target.

    A pilot does not observe system error; it observes system error
    minus ground-truth error. If both are independent, isotropic and
    roughly Gaussian per axis, variances add, so every radial
    percentile scales by sqrt(1 + ratio^2) where ratio is truth
    sigma over system sigma: truth at 30% of the system inflates the
    observed P80 by about 4.4%, truth at 50% by 11.8%, and truth as
    noisy as the system by 41.4% -- a system exactly at a 30 m target
    then reads as 42.43 m and fails its own pilot. Keeping inflation
    under 5% requires truth P80 at most about 32% of the target
    (9.6 m against 30 m); under 2%, at most about 20% (6.0 m).
    Two failure modes sit outside this arithmetic and must be ruled
    out by protocol, not assumed away: truth taken from the same
    satellite signals the pilot is meant to replace is correlated
    with the environment (worst exactly in the urban canyon stratum)
    and can flatter or punish the system for the truth's own error;
    and a fixed truth bias (wrong datum, surveyed point offset,
    antenna lever arm) does not average down with sample size.
    Moving truth adds a third term: a time offset between truth and
    system timestamps looks like position error of speed x offset,
    so 1 s at 60 km/h is 16.67 m of phantom error before either
    system has erred. Ground truth is therefore a budgeted
    instrument -- surveyed points or an independent reference with
    declared P80, datum, lever arm and timestamp alignment per
    stratum -- not whatever position the test phone reports.
    """
    if target_p80_m <= 0:
        raise ValueError("target_p80_m must be positive")
    inflation: list[dict[str, object]] = []
    for ratio in truth_ratios:
        if ratio < 0:
            raise ValueError("truth ratios must be non-negative")
        factor = math.sqrt(1.0 + ratio * ratio)
        inflation.append(
            {
                "scenario": f"truth_ratio_{ratio:g}",
                "truth_to_system_sigma_ratio": ratio,
                "truth_p80_m": round(target_p80_m * ratio, 2),
                "observed_p80_m_if_system_at_target": round(
                    target_p80_m * factor, 2
                ),
                "inflation_percent": round(100.0 * (factor - 1.0), 2),
            }
        )
    budgets: list[dict[str, object]] = []
    for budget in inflation_budgets:
        if budget <= 0:
            raise ValueError("inflation budgets must be positive")
        max_ratio = math.sqrt((1.0 + budget) ** 2 - 1.0)
        budgets.append(
            {
                "scenario": f"inflation_budget_{budget:g}",
                "max_inflation_percent": round(100.0 * budget, 2),
                "max_truth_to_system_ratio": round(max_ratio, 4),
                "max_truth_p80_m": round(target_p80_m * max_ratio, 2),
            }
        )
    alignment: list[dict[str, object]] = []
    for speed in speeds_kmh:
        if speed < 0:
            raise ValueError("speeds must be non-negative")
        for offset in time_offsets_s:
            if offset < 0:
                raise ValueError("time offsets must be non-negative")
            alignment.append(
                {
                    "scenario": f"speed_{speed:g}_kmh_offset_{offset:g}_s",
                    "speed_kmh": speed,
                    "time_offset_s": offset,
                    "phantom_error_m": round(speed / 3.6 * offset, 2),
                }
            )
    return {
        "truth_error_inflation": inflation,
        "truth_accuracy_budgets": budgets,
        "timestamp_alignment": alignment,
    }


def _ar1_variance_inflation(n: int, rho: float) -> float:
    """Exact variance inflation of a mean under AR(1) correlation rho."""
    if rho == 0.0:
        return 1.0
    return (1.0 + rho) / (1.0 - rho) - 2.0 * rho * (1.0 - rho**n) / (
        n * (1.0 - rho) ** 2
    )


def pilot_effective_sample_sensitivity(
    required_independent: int = 246,
    raw_fixes: int = 3_600,
    correlations: tuple[float, ...] = (0.0, 0.5, 0.8, 0.9, 0.95, 0.99),
    correlation_lengths_m: tuple[float, ...] = (25.0, 50.0, 100.0, 200.0),
    max_residual_correlation: float = 0.1,
    speed_kmh: float = 30.0,
) -> dict[str, list[dict[str, object]]]:
    """Effective pilot sample size when consecutive fixes are correlated.

    The pilot sample-size check requires 246 *independent* positions
    per stratum for a P80 estimate within +/-5 points at 95%
    confidence. Fixes logged at 1 Hz along one route are not
    independent: multipath, geometry and atmosphere change slowly, so
    consecutive errors correlate. Under an assumed AR(1) correlation
    rho between neighbouring fixes (an assumption to be measured per
    stratum, not a field result), the exact variance inflation of a
    mean is (1+rho)/(1-rho) minus a finite-sample term, and the
    effective sample size is n divided by that factor: one hour at
    1 Hz (3,600 fixes) is worth about 190 independent positions at
    rho=0.9 and only about 19 at rho=0.99, so the confidence interval
    is 4.35x to 13.91x wider than the raw count suggests. Reaching
    246 effective positions then needs about 4,665 raw fixes at
    rho=0.9 (38.9 km at 30 km/h) and about 48,855 at rho=0.99
    (407.1 km). Read spatially with an assumed exponential correlation
    length L (rho = exp(-spacing/L)), spacing fixes so residual
    correlation falls to 0.1 needs about 2.30*L between kept fixes:
    at L=100 m that is 230 m spacing and a 56.4 km route per stratum
    for 246 kept positions. Correlation length and rho are properties
    of each stratum, device and speed, so the pilot must estimate the
    autocorrelation from its own residuals and report effective
    sample size (or use thinning/block resampling) next to every
    percentile; counting raw 1 Hz fixes as independent manufactures
    confidence the data do not contain.
    """
    if required_independent <= 0 or raw_fixes <= 0:
        raise ValueError("sample sizes must be positive")
    if not 0.0 < max_residual_correlation < 1.0:
        raise ValueError("max_residual_correlation must be in (0, 1)")
    if speed_kmh <= 0:
        raise ValueError("speed_kmh must be positive")
    effective: list[dict[str, object]] = []
    for rho in correlations:
        if not 0.0 <= rho < 1.0:
            raise ValueError("correlations must be in [0, 1)")
        inflation = _ar1_variance_inflation(raw_fixes, rho)
        # Smallest raw count whose effective size reaches the target.
        low, high = required_independent, required_independent
        while high / _ar1_variance_inflation(high, rho) < required_independent:
            high *= 2
        while low < high:
            mid = (low + high) // 2
            if mid / _ar1_variance_inflation(mid, rho) >= required_independent:
                high = mid
            else:
                low = mid + 1
        effective.append(
            {
                "scenario": f"rho_{rho:g}",
                "neighbour_correlation": rho,
                "raw_fixes": raw_fixes,
                "variance_inflation": round(inflation, 3),
                "effective_independent": round(raw_fixes / inflation, 1),
                "interval_width_multiplier": round(math.sqrt(inflation), 2),
                "raw_fixes_for_target": low,
                "hours_at_1hz_for_target": round(low / 3_600.0, 2),
                "route_km_at_speed_for_target": round(
                    low * speed_kmh / 3.6 / 1_000.0, 1
                ),
            }
        )
    spatial: list[dict[str, object]] = []
    for length in correlation_lengths_m:
        if length <= 0:
            raise ValueError("correlation lengths must be positive")
        spacing = -length * math.log(max_residual_correlation)
        spatial.append(
            {
                "scenario": f"correlation_length_{length:g}_m",
                "correlation_length_m": length,
                "spacing_m_for_residual_correlation": round(spacing),
                "route_km_for_target": round(
                    (required_independent - 1) * spacing / 1_000.0, 1
                ),
            }
        )
    return {"effective_sample": effective, "spatial_thinning": spatial}


def _asf_interpolation_error_ns(
    sigma_ns: float, length_km: float, spacing_km: float, shape: str
) -> float:
    """Bilinear-interpolation error sigma at a survey-grid cell centre.

    The ASF residual field is modelled as stationary with variance
    sigma^2 and correlation rho(h) at separation h: Gaussian
    exp(-(h/L)^2) for a smooth field, exponential exp(-h/L) for a
    rough one. At the centre of a square cell of side d, bilinear
    interpolation is the mean of the four corners; its error variance
    is sigma^2 * (1 + Var(mean)/sigma^2 - 2*rho(d/sqrt(2))), with
    Var(mean)/sigma^2 = (4 + 8*rho(d) + 4*rho(d*sqrt(2))) / 16.
    """
    if shape == "gaussian":
        def rho(h: float) -> float:
            return math.exp(-((h / length_km) ** 2))
    elif shape == "exponential":
        def rho(h: float) -> float:
            return math.exp(-h / length_km)
    else:
        raise ValueError("shape must be 'gaussian' or 'exponential'")
    var_mean = (
        4.0 + 8.0 * rho(spacing_km) + 4.0 * rho(spacing_km * math.sqrt(2.0))
    ) / 16.0
    cov = rho(spacing_km / math.sqrt(2.0))
    return sigma_ns * math.sqrt(max(0.0, 1.0 + var_mean - 2.0 * cov))


def eloran_asf_grid_sensitivity(
    sigma_ns: float = 200.0,
    correlation_lengths_km: tuple[float, ...] = (10.0, 25.0, 50.0, 100.0),
    budgets_ns: tuple[float, ...] = (20.0, 30.0),
    pilot_area_km2: float = 100_000.0,
    spacings_km: tuple[float, ...] = (5.0, 10.0, 20.0, 40.0),
    reference_length_km: float = 50.0,
) -> dict[str, list[dict[str, object]]]:
    """Survey-grid spacing needed to interpolate ASF corrections.

    The ASF check showed the 10-20 m eLoran target needs a residual
    of a few tens of nanoseconds after correction grids. This check
    asks what grid spacing delivers that residual by interpolation
    alone, under assumed field statistics: residual-field sigma
    (default 200 ns around the regional mean -- an assumption, since
    published uncorrected ASF varies by microseconds), correlation
    length L, and correlation shape. The shape dominates: at
    sigma=200 ns and L=50 km, a smooth (Gaussian) field allows about
    19.3 km spacing for a 20 ns interpolation sigma -- roughly 268
    survey points per 100,000 km2 pilot area, each point measuring
    every receivable station at once -- while a rough (exponential)
    field with the same sigma and L allows only about 0.9 km, over
    400 times as many points. At L=25 km the Gaussian spacing falls
    to about 9.7 km. So grid density cannot be budgeted from sigma
    alone: the pilot must measure the ASF variogram (sigma, length
    and shape, per biome and season) before promising a correction
    grid, and if the field is rough, conductivity-model prediction
    plus differential reference stations must carry what brute-force
    survey density cannot.
    """
    if sigma_ns <= 0 or pilot_area_km2 <= 0 or reference_length_km <= 0:
        raise ValueError("sigma, pilot area and reference length must be positive")
    max_spacing: list[dict[str, object]] = []
    for length in correlation_lengths_km:
        if length <= 0:
            raise ValueError("correlation lengths must be positive")
        for budget in budgets_ns:
            if budget <= 0:
                raise ValueError("budgets must be positive")
            row: dict[str, object] = {
                "scenario": f"length_{length:g}_km_budget_{budget:g}_ns",
                "correlation_length_km": length,
                "budget_ns": budget,
            }
            for shape in ("gaussian", "exponential"):
                low, high = 0.0, 1.0
                while _asf_interpolation_error_ns(
                    sigma_ns, length, high, shape
                ) <= budget:
                    high *= 2.0
                for _ in range(80):
                    mid = (low + high) / 2.0
                    if _asf_interpolation_error_ns(
                        sigma_ns, length, mid, shape
                    ) <= budget:
                        low = mid
                    else:
                        high = mid
                row[f"max_spacing_km_{shape}"] = round(low, 2)
                if shape == "gaussian":
                    row["survey_points_gaussian_per_pilot_area"] = round(
                        pilot_area_km2 / low**2
                    )
            max_spacing.append(row)
    error_at_spacing: list[dict[str, object]] = []
    for spacing in spacings_km:
        if spacing <= 0:
            raise ValueError("spacings must be positive")
        error_at_spacing.append(
            {
                "scenario": f"spacing_{spacing:g}_km",
                "spacing_km": spacing,
                "correlation_length_km": reference_length_km,
                "error_sigma_ns_gaussian": round(
                    _asf_interpolation_error_ns(
                        sigma_ns, reference_length_km, spacing, "gaussian"
                    ),
                    2,
                ),
                "error_sigma_ns_exponential": round(
                    _asf_interpolation_error_ns(
                        sigma_ns, reference_length_km, spacing, "exponential"
                    ),
                    2,
                ),
            }
        )
    return {"max_spacing": max_spacing, "error_at_spacing": error_at_spacing}


def mobile_positioning_load_sensitivity(
    active_users: tuple[int, ...] = (1_000, 10_000, 100_000),
    fix_intervals_s: tuple[float, ...] = (1.0, 10.0, 60.0),
    assumed_signalling_kb_per_fix: float = 4.0,
    sector_active_users: tuple[int, ...] = (100, 500, 2_000),
    assumed_sector_capacity_fixes_per_s: float = 20.0,
    broadcast_assistance_kb: float = 10.0,
    broadcast_interval_s: float = 60.0,
) -> dict[str, object]:
    """Crisis-surge load: per-user fixes scale with users, broadcast does not.

    A GNSS outage makes everyone fall back at once, exactly when the
    mobile network may also be congested or degraded. Per-user methods
    (round-trip ranging, network-computed fixes) cost one transaction
    per user per fix, so demand is users / fix interval; passive
    downlink measurement with broadcast assistance costs a shared
    signal plus periodic assistance data, independent of user count.
    All capacities and message sizes here are stated assumptions for
    sensitivity, not measurements of any operator or standard: the
    pilot must measure real per-sector capacity. The queue multiplier
    is the exact M/M/1 mean-response factor 1 / (1 - utilisation),
    which diverges as demand approaches capacity -- the cliff, not
    the average, is the design constraint. At the assumed 20 fixes/s
    per sector, 500 active users can sustain only one fix per 25 s
    each and 2,000 users one per 100 s, while 100,000 users fixing
    every 10 s generate 10,000 fixes/s and, at an assumed 4 kB of
    signalling per fix, 320 Mbit/s of aggregate signalling; a 10 kB
    assistance broadcast every 60 s is about 1.33 kbit/s regardless
    of how many phones listen.
    """
    if assumed_signalling_kb_per_fix <= 0:
        raise ValueError("signalling per fix must be positive")
    if assumed_sector_capacity_fixes_per_s <= 0:
        raise ValueError("sector capacity must be positive")
    if broadcast_assistance_kb <= 0 or broadcast_interval_s <= 0:
        raise ValueError("broadcast size and interval must be positive")
    demand: list[dict[str, object]] = []
    for users in active_users:
        if users <= 0:
            raise ValueError("active users must be positive")
        for interval in fix_intervals_s:
            if interval <= 0:
                raise ValueError("fix intervals must be positive")
            fixes_per_s = users / interval
            demand.append(
                {
                    "scenario": f"users_{users}_interval_{interval:g}_s",
                    "active_users": users,
                    "fix_interval_s": interval,
                    "fixes_per_s": round(fixes_per_s, 2),
                    "signalling_mbit_per_s": round(
                        fixes_per_s * assumed_signalling_kb_per_fix * 8.0 / 1_000.0,
                        2,
                    ),
                }
            )
    sector: list[dict[str, object]] = []
    for users in sector_active_users:
        if users <= 0:
            raise ValueError("sector active users must be positive")
        for interval in fix_intervals_s:
            if interval <= 0:
                raise ValueError("fix intervals must be positive")
            fixes_per_s = users / interval
            utilisation = fixes_per_s / assumed_sector_capacity_fixes_per_s
            sector.append(
                {
                    "scenario": f"sector_users_{users}_interval_{interval:g}_s",
                    "sector_active_users": users,
                    "fix_interval_s": interval,
                    "fixes_per_s": round(fixes_per_s, 2),
                    "utilisation": round(utilisation, 3),
                    "sustainable_interval_s": round(
                        users / assumed_sector_capacity_fixes_per_s, 2
                    ),
                    "mm1_response_multiplier": (
                        round(1.0 / (1.0 - utilisation), 2)
                        if utilisation < 1.0
                        else None
                    ),
                }
            )
    return {
        "demand": demand,
        "sector": sector,
        "broadcast_assistance_kbit_per_s": round(
            broadcast_assistance_kb * 8.0 / broadcast_interval_s, 2
        ),
    }


def position_age_sensitivity(
    speeds_kmh: tuple[float, ...] = (5.0, 30.0, 60.0, 100.0),
    ages_s: tuple[float, ...] = (0.1, 0.5, 1.0, 2.0, 5.0),
    age_allocations_m: tuple[float, ...] = (5.0, 30.0),
    accelerations_m_per_s2: tuple[float, ...] = (1.0, 2.0, 5.0),
) -> dict[str, object]:
    """Age of the delivered fix: a correct fix delivered late is wrong.

    Accuracy figures describe the position at the measurement epoch.
    If the consumer treats that fix as "now" after an age t (queueing,
    network round-trip, computation, display), a user moving at speed
    v has moved v*t, so staleness alone spends the error budget: at
    100 km/h one second of age is 27.78 m, nearly the whole 30 m urban
    budget, and keeping staleness under a 5 m allocation allows only
    0.30 s of age at 60 km/h and 0.18 s at 100 km/h. Timestamping the
    fix at its measurement epoch and extrapolating with the estimated
    velocity removes the v*t term; the residual is then the manoeuvre
    term 0.5*a*t^2 for unmodelled acceleration a -- 4 m after 2 s at
    an assumed 2 m/s^2, but 62.5 m after 5 s at an assumed 5 m/s^2
    (hard braking), so extrapolation buys seconds, not minutes.
    Speeds, allocations and accelerations are stated assumptions for
    sensitivity, not measurements; the pilot must publish the
    end-to-end age distribution it actually delivers.
    """
    stale: list[dict[str, object]] = []
    max_age: list[dict[str, object]] = []
    for speed_kmh in speeds_kmh:
        if speed_kmh <= 0:
            raise ValueError("speeds must be positive")
        speed_m_per_s = speed_kmh / 3.6
        for age_s in ages_s:
            if age_s < 0:
                raise ValueError("ages must not be negative")
            stale.append(
                {
                    "scenario": f"speed_{speed_kmh:g}_kmh_age_{age_s:g}_s",
                    "speed_kmh": speed_kmh,
                    "age_s": age_s,
                    "stale_error_m": round(speed_m_per_s * age_s, 2),
                }
            )
        for allocation_m in age_allocations_m:
            if allocation_m <= 0:
                raise ValueError("age allocations must be positive")
            max_age.append(
                {
                    "scenario": (
                        f"speed_{speed_kmh:g}_kmh_allocation_{allocation_m:g}_m"
                    ),
                    "speed_kmh": speed_kmh,
                    "allocation_m": allocation_m,
                    "max_age_s": round(allocation_m / speed_m_per_s, 2),
                }
            )
    extrapolated: list[dict[str, object]] = []
    for acceleration in accelerations_m_per_s2:
        if acceleration < 0:
            raise ValueError("accelerations must not be negative")
        for age_s in ages_s:
            if age_s < 0:
                raise ValueError("ages must not be negative")
            extrapolated.append(
                {
                    "scenario": f"accel_{acceleration:g}_age_{age_s:g}_s",
                    "acceleration_m_per_s2": acceleration,
                    "age_s": age_s,
                    "residual_m": round(0.5 * acceleration * age_s**2, 2),
                }
            )
    return {"stale": stale, "max_age": max_age, "extrapolated": extrapolated}


def lifecycle_cost_sensitivity(
    station_counts: tuple[int, ...] = (12, 25, 44),
    discount_rates: tuple[float, ...] = (0.0, 0.03, 0.06, 0.10),
    years: int = 20,
    phased_stations: int = 25,
    phased_tranches: int = 5,
) -> dict[str, object]:
    """Lifecycle cost: discounting, operations share, phased rollout.

    Same published foreign unit costs as eloran_cost_sensitivity
    (European 2020 reference: GBP 4 million capital and GBP 0.25
    million/year per transmitter, GBP 1 million and GBP 0.1
    million/year per control centre, two centres) -- still not a
    Brazilian budget. Exact annuity arithmetic: capital at year 0,
    operations at the end of years 1..years, NPV = capex + opex *
    (1 - (1+r)^-years)/r, equivalent annual cost = NPV divided by
    the same annuity factor. Discount rates are stated assumptions
    for sensitivity; a Brazilian appraisal must choose its own rate
    and price Brazilian inputs.

    What it shows: the undiscounted 20-year total overstates the
    present cost by about a quarter at a 6% discount rate (GBP 231
    million undiscounted vs GBP 176 million NPV for 25 stations);
    even so, operations are about 42% of NPV, so a capital-only approval
    that starves operations buys a decaying network -- the budget
    must separate capital, operations and transition, with
    operations funded for the whole horizon. Phasing the 25-station
    case in five annual tranches of five stations (control centres
    upfront, operations proportional to installed stations) cuts
    NPV at 6% by about an eighth (12.4%), but full coverage arrives four
    years later: phasing trades money for years of partial service,
    it is not a free saving, and the comparison must state the
    coverage delivered in each year.
    """
    if years <= 0 or any(count <= 0 for count in station_counts):
        raise ValueError("station counts and years must be positive")
    if any(rate < 0 for rate in discount_rates):
        raise ValueError("discount rates must not be negative")
    if phased_stations <= 0 or phased_tranches <= 0:
        raise ValueError("phased rollout inputs must be positive")
    if phased_stations % phased_tranches != 0:
        raise ValueError("phased stations must divide into tranches")

    def annuity_factor(rate: float) -> float:
        if rate == 0.0:
            return float(years)
        return (1.0 - (1.0 + rate) ** -years) / rate

    rows: list[dict[str, object]] = []
    for count in station_counts:
        capex = count * 4.0 + 2 * 1.0
        opex = count * 0.25 + 2 * 0.1
        for rate in discount_rates:
            factor = annuity_factor(rate)
            npv = capex + opex * factor
            rows.append(
                {
                    "scenario": f"stations_{count}_rate_{rate:g}",
                    "stations": count,
                    "discount_rate": rate,
                    "capex_gbp_millions": round(capex, 2),
                    "opex_gbp_millions_per_year": round(opex, 2),
                    "npv_gbp_millions": round(npv, 2),
                    "opex_share_of_npv_percent": round(
                        100.0 * opex * factor / npv, 2
                    ),
                    "equivalent_annual_cost_gbp_millions": round(
                        npv / factor, 2
                    ),
                }
            )
    # Phased rollout of the middle case at a 6% discount rate.
    rate = 0.06
    per_tranche = phased_stations // phased_tranches
    phased_npv = 2 * 1.0  # control centres upfront
    installed = 0
    for year in range(years):
        if year < phased_tranches:
            phased_npv += per_tranche * 4.0 / (1.0 + rate) ** year
            installed += per_tranche
        opex_year = installed * 0.25 + 2 * 0.1
        phased_npv += opex_year / (1.0 + rate) ** (year + 1)
    upfront_capex = phased_stations * 4.0 + 2 * 1.0
    upfront_opex = phased_stations * 0.25 + 2 * 0.1
    upfront_npv = upfront_capex + upfront_opex * annuity_factor(rate)
    phased = {
        "stations": phased_stations,
        "tranches": phased_tranches,
        "stations_per_tranche": per_tranche,
        "discount_rate": rate,
        "upfront_npv_gbp_millions": round(upfront_npv, 2),
        "phased_npv_gbp_millions": round(phased_npv, 2),
        "npv_saving_percent": round(
            100.0 * (upfront_npv - phased_npv) / upfront_npv, 2
        ),
        "full_coverage_delay_years": phased_tranches - 1,
    }
    return {"npv_by_rate": rows, "phased_rollout": phased}


def repair_time_sensitivity(
    availability_targets: tuple[float, ...] = (0.95, 0.99, 0.999, 0.9999),
    mtbf_days: tuple[float, ...] = (30.0, 90.0, 180.0, 365.0),
    repair_hours: tuple[float, ...] = (4.0, 24.0, 72.0, 168.0),
    reference_mtbf_days: float = 90.0,
    planned_maintenance_hours_per_year: tuple[float, ...] = (24.0, 32.0, 48.0, 96.0),
) -> dict[str, object]:
    """Repair-time budget behind a per-transmitter availability figure.

    The availability sensitivity assumes each transmitter is up 95% or
    99% of the time, but never says what that demands of repair. Exact
    steady-state arithmetic: availability A = MTBF / (MTBF + MTTR),
    so the mean repair time (detection, travel, fix and return to
    service included) must satisfy MTTR <= MTBF * (1 - A) / A, and the
    annual downtime budget is (1 - A) * 8,760 hours, which planned
    maintenance also spends. MTBF values, repair times and maintenance
    schedules are stated assumptions for sensitivity, not measured
    Brazilian figures.

    What it shows: at an assumed 90-day MTBF, 99% availability allows
    a mean repair of only 21.82 hours -- a three-day repair (72 hours,
    plausible for a remote site) delivers 96.77% per transmitter, and
    a week delivers 92.78%, worse than the 95% sensitivity case.
    Planned maintenance alone can break the budget before any failure:
    4 hours a month is 48 hours a year, 54.8% of the whole 99% budget
    (87.6 hours), and 8 hours a month exceeds it outright. A 99.9%
    per-transmitter target allows 2.16 hours mean repair at the same
    MTBF, which no crewed dispatch to a remote site meets: high
    availability must come from redundancy above the minimum, on-site
    spares, autonomous restart and staggered maintenance, with MTBF,
    MTTR and planned-downtime hours published per site class -- not
    from an availability percentage asserted without a repair plan.
    """
    if any(not 0 < target < 1 for target in availability_targets):
        raise ValueError("availability targets must be between 0 and 1")
    if any(days <= 0 for days in mtbf_days) or reference_mtbf_days <= 0:
        raise ValueError("MTBF values must be positive")
    if any(hours < 0 for hours in repair_hours):
        raise ValueError("repair hours must not be negative")
    if any(hours < 0 for hours in planned_maintenance_hours_per_year):
        raise ValueError("planned maintenance hours must not be negative")

    max_repair: list[dict[str, object]] = []
    for target in availability_targets:
        for days in mtbf_days:
            max_repair.append(
                {
                    "scenario": f"target_{target:g}_mtbf_{days:g}_days",
                    "availability_target": target,
                    "mtbf_days": days,
                    "downtime_budget_hours_per_year": round(
                        (1.0 - target) * 8760.0, 2
                    ),
                    "max_mean_repair_hours": round(
                        days * 24.0 * (1.0 - target) / target, 2
                    ),
                }
            )
    reference_mtbf_hours = reference_mtbf_days * 24.0
    delivered: list[dict[str, object]] = []
    for hours in repair_hours:
        availability = reference_mtbf_hours / (reference_mtbf_hours + hours)
        delivered.append(
            {
                "scenario": f"mtbf_{reference_mtbf_days:g}_days_repair_{hours:g}_hours",
                "mtbf_days": reference_mtbf_days,
                "mean_repair_hours": hours,
                "availability_percent": round(100.0 * availability, 3),
                "downtime_hours_per_year": round(
                    (1.0 - availability) * 8760.0, 2
                ),
            }
        )
    planned: list[dict[str, object]] = []
    for hours in planned_maintenance_hours_per_year:
        planned.append(
            {
                "scenario": f"planned_{hours:g}_hours_per_year",
                "planned_hours_per_year": hours,
                "share_of_99_percent_budget_percent": round(
                    100.0 * hours / (0.01 * 8760.0), 1
                ),
                "share_of_99_9_percent_budget_percent": round(
                    100.0 * hours / (0.001 * 8760.0), 1
                ),
            }
        )
    return {
        "max_mean_repair": max_repair,
        "delivered_availability": delivered,
        "planned_maintenance": planned,
    }


def power_autonomy_sensitivity(
    site_loads_kw: tuple[float, ...] = (2.0, 10.0, 50.0),
    autonomy_hours: tuple[float, ...] = (24.0, 72.0, 168.0),
    fuel_litres_per_kwh: float = 0.27,
    battery_usable_wh_per_kg: float = 150.0,
    tank_litres: float = 1000.0,
) -> dict[str, object]:
    """Backup-power autonomy behind a transmitter availability figure.

    The availability and repair sensitivities assume a transmitter is
    up, but a grid outage is exactly the common cause that can take
    many sites down together in the crisis the network insures
    against. Exact energy arithmetic: energy = load x hours; fuel
    volume uses an assumed litres-per-kWh figure for a small
    generator; battery mass uses an assumed usable watt-hours per
    kilogram at pack level. Site loads, conversion figures and tank
    size are stated assumptions for sensitivity, not measured
    Brazilian figures and not a claim about any real transmitter's
    consumption.

    What it shows: at an assumed 10 kW site load, 72 hours needs
    720 kWh -- about 194 litres of fuel but 4.8 tonnes of battery;
    at an assumed 50 kW, a week needs 8,400 kWh, about 2,268 litres
    and 56 tonnes of battery. Batteries bridge hours; fuel (with
    resupply access) bridges days. A 1,000-litre tank at the assumed
    conversion lasts about 370 hours at 10 kW but only about
    74 hours at 50 kW, so autonomy is a per-site-class specification
    (load, hours, storage, resupply route), not the words "backup
    power" in a plan.
    """
    if any(load <= 0 for load in site_loads_kw):
        raise ValueError("site loads must be positive")
    if any(hours <= 0 for hours in autonomy_hours):
        raise ValueError("autonomy hours must be positive")
    if fuel_litres_per_kwh <= 0 or battery_usable_wh_per_kg <= 0:
        raise ValueError("conversion figures must be positive")
    if tank_litres <= 0:
        raise ValueError("tank size must be positive")

    rows: list[dict[str, object]] = []
    for load in site_loads_kw:
        for hours in autonomy_hours:
            energy_kwh = load * hours
            rows.append(
                {
                    "scenario": f"load_{load:g}_kw_{hours:g}_hours",
                    "site_load_kw": load,
                    "autonomy_hours": hours,
                    "energy_kwh": round(energy_kwh, 1),
                    "fuel_litres": round(energy_kwh * fuel_litres_per_kwh, 1),
                    "battery_mass_tonnes": round(
                        energy_kwh * 1000.0 / battery_usable_wh_per_kg / 1000.0, 2
                    ),
                }
            )
    tank: list[dict[str, object]] = []
    for load in site_loads_kw:
        tank.append(
            {
                "scenario": f"tank_{tank_litres:g}_litres_load_{load:g}_kw",
                "site_load_kw": load,
                "tank_litres": tank_litres,
                "autonomy_hours": round(
                    tank_litres / (load * fuel_litres_per_kwh), 1
                ),
                "annual_energy_mwh": round(load * 8760.0 / 1000.0, 2),
            }
        )
    return {"autonomy": rows, "tank_autonomy": tank}


def radio_horizon_sensitivity(
    tower_heights_m: tuple[float, ...] = (10.0, 30.0, 50.0, 100.0),
    receiver_height_m: float = 1.5,
    usable_radius_fractions: tuple[float, ...] = (0.5, 0.7, 1.0),
    mean_transmitters_in_range: tuple[int, ...] = (4, 6),
) -> dict[str, object]:
    """Radio-horizon ceiling on the mobile layer's rural spacing.

    Exact geometry with the standard 4/3-Earth refraction model:
    horizon distance from height h is sqrt(2 * R_eff * h + h^2),
    and tower and receiver horizons add. A positioning fix needs
    several transmitters in range at once (four minimum for
    pseudoranges, six for redundancy), so on a square grid of
    spacing s the mean count inside radius R is pi * R^2 / s^2,
    which caps s for any target mean count. Tower and receiver
    heights and the usable-radius fractions are stated assumptions
    for sensitivity, not a survey of any real network.

    What it shows: an assumed 30 m tower and a receiver at 1.5 m
    have a combined horizon of about 27.6 km, so even if the whole
    horizon were usable -- it is not: terrain, Fresnel clearance,
    link budget and non-line-of-sight paths all shrink the usable
    radius -- a mean of six transmitters in range caps spacing at
    about 20.0 km, roughly 250 sites per 100,000 km2; at an assumed
    50% usable fraction that becomes about 10.0 km and about 1,001
    sites. Quadrupling tower height to 100 m only stretches the
    horizon to about 46.3 km (square-root law). The horizon is a
    ceiling on spacing, never a coverage promise: rural coverage
    claims must state assumed heights, usable-radius evidence and
    the mean (and worst-case) transmitter count, not a radius.
    """
    if any(height <= 0 for height in tower_heights_m):
        raise ValueError("tower heights must be positive")
    if receiver_height_m <= 0:
        raise ValueError("receiver height must be positive")
    if any(not 0 < fraction <= 1 for fraction in usable_radius_fractions):
        raise ValueError("usable radius fractions must be in (0, 1]")
    if any(count <= 0 for count in mean_transmitters_in_range):
        raise ValueError("transmitter counts must be positive")

    effective_earth_radius_km = 6371.0 * 4.0 / 3.0

    def horizon_km(height_m: float) -> float:
        height_km = height_m / 1000.0
        return math.sqrt(
            2.0 * effective_earth_radius_km * height_km + height_km**2
        )

    receiver_horizon_km = horizon_km(receiver_height_m)
    rows: list[dict[str, object]] = []
    for tower_m in tower_heights_m:
        combined_km = horizon_km(tower_m) + receiver_horizon_km
        for fraction in usable_radius_fractions:
            usable_km = combined_km * fraction
            for count in mean_transmitters_in_range:
                spacing_km = usable_km * math.sqrt(math.pi / count)
                rows.append(
                    {
                        "scenario": (
                            f"tower_{tower_m:g}_m_usable_{fraction:g}"
                            f"_mean_{count}"
                        ),
                        "tower_height_m": tower_m,
                        "combined_horizon_km": round(combined_km, 2),
                        "usable_radius_fraction": fraction,
                        "usable_radius_km": round(usable_km, 2),
                        "mean_transmitters_in_range": count,
                        "max_grid_spacing_km": round(spacing_km, 2),
                        "sites_per_100k_km2": round(
                            100_000.0 / spacing_km**2, 1
                        ),
                    }
                )
    return {"spacing": rows}


def offline_map_storage_sensitivity(
    zoom_levels: tuple[int, ...] = (12, 14, 16),
    areas_km2: tuple[float, ...] = (1_000.0, 100_000.0, 8_500_000.0),
    assumed_tile_kb: tuple[float, ...] = (10.0, 30.0, 100.0),
    latitude_degrees: float = 15.0,
) -> dict[str, object]:
    """Storage cost of offline map packs, by zoom, area and tile size.

    Exact tile geometry: at zoom z a standard web-map tile spans
    Earth circumference / 2**z at the equator, shrunk by cos(latitude)
    on the ground, so tile ground area falls by 4x per zoom level and
    the tile count for a fixed area rises by 4x. Areas, latitude and
    average compressed tile sizes are stated assumptions for
    sensitivity, not a measurement of any real map pack: real packs
    vary hugely because dense urban tiles are far larger than empty
    rural ones, bounding boxes include water and neighbouring
    territory, and vector packs need not store every tile. The
    pyramid column multiplies the top zoom by 4/3, the exact sum of
    all lower zooms (1 + 1/4 + 1/16 + ...).

    What it shows: at an assumed 30 kB per tile, a Brazil-scale
    assumed area of 8,500,000 km2 is about 2.86 GB at zoom 12
    (3.81 GB with the pyramid) but about 45.68 GB at zoom 14
    (60.91 GB with the pyramid) -- a national street-level pack is
    not a phone download, and certainly not a crisis-time download.
    The same assumed tile size makes an assumed 100,000 km2 region
    about 0.54 GB at zoom 14 and an assumed 1,000 km2 city about
    86 MB at zoom 16. Offline maps therefore have to be tiered
    (national overview, regional mid-zoom, municipal/corridor
    high-zoom), pre-positioned before a crisis, and quoted with
    zoom, area, measured bytes and data date -- never as an
    unqualified "offline map of Brazil".
    """
    if any(zoom < 0 for zoom in zoom_levels):
        raise ValueError("zoom levels must be non-negative")
    if any(area <= 0 for area in areas_km2):
        raise ValueError("areas must be positive")
    if any(size <= 0 for size in assumed_tile_kb):
        raise ValueError("tile sizes must be positive")
    if not 0 <= latitude_degrees < 90:
        raise ValueError("latitude must be in [0, 90)")

    earth_circumference_km = 40_075.016686
    rows: list[dict[str, object]] = []
    for zoom in zoom_levels:
        tile_side_km = (
            earth_circumference_km
            / 2**zoom
            * math.cos(math.radians(latitude_degrees))
        )
        tile_area_km2 = tile_side_km**2
        for area_km2 in areas_km2:
            tiles = area_km2 / tile_area_km2
            for tile_kb in assumed_tile_kb:
                storage_gb = tiles * tile_kb / 1_000_000.0
                rows.append(
                    {
                        "scenario": (
                            f"zoom_{zoom}_area_{area_km2:.0f}_km2"
                            f"_tile_{tile_kb:g}_kb"
                        ),
                        "zoom": zoom,
                        "area_km2": area_km2,
                        "tile_side_km": round(tile_side_km, 3),
                        "tiles": round(tiles),
                        "assumed_tile_kb": tile_kb,
                        "storage_gb_top_zoom": round(storage_gb, 3),
                        "storage_gb_with_pyramid": round(
                            storage_gb * 4.0 / 3.0, 3
                        ),
                    }
                )
    return {"packs": rows}


def handset_battery_sensitivity(
    usable_battery_wh: float = 12.0,
    screen_on_power_w: float = 2.5,
    continuous_power_w: float = 0.4,
    fix_power_w: float = 0.4,
    fix_seconds: float = 5.0,
    idle_power_w: float = 0.02,
    fix_intervals_seconds: tuple[float, ...] = (10.0, 30.0, 60.0, 300.0),
) -> dict[str, object]:
    """Handset battery endurance by positioning mode in a crisis.

    Exact energy arithmetic: endurance hours = usable watt-hours /
    average watts. A duty-cycled mode averages an assumed fix burst
    (fix_power_w for fix_seconds) with assumed idle draw over the
    rest of the interval. Battery size and every power figure are
    stated assumptions for sensitivity, not measurements of any real
    handset: real draw varies with screen brightness, radio
    conditions, temperature, battery age and everything else the
    phone is doing, and the idle assumption dominates the
    duty-cycled rows.

    What it shows: at an assumed 12 Wh usable, screen-on navigation
    at an assumed 2.5 W lasts about 4.8 hours -- the screen, not
    the positioning, is the load -- screen-off continuous
    positioning at an assumed 0.4 W about 30 hours, and an assumed
    5-second fix every 60 seconds about 232 hours (about 9.7 days),
    falling to about 57 hours at a 10-second interval. An emergency
    mode that keeps the screen lit therefore dies the same day,
    while a screen-off, duty-cycled mode is measured in days; the
    interval is then a trade against dead-reckoning drift and
    position age, not a free saving. Battery claims must publish
    measured energy per fix and hours at a stated starting charge,
    per mode -- never an unqualified "low consumption".
    """
    if usable_battery_wh <= 0:
        raise ValueError("usable battery must be positive")
    if min(screen_on_power_w, continuous_power_w, fix_power_w) <= 0:
        raise ValueError("mode powers must be positive")
    if fix_seconds <= 0 or idle_power_w < 0:
        raise ValueError("fix seconds must be positive, idle non-negative")
    if any(interval <= fix_seconds for interval in fix_intervals_seconds):
        raise ValueError("fix intervals must exceed the fix duration")

    def row(scenario: str, average_power_w: float) -> dict[str, object]:
        hours = usable_battery_wh / average_power_w
        return {
            "scenario": scenario,
            "average_power_w": round(average_power_w, 4),
            "endurance_hours": round(hours, 1),
            "endurance_days": round(hours / 24.0, 2),
            "percent_per_hour": round(100.0 / hours, 2),
        }

    rows = [
        row("screen_on_navigation", screen_on_power_w),
        row("screen_off_continuous", continuous_power_w),
    ]
    for interval in fix_intervals_seconds:
        average = (
            fix_power_w * fix_seconds
            + idle_power_w * (interval - fix_seconds)
        ) / interval
        rows.append(row(f"duty_cycled_fix_every_{interval:g}_s", average))
    fix_energy_wh = fix_power_w * fix_seconds / 3600.0
    return {
        "modes": rows,
        "fix_energy_mwh": round(fix_energy_wh * 1000.0, 3),
        "fixes_per_charge": round(usable_battery_wh / fix_energy_wh),
    }


def assistance_data_staleness_sensitivity(
    drift_ppb_values: tuple[float, ...] = (0.1, 1.0, 10.0, 100.0),
    range_budgets_m: tuple[float, ...] = (10.0, 30.0),
    correction_ages_seconds: tuple[float, ...] = (1.0, 10.0, 60.0, 300.0),
    reference_drift_ppb: float = 10.0,
) -> dict[str, object]:
    """How old transmitter clock corrections may get before they
    spend the whole range-error budget.

    Assistance data carries each transmitter's clock correction;
    between refreshes the true clock drifts away from the broadcast
    value at the transmitter's residual drift rate, so the range
    error grows linearly with correction age: error = c * drift *
    age (1 ppb of drift is exactly 1 ns of clock error per second).
    Drift rates, budgets and ages are stated assumptions for
    sensitivity, not measurements of any real transmitter: real
    residuals depend on the oscillator class, steering loop and
    temperature, and a well-steered transmitter may sit far below
    the worst row.

    What it shows: a 10 m range budget is only about 33.4 ns, so at
    an assumed 10 ppb residual drift the correction may age only
    about 3.3 seconds before it alone spends the budget, and a
    one-minute-old correction is about 180 m of range error; even
    the 30 m budget (about 100 ns) allows only about 10 seconds at
    10 ppb. Only sub-ppb residuals tolerate minute-scale refresh.
    One honest softening: drift common to every transmitter is
    absorbed by the receiver clock-bias estimate and hurts the time
    output, not the position -- it is the differential drift
    between transmitters that spends the position budget, so the
    specification that matters is differential residual drift and
    correction age per transmitter, published together.
    """
    if any(drift <= 0 for drift in drift_ppb_values) or reference_drift_ppb <= 0:
        raise ValueError("drift rates must be positive")
    if any(budget <= 0 for budget in range_budgets_m):
        raise ValueError("range budgets must be positive")
    if any(age < 0 for age in correction_ages_seconds):
        raise ValueError("correction ages must be non-negative")

    max_age_rows = []
    for budget_m in range_budgets_m:
        budget_ns = budget_m / SPEED_OF_LIGHT_M_S * 1e9
        for drift_ppb in drift_ppb_values:
            max_age_rows.append({
                "range_budget_m": budget_m,
                "budget_ns": round(budget_ns, 2),
                "assumed_drift_ppb": drift_ppb,
                "max_correction_age_seconds": round(budget_ns / drift_ppb, 2),
            })
    age_rows = []
    for age in correction_ages_seconds:
        error_ns = reference_drift_ppb * age
        age_rows.append({
            "correction_age_seconds": age,
            "assumed_drift_ppb": reference_drift_ppb,
            "clock_error_ns": round(error_ns, 1),
            "range_error_m": round(error_ns * 1e-9 * SPEED_OF_LIGHT_M_S, 1),
        })
    return {"max_correction_age": max_age_rows, "error_by_age": age_rows}



def eloran_skywave_separation_sensitivity(
    distances_km: tuple[float, ...] = (100.0, 300.0, 500.0, 800.0, 1000.0, 1500.0),
    reflection_heights_km: tuple[float, ...] = (70.0, 90.0, 110.0),
    clean_windows_us: tuple[float, ...] = (30.0, 50.0, 100.0),
    reference_height_km: float = 90.0,
) -> dict[str, object]:
    """Groundwave/skywave arrival separation vs. distance (geometry).

    The useful eLoran signal is the groundwave; when an ionospheric
    reflection is present (the night-time concern), a skywave copy
    arrives later by the extra path length of the reflected route.
    Flat-earth single-hop geometry gives that extra path exactly:
    2*sqrt((d/2)^2 + h^2) - d, for ground distance d and assumed
    reflection height h. Heights, distances and clean-window widths
    are stated assumptions for sensitivity, not measurements: the
    real reflection height and skywave strength vary with time,
    season and solar conditions, Earth curvature is ignored, and
    this says nothing about how strong the skywave is -- only how
    much time separation geometry leaves the receiver to gate it
    out.

    What it shows: separation shrinks with distance, so the far
    edge of coverage is exactly where groundwave and skywave are
    hardest to tell apart. At an assumed 90 km reflection height
    the skywave trails by about 353 us at 100 km but only about
    54 us at 1,000 km and about 36 us at 1,500 km. Inverted: if a
    receiver design needs an assumed 50 us of clean groundwave
    before the skywave arrives, geometry alone caps the usable
    radius near 1,073 km at that height (about 646 km if the
    reflection sits at an assumed 70 km); an assumed 100 us window
    caps it near 525 km. A coverage circle drawn from daytime or
    groundwave-only range therefore overstates the night service
    area unless the receiver's gating window and the measured
    day/night difference per distance stratum are published.
    """
    if any(d <= 0 for d in distances_km):
        raise ValueError("distances must be positive")
    if any(h <= 0 for h in reflection_heights_km) or reference_height_km <= 0:
        raise ValueError("reflection heights must be positive")
    if any(w <= 0 for w in clean_windows_us):
        raise ValueError("clean windows must be positive")

    separation_rows = []
    for distance_km in distances_km:
        row: dict[str, object] = {"distance_km": distance_km}
        for height_km in reflection_heights_km:
            extra_km = 2.0 * ((distance_km / 2.0) ** 2 + height_km ** 2) ** 0.5 - distance_km
            row[f"delay_us_h{int(height_km)}"] = round(extra_km * 1000.0 / SPEED_OF_LIGHT_M_S * 1e6, 1)
        extra_ref_km = (
            2.0 * ((distance_km / 2.0) ** 2 + reference_height_km ** 2) ** 0.5 - distance_km
        )
        row["extra_path_km_reference"] = round(extra_ref_km, 2)
        separation_rows.append(row)

    # Invert the geometry: extra path e for a clean window w gives
    # max distance d = (4h^2 - e^2) / (2e).
    radius_rows = []
    for window_us in clean_windows_us:
        extra_km = window_us * 1e-6 * SPEED_OF_LIGHT_M_S / 1000.0
        row = {"assumed_clean_window_us": window_us}
        for height_km in reflection_heights_km:
            max_distance_km = (4.0 * height_km ** 2 - extra_km ** 2) / (2.0 * extra_km)
            row[f"max_radius_km_h{int(height_km)}"] = round(max_distance_km, 1)
        radius_rows.append(row)

    return {"separation_by_distance": separation_rows, "max_radius_by_window": radius_rows}


def eloran_groundwave_attenuation_sensitivity(
    attenuation_db_per_100km_values: tuple[float, ...] = (0.0, 1.0, 2.0, 3.0, 4.0),
    reference_distance_km: float = 100.0,
    assumed_margin_db: float = 40.0,
    target_radius_km: float = 1_000.0,
) -> dict[str, object]:
    """Usable eLoran radius vs. groundwave attenuation over land.

    The groundwave loses strength with distance twice over: geometric
    spreading (20*log10(d/d0) dB beyond a reference distance d0) and
    extra attenuation over the ground it travels, which depends on
    ground conductivity along the path -- sea water and wet lowland
    carry the signal far, dry or rocky ground eats it. This model
    adds an assumed linear attenuation term, alpha dB per 100 km
    beyond d0, and solves for the radius where total loss spends an
    assumed field-strength margin above the receiver threshold at
    d0. Margin, reference distance and alpha values are stated
    assumptions for sensitivity, not measurements of Brazilian soil:
    real attenuation is not linear in distance, varies with season
    and moisture, and must be measured path by path before any
    radius is promised.

    What it shows: attenuation, not spreading, sets the radius. With
    an assumed 40 dB margin at 100 km, spreading alone (alpha = 0)
    would reach about 10,000 km -- a bound, not a coverage claim --
    while an assumed 1 dB/100 km caps the radius near 1,660 km,
    2 dB/100 km near 1,070 km, 3 dB/100 km near 823 km and
    4 dB/100 km near 683 km. Fed into the triple-coverage station
    lower bound, that is roughly 4, 10, 17 or 25 stations: the
    station count roughly doubles between the 2 and 4 dB/100 km
    assumptions, so a national station count quoted before Brazilian
    path attenuation is measured is a guess wearing a uniform.
    Buying the radius back with transmitter power is not a way out:
    holding an assumed 1,000 km target against 2 dB/100 km of extra
    attenuation needs about 63x the power of the spreading-only
    case, and about 501x at 3 dB/100 km. The plan therefore
    publishes usable radius per path class (coast, wet lowland, dry
    interior, rocky shield), measures field strength along
    representative Brazilian paths per season in the pilot, and only
    then fixes station count and spacing.
    """
    if any(alpha < 0 for alpha in attenuation_db_per_100km_values):
        raise ValueError("attenuation values must be non-negative")
    if reference_distance_km <= 0 or target_radius_km <= reference_distance_km:
        raise ValueError("distances must be positive and target beyond reference")
    if assumed_margin_db <= 0:
        raise ValueError("margin must be positive")

    def loss_db(distance_km: float, alpha: float) -> float:
        return (
            20.0 * math.log10(distance_km / reference_distance_km)
            + alpha * (distance_km - reference_distance_km) / 100.0
        )

    rows = []
    for alpha in attenuation_db_per_100km_values:
        low, high = reference_distance_km, 1_000_000.0
        for _ in range(200):
            mid = (low + high) / 2.0
            if loss_db(mid, alpha) < assumed_margin_db:
                low = mid
            else:
                high = mid
        max_radius_km = low
        extra_loss_db = loss_db(target_radius_km, alpha) - loss_db(target_radius_km, 0.0)
        rows.append({
            "assumed_attenuation_db_per_100km": alpha,
            "max_radius_km": round(max_radius_km, 1),
            "station_lower_bound_triple_coverage": round(
                estimate_eloran_stations(effective_radius_km=max_radius_km), 2
            ),
            "extra_loss_db_at_target_radius": round(extra_loss_db, 1),
            "power_multiplier_to_hold_target_radius": round(
                10.0 ** (extra_loss_db / 10.0), 1
            ),
        })
    return {
        "reference_distance_km": reference_distance_km,
        "assumed_margin_db": assumed_margin_db,
        "target_radius_km": target_radius_km,
        "radius_by_attenuation": rows,
    }


def positioning_bandwidth_sensitivity(
    bandwidths_mhz: tuple[float, ...] = (1.4, 5.0, 10.0, 20.0, 50.0, 100.0),
    snr_db_values: tuple[float, ...] = (-10.0, 0.0, 10.0, 20.0),
    range_targets_m: tuple[float, ...] = (30.0, 10.0, 3.0),
) -> dict[str, object]:
    """Thermal-noise timing floor vs. positioning-signal bandwidth.

    For a flat occupied spectrum of width B, the RMS bandwidth is
    B/sqrt(12) and the Cramer-Rao bound on one-way range from delay
    estimation is c / (2*pi*B_rms*sqrt(2*SNR)), with SNR the
    post-correlation signal-to-noise ratio. Bandwidths and SNR
    values are stated assumptions for sensitivity, not measurements
    of any operator, band or handset: real spectra are not flat,
    real estimators do not reach the bound, and multipath/NLOS bias
    -- covered separately in this plan -- sits on top of this floor
    and usually dominates it. The bound is a floor, never a promised
    accuracy. A second, cruder scale matters too: echoes closer
    together than about c/B in path length cannot be separated at
    all, however high the SNR, so they merge into bias.

    What it shows: thermal noise is not the binding constraint for
    wideband signals -- at an assumed 20 MHz and 0 dB the floor is
    about 5.8 m, and at 100 MHz about 1.2 m -- but narrowband
    signals at low SNR cannot time their way to metres: an assumed
    1.4 MHz at -10 dB floors near 264 m, and even at 0 dB near
    83 m. Inverted, a 10 m thermal floor needs about 11.7 MHz of
    occupied bandwidth at an assumed 0 dB (about 3.7 MHz at 10 dB),
    and a 3 m floor about 39 MHz at 0 dB. Echo separation tells the
    same story from the multipath side: c/B is about 214 m at
    1.4 MHz and about 15 m at 20 MHz, so reflections arriving
    within that path difference are inseparable bias, not noise
    averaging can remove. The plan therefore specifies, per stratum,
    the occupied positioning bandwidth and the post-correlation SNR
    actually delivered -- "5G" or "4G" alone names neither -- and
    treats any metre-level claim from a narrowband, low-SNR signal
    as disproved by arithmetic before the pilot starts.
    """
    if any(b <= 0 for b in bandwidths_mhz):
        raise ValueError("bandwidths must be positive")
    if any(t <= 0 for t in range_targets_m):
        raise ValueError("range targets must be positive")

    rows = []
    for bandwidth_mhz in bandwidths_mhz:
        rms_bandwidth_hz = bandwidth_mhz * 1e6 / math.sqrt(12.0)
        row: dict[str, object] = {
            "assumed_bandwidth_mhz": bandwidth_mhz,
            "echo_separation_scale_m": round(
                SPEED_OF_LIGHT_M_S / (bandwidth_mhz * 1e6), 2
            ),
        }
        for snr_db in snr_db_values:
            snr = 10.0 ** (snr_db / 10.0)
            sigma_m = SPEED_OF_LIGHT_M_S / (
                2.0 * math.pi * rms_bandwidth_hz * math.sqrt(2.0 * snr)
            )
            row[f"crlb_range_sigma_m_snr{int(snr_db)}db"] = round(sigma_m, 2)
        rows.append(row)

    required = []
    for target_m in range_targets_m:
        row = {"range_floor_target_m": target_m}
        for snr_db in (0.0, 10.0):
            snr = 10.0 ** (snr_db / 10.0)
            rms_needed_hz = SPEED_OF_LIGHT_M_S / (
                2.0 * math.pi * target_m * math.sqrt(2.0 * snr)
            )
            row[f"required_bandwidth_mhz_snr{int(snr_db)}db"] = round(
                rms_needed_hz * math.sqrt(12.0) / 1e6, 2
            )
        required.append(row)

    return {"floor_by_bandwidth": rows, "required_bandwidth": required}



def jamming_denial_radius_sensitivity(
    assumed_reference_denial_radius_m: float = 10_000.0,
    signal_margin_db_values: tuple[float, ...] = (0.0, 20.0, 40.0, 60.0),
    path_loss_exponents: tuple[float, ...] = (2.0, 3.0, 4.0),
    assumed_reference_jammer_power_w: float = 1.0,
    target_radii_m: tuple[float, ...] = (100.0, 1_000.0, 10_000.0),
) -> dict[str, object]:
    """Local-jamming denial radius vs. desired-signal margin.

    Exact scaling arithmetic, not a propagation measurement. Start
    from an assumed scenario: a jammer of assumed reference power
    denies service out to an assumed reference radius against a
    weak reference signal. If the desired terrestrial signal arrives
    at the receiver stronger by an assumed margin of M dB, the same
    jammer must come closer by a factor 10**(-M/(10*n)) to deliver
    the same jammer-to-signal ratio, where n is the assumed
    path-loss exponent (2 = free space; larger values stand for
    obstructed urban paths, where the jammer also fades faster).
    Restoring the original radius instead takes 10**(M/10) times
    the jammer power, independent of n. Margins, exponents, the
    reference radius and the reference power are stated assumptions
    for sensitivity, not measurements of any band, transmitter or
    receiver: real denial also depends on waveform, processing
    gain, antennas and terrain, and a jammer close enough beats
    any layer.

    What it shows: a stronger terrestrial signal shrinks the
    deniable area, it does not abolish denial. Against the assumed
    10 km reference radius, an assumed +40 dB margin cuts the
    denial radius to about 100 m at exponent 2 (about 464 m at
    exponent 3, about 1 km at exponent 4), and the denied area at
    exponent 2 falls from about 314 km2 to about 0.03 km2;
    restoring the 10 km radius takes 10,000x the jammer power.
    An assumed +60 dB margin cuts the exponent-2 radius to about
    10 m. Inverted, denying an assumed 1 km radius takes an assumed
    0.01 W against the weak reference but about 100 W against a
    +40 dB signal and about 10 kW against +60 dB, under the same
    assumed reference. The plan therefore publishes, per layer and
    stratum, the measured desired-signal margin and denial-radius
    scenarios with the exponent stated, plus interference
    detection/localisation and a degraded mode -- "terrestrial"
    must never be read as "immune", and a local jammer remains a
    local, findable event rather than a regional outage.
    """
    if assumed_reference_denial_radius_m <= 0:
        raise ValueError("reference denial radius must be positive")
    if any(m < 0 for m in signal_margin_db_values):
        raise ValueError("signal margins must be non-negative")
    if any(n <= 0 for n in path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    if assumed_reference_jammer_power_w <= 0:
        raise ValueError("reference jammer power must be positive")
    if any(r <= 0 for r in target_radii_m):
        raise ValueError("target radii must be positive")

    rows = []
    for margin_db in signal_margin_db_values:
        row: dict[str, object] = {
            "assumed_signal_margin_db": margin_db,
            "jammer_power_multiplier_to_restore_radius": round(
                10.0 ** (margin_db / 10.0), 2
            ),
        }
        for exponent in path_loss_exponents:
            radius_m = assumed_reference_denial_radius_m * 10.0 ** (
                -margin_db / (10.0 * exponent)
            )
            row[f"denial_radius_m_exponent{int(exponent)}"] = round(radius_m, 2)
            if exponent == 2.0:
                row["denied_area_km2_exponent2"] = round(
                    math.pi * (radius_m / 1000.0) ** 2, 4
                )
        rows.append(row)

    required = []
    for target_m in target_radii_m:
        row = {"target_denial_radius_m": target_m}
        for margin_db in (0.0, 40.0, 60.0):
            power_w = (
                assumed_reference_jammer_power_w
                * (target_m / assumed_reference_denial_radius_m) ** 2
                * 10.0 ** (margin_db / 10.0)
            )
            row[f"required_jammer_power_w_margin{int(margin_db)}db"] = round(
                power_w, 4
            )
        required.append(row)

    return {"denial_radius_by_margin": rows, "required_jammer_power": required}


def two_way_time_transfer_asymmetry_sensitivity(
    assumed_refractive_index: float = 1.47,
    fiber_asymmetry_m_values: tuple[float, ...] = (0.0, 1.0, 10.0, 100.0, 1000.0),
    equipment_asymmetry_ns_values: tuple[float, ...] = (0.0, 20.0, 100.0, 200.0, 1000.0),
    range_budgets_m: tuple[float, ...] = (3.0, 10.0, 30.0),
    assumed_thermal_delay_ps_per_km_k: float = 40.0,
    thermal_routes_km_k: tuple[tuple[float, float], ...] = (
        (10.0, 1.0), (100.0, 1.0), (100.0, 10.0), (1000.0, 1.0), (1000.0, 10.0)
    ),
) -> dict[str, object]:
    """Clock error from asymmetry in two-way time transfer (exact).

    Two-way transfer cancels the common path delay only if forward and
    reverse delays are equal: half their difference lands directly in
    the estimated clock offset. Refractive index, asymmetry lengths,
    equipment delays and the thermal coefficient are stated assumptions
    for sensitivity, not measurements of any fiber route or equipment.
    Same-fiber bidirectional links share most thermal delay; separate
    fibers/routes need not.
    """
    if assumed_refractive_index < 1.0:
        raise ValueError("refractive index must be at least 1")
    if any(v < 0 for v in fiber_asymmetry_m_values):
        raise ValueError("fiber asymmetries must be non-negative")
    if any(v < 0 for v in equipment_asymmetry_ns_values):
        raise ValueError("equipment asymmetries must be non-negative")
    if any(v <= 0 for v in range_budgets_m):
        raise ValueError("range budgets must be positive")
    if assumed_thermal_delay_ps_per_km_k < 0:
        raise ValueError("thermal coefficient must be non-negative")
    if any(km <= 0 or dk < 0 for km, dk in thermal_routes_km_k):
        raise ValueError("thermal routes need positive length, non-negative delta-T")

    def row(asymmetry_ns: float) -> dict[str, float]:
        error_ns = asymmetry_ns / 2.0
        return {
            "clock_error_ns": round(error_ns, 2),
            "range_equivalent_m": round(error_ns * 1e-9 * SPEED_OF_LIGHT_M_S, 2),
        }

    fiber_rows = []
    for length_m in fiber_asymmetry_m_values:
        asym_ns = assumed_refractive_index * length_m / SPEED_OF_LIGHT_M_S * 1e9
        fiber_rows.append({
            "assumed_fiber_asymmetry_m": length_m,
            "delay_asymmetry_ns": round(asym_ns, 2),
            **row(asym_ns),
        })
    equipment_rows = []
    for asym_ns in equipment_asymmetry_ns_values:
        equipment_rows.append({
            "assumed_equipment_asymmetry_ns": asym_ns,
            **row(asym_ns),
        })
    budget_rows = []
    for budget_m in range_budgets_m:
        budget_rows.append({
            "range_budget_m": budget_m,
            "time_budget_ns": round(budget_m / SPEED_OF_LIGHT_M_S * 1e9, 2),
            "max_fiber_asymmetry_m": round(2.0 * budget_m / assumed_refractive_index, 2),
            "max_equipment_asymmetry_ns": round(
                2.0 * budget_m / SPEED_OF_LIGHT_M_S * 1e9, 2),
        })
    thermal_rows = []
    for route_km, delta_k in thermal_routes_km_k:
        asym_ns = assumed_thermal_delay_ps_per_km_k * 1e-3 * route_km * delta_k
        thermal_rows.append({
            "assumed_route_km": route_km,
            "assumed_differential_temperature_k": delta_k,
            "delay_asymmetry_ns": round(asym_ns, 2),
            **row(asym_ns),
        })
    return {
        "fiber_asymmetry": fiber_rows,
        "equipment_asymmetry": equipment_rows,
        "asymmetry_budgets": budget_rows,
        "separate_fiber_thermal": thermal_rows,
    }


def receiver_dynamic_range_sensitivity(
    distance_ratios: tuple[float, ...] = (10.0, 30.0, 100.0, 300.0, 1000.0),
    path_loss_exponents: tuple[float, ...] = (2.0, 3.0, 3.5, 4.0),
    dynamic_range_budgets_db: tuple[float, ...] = (40.0, 60.0, 80.0),
    assumed_near_far_db: float = 70.0,
    assumed_suppression_db_values: tuple[float, ...] = (20.0, 30.0, 40.0, 50.0, 60.0),
) -> dict[str, object]:
    """Near-far dynamic range a receiver must span (exact scaling).

    A fix needs several transmitters at once, but the nearest can be
    orders of magnitude closer than the farthest still needed for
    geometry/redundancy. With equal transmit power and an assumed
    path-loss exponent n, the received-power spread is
    10*n*log10(far/near) dB. That spread must fit the receiver chain
    (gain control, converter effective bits at ~6.02 dB/bit) and any
    code/time separation between transmitters: residual interference
    from the near transmitter is the spread minus the assumed
    suppression. Ratios, exponents, budgets and suppression are stated
    assumptions for sensitivity, not measurements of any handset,
    transmitter or band; real spreads also depend on transmit power
    differences, antennas, shadowing and muting/power-control design.
    """
    if any(r < 1 for r in distance_ratios):
        raise ValueError("distance ratios must be at least 1")
    if any(n <= 0 for n in path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    if any(b <= 0 for b in dynamic_range_budgets_db):
        raise ValueError("dynamic-range budgets must be positive")
    if assumed_near_far_db < 0:
        raise ValueError("assumed near-far spread must be non-negative")
    if any(v < 0 for v in assumed_suppression_db_values):
        raise ValueError("suppression values must be non-negative")

    import math as _math
    spread_rows = []
    for ratio in distance_ratios:
        row = {"assumed_far_near_distance_ratio": ratio}
        for n in path_loss_exponents:
            spread_db = 10.0 * n * _math.log10(ratio)
            row[f"spread_db_exponent_{n}"] = round(spread_db, 2)
            row[f"converter_bits_exponent_{n}"] = _math.ceil(
                (spread_db - 1.76) / 6.02) if spread_db > 1.76 else 1
        spread_rows.append(row)
    budget_rows = []
    for budget_db in dynamic_range_budgets_db:
        row = {"dynamic_range_budget_db": budget_db,
               "converter_bits_for_budget": _math.ceil((budget_db - 1.76) / 6.02)}
        for n in path_loss_exponents:
            row[f"max_distance_ratio_exponent_{n}"] = round(
                10.0 ** (budget_db / (10.0 * n)), 2)
        budget_rows.append(row)
    suppression_rows = []
    for suppression_db in assumed_suppression_db_values:
        suppression_rows.append({
            "assumed_near_far_db": assumed_near_far_db,
            "assumed_suppression_db": suppression_db,
            "residual_interference_above_far_signal_db": round(
                assumed_near_far_db - suppression_db, 2),
        })
    return {
        "power_spread_by_distance_ratio": spread_rows,
        "max_ratio_by_dynamic_range_budget": budget_rows,
        "residual_interference_by_suppression": suppression_rows,
    }



def indoor_penetration_sensitivity(
    penetration_loss_db_values: tuple[float, ...] = (0.0, 10.0, 20.0, 30.0, 40.0),
    path_loss_exponents: tuple[float, ...] = (2.0, 3.0, 3.5, 4.0),
    assumed_outdoor_usable_radius_m: float = 1_000.0,
    assumed_outdoor_mean_usable_transmitters: float = 10.0,
    assumed_outdoor_fix_time_s: float = 0.1,
) -> dict[str, object]:
    """What building penetration loss does to an outdoor layer (exact).

    An extra penetration loss L (dB) on every path shrinks the usable
    radius by 10^(-L/(10*n)) at assumed path-loss exponent n, and the
    covered area -- hence the mean number of usable transmitters at
    uniform density -- by the square of that factor. The chance of
    still having the four-transmitter 2D minimum uses a Poisson count
    at that reduced mean (uniform, independent placement; real sites
    cluster, so this is a sensitivity bound, not a survey). Buying the
    loss back costs 10^(L/10) in transmit power, or the same factor in
    averaging/integration time at fixed power. Losses, exponents,
    radius, mean count and fix time are stated assumptions, not
    measurements of any building, band or handset; real penetration
    varies with material, floor, frequency and openings, and the
    surviving paths are usually the reflected (NLOS) ones.
    """
    if any(v < 0 for v in penetration_loss_db_values):
        raise ValueError("penetration losses must be non-negative")
    if any(n <= 0 for n in path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    if assumed_outdoor_usable_radius_m <= 0:
        raise ValueError("outdoor usable radius must be positive")
    if assumed_outdoor_mean_usable_transmitters <= 0:
        raise ValueError("outdoor mean usable transmitters must be positive")
    if assumed_outdoor_fix_time_s <= 0:
        raise ValueError("outdoor fix time must be positive")

    import math as _math

    rows = []
    for loss_db in penetration_loss_db_values:
        row: dict[str, object] = {"assumed_penetration_loss_db": loss_db}
        for n in path_loss_exponents:
            radius_factor = 10.0 ** (-loss_db / (10.0 * n))
            area_factor = radius_factor ** 2
            mean_usable = assumed_outdoor_mean_usable_transmitters * area_factor
            prob_at_least_four = 1.0 - sum(
                _math.exp(-mean_usable) * mean_usable ** k / _math.factorial(k)
                for k in range(4)
            )
            row[f"radius_factor_exponent_{n}"] = round(radius_factor, 4)
            row[f"usable_radius_m_exponent_{n}"] = round(
                assumed_outdoor_usable_radius_m * radius_factor, 1)
            row[f"area_factor_exponent_{n}"] = round(area_factor, 4)
            row[f"mean_usable_transmitters_exponent_{n}"] = round(mean_usable, 3)
            row[f"prob_at_least_four_usable_exponent_{n}"] = round(
                prob_at_least_four, 4)
        compensation_factor = 10.0 ** (loss_db / 10.0)
        row["compensation_power_factor"] = round(compensation_factor, 1)
        row["integration_time_s_at_fixed_power"] = round(
            assumed_outdoor_fix_time_s * compensation_factor, 2)
        rows.append(row)
    return {"by_penetration_loss": rows}


def timestamp_quantization_sensitivity(
    quantization_steps_ns: tuple[float, ...] = (1.0, 10.0, 33.0, 100.0, 1000.0),
    sigma_allocations_m: tuple[float, ...] = (1.0, 3.0, 10.0),
    assumed_averaging_counts: tuple[int, ...] = (1, 10, 100),
) -> dict[str, object]:
    """Range error floor from finite timestamp granularity.

    Exact uniform-quantization arithmetic, not a measurement of any
    handset, transmitter or clock. A timestamp recorded in steps of q
    carries a uniform error on [-q/2, q/2] with sigma q/sqrt(12); in a
    one-way pseudorange that is c*q/sqrt(12) metres of range sigma
    before any radio noise, multipath or synchronisation error, with a
    peak of c*q/2. A two-way (round-trip) range differences two such
    timestamps and halves, giving c*q/sqrt(24). Averaging N readings
    divides sigma by sqrt(N) only if the quantization phases are
    independent; a clock phase-locked to the measurement epoch repeats
    the same rounding every time and averaging buys nothing, so the
    averaged rows are an independence assumption, not a promise.
    Steps and allocations are stated assumptions: real interfaces must
    declare their actual timestamp step, where in the chain the stamp
    is taken, and whether sub-step interpolation is applied.
    """
    if any(q <= 0 for q in quantization_steps_ns):
        raise ValueError("quantization steps must be positive")
    if any(a <= 0 for a in sigma_allocations_m):
        raise ValueError("sigma allocations must be positive")
    if any(n < 1 for n in assumed_averaging_counts):
        raise ValueError("averaging counts must be at least 1")

    import math as _math

    c = 299_792_458.0
    rows = []
    for step_ns in quantization_steps_ns:
        step_s = step_ns * 1e-9
        one_way_sigma_m = c * step_s / _math.sqrt(12.0)
        row: dict[str, object] = {
            "assumed_quantization_step_ns": step_ns,
            "one_way_range_sigma_m": round(one_way_sigma_m, 3),
            "one_way_range_peak_m": round(c * step_s / 2.0, 2),
            "two_way_range_sigma_m": round(c * step_s / _math.sqrt(24.0), 3),
        }
        for n in assumed_averaging_counts:
            row[f"one_way_sigma_m_averaged_{n}_independent"] = round(
                one_way_sigma_m / _math.sqrt(n), 3)
        rows.append(row)
    budget_rows = []
    for allocation_m in sigma_allocations_m:
        budget_rows.append({
            "sigma_allocation_m": allocation_m,
            "max_one_way_step_ns": round(
                allocation_m * _math.sqrt(12.0) / c * 1e9, 2),
            "max_two_way_step_ns": round(
                allocation_m * _math.sqrt(24.0) / c * 1e9, 2),
        })
    return {"by_quantization_step": rows, "step_budget_by_allocation": budget_rows}


def air_refractivity_sensitivity(
    assumed_refractivity_ppm: float = 300.0,
    assumed_ranges_km: tuple[float, ...] = (1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0),
    assumed_residual_ppm: tuple[float, ...] = (5.0, 10.0, 30.0, 50.0),
    range_budgets_m: tuple[float, ...] = (1.0, 3.0, 10.0),
    assumed_pressure_hpa: float = 1013.0,
    assumed_temperature_k: float = 288.0,
) -> dict[str, object]:
    """Range bias from air refractivity: the signal travels slower than c.

    Exact scaling arithmetic, not a measurement of any path or climate.
    Air has refractive index n = 1 + N*1e-6 with N of a few hundred
    (stated assumption, default 300); a range computed with vacuum c is
    too long by N*1e-6 * range, i.e. about 0.3 m per kilometre at the
    assumed N. Correcting with a standard/assumed N leaves the residual
    delta-N times range. The dry-air term N_dry = 77.6*P/T (P in hPa,
    T in K) gives the weather sensitivity of the assumed state; the
    humidity term is additional and is not modelled here. These are
    per-range biases before the estimator: a part common to all ranges
    can be absorbed by a receiver clock-bias term, so what reaches the
    position is chiefly the differential part across transmitters at
    different ranges and through different air. Two-way ranging does
    not cancel it: both directions slow by the same fraction.
    """
    if assumed_refractivity_ppm < 0:
        raise ValueError("refractivity must be non-negative")
    if any(r <= 0 for r in assumed_ranges_km):
        raise ValueError("ranges must be positive")
    if any(d < 0 for d in assumed_residual_ppm):
        raise ValueError("residual refractivity must be non-negative")
    if any(b <= 0 for b in range_budgets_m):
        raise ValueError("range budgets must be positive")
    if assumed_pressure_hpa <= 0 or assumed_temperature_k <= 0:
        raise ValueError("pressure and temperature must be positive")

    rows = []
    for range_km in assumed_ranges_km:
        row: dict[str, object] = {
            "assumed_range_km": range_km,
            "uncorrected_bias_m": round(
                assumed_refractivity_ppm * 1e-6 * range_km * 1000.0, 3),
        }
        for delta in assumed_residual_ppm:
            row[f"residual_bias_m_delta_{delta:g}_ppm"] = round(
                delta * 1e-6 * range_km * 1000.0, 3)
        rows.append(row)
    budget_rows = []
    for budget_m in range_budgets_m:
        row = {
            "range_budget_m": budget_m,
            "max_range_km_uncorrected": round(
                budget_m / (assumed_refractivity_ppm * 1e-6) / 1000.0, 2)
            if assumed_refractivity_ppm else None,
        }
        for delta in assumed_residual_ppm:
            row[f"max_range_km_delta_{delta:g}_ppm"] = round(
                budget_m / (delta * 1e-6) / 1000.0, 2) if delta else None
        budget_rows.append(row)
    n_dry = 77.6 * assumed_pressure_hpa / assumed_temperature_k
    weather = {
        "assumed_pressure_hpa": assumed_pressure_hpa,
        "assumed_temperature_k": assumed_temperature_k,
        "dry_refractivity_ppm": round(n_dry, 2),
        "dN_dP_ppm_per_hpa": round(77.6 / assumed_temperature_k, 4),
        "dN_dT_ppm_per_k": round(
            -77.6 * assumed_pressure_hpa / assumed_temperature_k ** 2, 4),
        "delta_ppm_for_plus_10_hpa": round(10 * 77.6 / assumed_temperature_k, 2),
        "delta_ppm_for_plus_10_k": round(
            -10 * 77.6 * assumed_pressure_hpa / assumed_temperature_k ** 2, 2),
    }
    return {"by_range": rows, "max_range_by_budget": budget_rows,
            "weather_sensitivity": weather}


def earth_rotation_sagnac_sensitivity(
    assumed_latitude_deg: float = -15.0,
    assumed_ranges_km: tuple[float, ...] = (1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 2000.0),
    assumed_latitudes_deg: tuple[float, ...] = (0.0, -5.0, -15.0, -25.0, -33.0),
    range_budgets_m: tuple[float, ...] = (0.1, 0.3, 1.0, 3.0),
) -> dict[str, object]:
    """Earth-rotation (Sagnac) term in one-way pseudoranges.

    Exact first-order arithmetic, not a measurement. Transmitter and
    receiver both rotate with the Earth, but the signal needs range/c
    seconds in flight and the endpoints move during that time: a solver
    that uses transmitter and receiver coordinates at the same epoch
    (instead of emission vs reception epoch in a rotating frame) misses
    a term of order v_rot * range / c, where v_rot is the surface
    rotation speed at the latitude (omega * R_eq * cos(latitude), about
    465 m/s at the equator). Only the east-west component of the path
    projects at first order, so the table is the maximum (pure
    east-west path); a north-south path has about zero first-order term,
    and paths from opposite directions carry opposite signs, so the
    differential across transmitters can reach twice the single-path
    value while any common part hides in the receiver clock bias.
    Brazil's low latitudes sit near the maximum of the cosine. The term
    is millimetres on dense-mobile ranges and only reaches metres on
    the long ranges of the low-frequency layer and in nanosecond-level
    timing, which is exactly where it must be declared rather than
    discovered.
    """
    if not -90.0 <= assumed_latitude_deg <= 90.0:
        raise ValueError("latitude must be within [-90, 90]")
    if any(not -90.0 <= lat <= 90.0 for lat in assumed_latitudes_deg):
        raise ValueError("latitudes must be within [-90, 90]")
    if any(r <= 0 for r in assumed_ranges_km):
        raise ValueError("ranges must be positive")
    if any(b <= 0 for b in range_budgets_m):
        raise ValueError("range budgets must be positive")

    omega_rad_s = 7.2921159e-5
    equatorial_radius_m = 6_378_137.0

    def surface_speed_m_s(latitude_deg: float) -> float:
        return omega_rad_s * equatorial_radius_m * math.cos(
            math.radians(latitude_deg))

    v = surface_speed_m_s(assumed_latitude_deg)
    rows = []
    for range_km in assumed_ranges_km:
        displacement_m = v * range_km * 1000.0 / SPEED_OF_LIGHT_M_S
        rows.append({
            "assumed_range_km": range_km,
            "max_sagnac_range_term_m": round(displacement_m, 4),
            "time_equivalent_ns": round(
                displacement_m / SPEED_OF_LIGHT_M_S * 1e9, 3),
            "propagation_time_ms": round(
                range_km * 1000.0 / SPEED_OF_LIGHT_M_S * 1000.0, 4),
        })
    latitude_rows = []
    for latitude_deg in assumed_latitudes_deg:
        speed = surface_speed_m_s(latitude_deg)
        latitude_rows.append({
            "assumed_latitude_deg": latitude_deg,
            "surface_rotation_speed_m_s": round(speed, 2),
            "max_term_at_1000_km_m": round(
                speed * 1_000_000.0 / SPEED_OF_LIGHT_M_S, 3),
        })
    budget_rows = [{
        "range_budget_m": budget_m,
        "max_range_km_uncorrected_east_west": round(
            budget_m * SPEED_OF_LIGHT_M_S / v / 1000.0, 2) if v else None,
    } for budget_m in range_budgets_m]
    return {
        "assumed_latitude_deg": assumed_latitude_deg,
        "surface_rotation_speed_m_s": round(v, 2),
        "by_range": rows,
        "by_latitude": latitude_rows,
        "max_range_by_budget": budget_rows,
        "opposite_direction_differential_at_1000_km_m": round(
            2.0 * v * 1_000_000.0 / SPEED_OF_LIGHT_M_S, 3),
    }



def earth_curvature_sensitivity(
    assumed_earth_radius_km: float = 6371.0,
    assumed_surface_distances_km: tuple[float, ...] = (
        1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 2000.0),
    range_budgets_m: tuple[float, ...] = (0.1, 1.0, 10.0),
) -> dict[str, object]:
    """Earth curvature: surface arc vs straight chord vs tangent plane.

    Exact spherical geometry, not a measurement. A line-of-sight radio
    range is the straight chord between endpoints, while a groundwave
    delay follows (approximately) the surface arc, and a flat local
    tangent-plane solver places a distant transmitter at the receiver's
    height instead of below the tangent plane. The three lengths agree
    to millimetres on dense-mobile ranges and diverge by metres to
    kilometres on long ranges: arc minus chord grows with distance
    cubed (about 1.03 m at an assumed 100 km, about 1,026 m at an
    assumed 1,000 km), and the tangent-plane drop grows with distance
    squared (about 7.85 m already at an assumed 10 km, about 785 m at
    100 km), which also sets the depression angle of a distant
    transmitter below the local horizontal. Mixing conventions -- arc
    distances in a chord solver, chord ranges for a groundwave, or a
    flat plane beyond a few kilometres -- is therefore a range-model
    error with a known sign and size, not noise. Ellipticity, terrain
    and antenna heights are ignored; the assumed spherical radius is a
    stated sensitivity input.
    """
    if assumed_earth_radius_km <= 0:
        raise ValueError("earth radius must be positive")
    if any(d <= 0 for d in assumed_surface_distances_km):
        raise ValueError("surface distances must be positive")
    if any(b <= 0 for b in range_budgets_m):
        raise ValueError("range budgets must be positive")

    radius_m = assumed_earth_radius_km * 1000.0

    def arc_minus_chord_m(distance_m: float) -> float:
        return distance_m - 2.0 * radius_m * math.sin(
            distance_m / (2.0 * radius_m))

    rows = []
    for distance_km in assumed_surface_distances_km:
        distance_m = distance_km * 1000.0
        rows.append({
            "assumed_surface_distance_km": distance_km,
            "arc_minus_chord_m": round(arc_minus_chord_m(distance_m), 4),
            "tangent_plane_drop_m": round(
                radius_m * (1.0 - math.cos(distance_m / radius_m)), 2),
            "depression_angle_deg": round(
                math.degrees(distance_m / (2.0 * radius_m)), 4),
        })
    budget_rows = []
    for budget_m in range_budgets_m:
        # Exact inversion by bisection: arc-minus-chord is monotonic.
        low_m, high_m = 0.0, 3_000_000.0
        for _ in range(80):
            mid_m = (low_m + high_m) / 2.0
            if arc_minus_chord_m(mid_m) < budget_m:
                low_m = mid_m
            else:
                high_m = mid_m
        budget_rows.append({
            "range_budget_m": budget_m,
            "max_surface_distance_km_arc_chord": round(low_m / 1000.0, 2),
            "max_surface_distance_km_tangent_drop": round(
                radius_m * math.acos(1.0 - budget_m / radius_m) / 1000.0, 2),
        })
    return {
        "assumed_earth_radius_km": assumed_earth_radius_km,
        "by_surface_distance": rows,
        "max_distance_by_budget": budget_rows,
    }


def fresnel_clearance_sensitivity(
    assumed_frequencies_mhz: tuple[float, ...] = (700.0, 900.0, 1800.0, 3500.0),
    assumed_distances_km: tuple[float, ...] = (1.0, 3.0, 10.0, 20.0),
    assumed_clearance_fraction: float = 0.6,
    assumed_receiver_height_m: float = 1.5,
    assumed_obstacle_height_m: float = 0.0,
    assumed_refraction_k: float = 4.0 / 3.0,
    assumed_earth_radius_km: float = 6371.0,
) -> dict[str, object]:
    """First-Fresnel-zone clearance: geometric line of sight is not enough.

    Exact midpoint geometry, not a measurement. The first Fresnel radius
    at the midpoint of a path of length D and wavelength lambda is
    0.5*sqrt(lambda*D), so it grows with the square root of distance
    and shrinks only with the square root of frequency: at an assumed
    900 MHz and 10 km it is about 28.9 m, wider than the midpoint
    height of the straight line from an assumed 30 m tower to a
    receiver at 1.5 m. Keeping an assumed clearance fraction (0.6 here,
    a design criterion the pilot must validate, not a physical law) of
    that radius free of ground, vegetation and buildings, plus the
    Earth bulge at the midpoint under the assumed refraction factor,
    sets a required tower height for each frequency/distance pair --
    about 36 m at 900 MHz/10 km and about 59 m at 900 MHz/20 km over
    flat, obstacle-free ground, before any tree or building is added.
    Lower frequencies reach farther but need more clearance height;
    higher frequencies need less clearance but are not assumed here to
    propagate as far. Frequencies, distances, heights, clearance
    fraction and refraction are stated sensitivity assumptions; real
    usable range needs measured path profiles per terrain class.
    """
    if any(f <= 0 for f in assumed_frequencies_mhz):
        raise ValueError("frequencies must be positive")
    if any(d <= 0 for d in assumed_distances_km):
        raise ValueError("distances must be positive")
    if not 0 < assumed_clearance_fraction <= 1:
        raise ValueError("clearance fraction must be in (0, 1]")
    if assumed_receiver_height_m < 0 or assumed_obstacle_height_m < 0:
        raise ValueError("heights must be non-negative")
    if assumed_refraction_k <= 0 or assumed_earth_radius_km <= 0:
        raise ValueError("refraction factor and Earth radius must be positive")

    rows = []
    for frequency_mhz in assumed_frequencies_mhz:
        wavelength_m = SPEED_OF_LIGHT_M_S / (frequency_mhz * 1e6)
        for distance_km in assumed_distances_km:
            distance_m = distance_km * 1000.0
            fresnel_radius_m = 0.5 * math.sqrt(wavelength_m * distance_m)
            earth_bulge_m = distance_m ** 2 / (
                8.0 * assumed_refraction_k * assumed_earth_radius_km * 1000.0)
            required_midpoint_height_m = (
                assumed_obstacle_height_m + earth_bulge_m
                + assumed_clearance_fraction * fresnel_radius_m)
            # Midpoint line-of-sight height is the mean of the two
            # endpoint heights, hence the factor of two.
            required_tower_height_m = (
                2.0 * required_midpoint_height_m - assumed_receiver_height_m)
            rows.append({
                "assumed_frequency_mhz": frequency_mhz,
                "assumed_distance_km": distance_km,
                "wavelength_m": round(wavelength_m, 4),
                "first_fresnel_radius_midpoint_m": round(fresnel_radius_m, 2),
                "earth_bulge_midpoint_m": round(earth_bulge_m, 2),
                "required_tower_height_m": round(required_tower_height_m, 2),
            })
    return {
        "assumed_clearance_fraction": assumed_clearance_fraction,
        "assumed_receiver_height_m": assumed_receiver_height_m,
        "assumed_obstacle_height_m": assumed_obstacle_height_m,
        "by_frequency_and_distance": rows,
    }


def motion_integration_sensitivity(
    assumed_speeds_kmh: tuple[float, ...] = (5.0, 30.0, 60.0, 100.0),
    assumed_integration_times_s: tuple[float, ...] = (0.01, 0.1, 1.0, 10.0),
    assumed_frequencies_mhz: tuple[float, ...] = (0.1, 700.0, 900.0, 3500.0),
    assumed_smear_budgets_m: tuple[float, ...] = (1.0, 3.0, 10.0),
) -> dict[str, object]:
    """Motion during measurement integration: a fix is an average over a path.

    Exact arithmetic, not a measurement. Integrating a signal for T
    seconds while moving at speed v averages the measurement over
    v*T metres of travel: at an assumed 100 km/h, an assumed 1 s
    integration spans about 27.8 m and an assumed 10 s integration
    (the indoor compensation case) spans about 278 m, so the result
    describes the window, not an instant. Timestamping that average
    at the window end instead of its midpoint adds a systematic
    v*T/2 offset along the direction of travel -- about 13.9 m in
    the 100 km/h / 1 s case -- which no amount of signal processing
    removes after the fact. Keeping the span inside an assumed smear
    budget B caps integration at B/v: a 3 m budget allows about
    2.16 s at an assumed 5 km/h but only about 0.11 s at 100 km/h.
    Motion also Doppler-shifts the carrier by at most f*v/c (radial
    motion): at an assumed 900 MHz and 100 km/h that is about 83 Hz,
    so an assumed 0.1 s coherent integration accumulates about 8.3
    uncompensated carrier cycles, while at an assumed 0.1 MHz
    (long-wave layer) the same motion shifts only about 0.009 Hz.
    Doppler compensation or non-coherent combining is therefore a
    declared design choice per layer and speed class, not an
    implementation detail. Speeds, times, frequencies and budgets
    are stated sensitivity assumptions.
    """
    if any(v < 0 for v in assumed_speeds_kmh):
        raise ValueError("speeds must be non-negative")
    if any(t <= 0 for t in assumed_integration_times_s):
        raise ValueError("integration times must be positive")
    if any(f <= 0 for f in assumed_frequencies_mhz):
        raise ValueError("frequencies must be positive")
    if any(b <= 0 for b in assumed_smear_budgets_m):
        raise ValueError("smear budgets must be positive")

    by_speed_and_time = []
    for speed_kmh in assumed_speeds_kmh:
        speed_m_s = speed_kmh * 1000.0 / 3600.0
        for integration_s in assumed_integration_times_s:
            span_m = speed_m_s * integration_s
            by_speed_and_time.append({
                "assumed_speed_kmh": speed_kmh,
                "assumed_integration_time_s": integration_s,
                "travel_span_during_integration_m": round(span_m, 2),
                "midpoint_offset_if_timestamped_at_end_m": round(span_m / 2.0, 2),
            })
    max_integration = []
    for speed_kmh in assumed_speeds_kmh:
        speed_m_s = speed_kmh * 1000.0 / 3600.0
        for budget_m in assumed_smear_budgets_m:
            max_integration.append({
                "assumed_speed_kmh": speed_kmh,
                "assumed_smear_budget_m": budget_m,
                "max_integration_time_s": (
                    round(budget_m / speed_m_s, 4) if speed_m_s > 0 else None),
            })
    doppler = []
    for frequency_mhz in assumed_frequencies_mhz:
        for speed_kmh in assumed_speeds_kmh:
            speed_m_s = speed_kmh * 1000.0 / 3600.0
            shift_hz = frequency_mhz * 1e6 * speed_m_s / SPEED_OF_LIGHT_M_S
            doppler.append({
                "assumed_frequency_mhz": frequency_mhz,
                "assumed_speed_kmh": speed_kmh,
                "max_doppler_shift_hz": round(shift_hz, 4),
                "uncompensated_cycles_in_0_1s": round(shift_hz * 0.1, 4),
            })
    return {
        "by_speed_and_integration_time": by_speed_and_time,
        "max_integration_time_by_budget": max_integration,
        "doppler_by_frequency_and_speed": doppler,
    }


def assistance_coordinate_precision_sensitivity(
    assumed_decimal_places: tuple[int, ...] = (3, 4, 5, 6, 7, 8),
    assumed_latitudes_deg: tuple[float, ...] = (0.0, -15.0, -33.0),
    assumed_earth_radius_km: float = 6371.0,
    assumed_step_budgets_m: tuple[float, ...] = (10.0, 3.0, 1.0, 0.1),
    assumed_coordinate_magnitudes_m: tuple[float, ...] = (
        6_371_000.0, 100_000.0, 10_000.0, 1_000.0),
) -> dict[str, object]:
    """Coordinate format precision: the assistance file can spend the budget.

    Exact arithmetic, not a measurement. Transmitter coordinates travel
    in assistance data, and their numeric format quantizes them before
    any signal is measured. On an assumed spherical Earth of radius
    6,371 km one degree of latitude is about 111,195 m, so rounding
    latitude to an assumed 4 decimal places quantizes it in steps of
    about 11.12 m (worst rounding about 5.56 m) and 5 places in steps
    of about 1.11 m; a step budget of 1 m needs 6 places and 0.1 m
    needs 7. Longitude steps shrink with cos(latitude), so latitude
    is the binding axis at Brazilian latitudes. Binary format matters
    as much as decimal places: a 32-bit float holding an Earth-centred
    coordinate of about 6,371,000 m has a spacing of exactly 0.5 m, so
    every transmitter coordinate stored that way is already rounded to
    a half-metre grid, while the same float holding a local offset of
    an assumed 10,000 m from a declared origin spaces about 0.001 m.
    A signed 32-bit integer of millimetres spans about +/-2,147 km,
    enough for regional offsets but not for Earth-centred coordinates.
    The format -- decimal places or integer unit, absolute or local
    offset, declared origin -- is therefore part of the error budget,
    and truncation instead of rounding would double the worst error
    and bias it one way. Radii, latitudes and budgets are stated
    sensitivity assumptions.
    """
    if any(d < 0 for d in assumed_decimal_places):
        raise ValueError("decimal places must be non-negative")
    if any(not -90.0 <= lat <= 90.0 for lat in assumed_latitudes_deg):
        raise ValueError("latitudes must lie between -90 and 90 degrees")
    if assumed_earth_radius_km <= 0:
        raise ValueError("earth radius must be positive")
    if any(b <= 0 for b in assumed_step_budgets_m):
        raise ValueError("step budgets must be positive")
    if any(m <= 0 for m in assumed_coordinate_magnitudes_m):
        raise ValueError("coordinate magnitudes must be positive")

    metres_per_degree_lat = math.pi * assumed_earth_radius_km * 1000.0 / 180.0
    by_decimal_places = []
    for places in assumed_decimal_places:
        step_deg = 10.0 ** (-places)
        lat_step_m = step_deg * metres_per_degree_lat
        row = {
            "assumed_decimal_places": places,
            "latitude_step_m": round(lat_step_m, 4),
            "latitude_worst_rounding_m": round(lat_step_m / 2.0, 4),
            "latitude_rounding_sigma_m": round(
                lat_step_m / math.sqrt(12.0), 4),
        }
        for latitude in assumed_latitudes_deg:
            key = f"longitude_step_at_{latitude:g}_deg_m"
            row[key] = round(
                lat_step_m * math.cos(math.radians(latitude)), 4)
        by_decimal_places.append(row)
    min_places = []
    for budget_m in assumed_step_budgets_m:
        places = 0
        while (10.0 ** (-places)) * metres_per_degree_lat > budget_m:
            places += 1
        min_places.append({
            "assumed_step_budget_m": budget_m,
            "min_decimal_places_latitude": places,
        })
    float32_spacing = []
    for magnitude_m in assumed_coordinate_magnitudes_m:
        # Binary32 has 24 significand bits: spacing at magnitude m is
        # 2^(floor(log2(m)) - 23).
        spacing_m = 2.0 ** (math.floor(math.log2(magnitude_m)) - 23)
        float32_spacing.append({
            "assumed_coordinate_magnitude_m": magnitude_m,
            "float32_spacing_m": spacing_m,
            "float32_worst_rounding_m": spacing_m / 2.0,
        })
    return {
        "metres_per_degree_latitude": round(metres_per_degree_lat, 2),
        "by_decimal_places": by_decimal_places,
        "min_decimal_places_by_budget": min_places,
        "float32_spacing_by_magnitude": float32_spacing,
        "int32_millimetre_half_range_km": round(2**31 / 1e6, 2),
    }


def signal_repetition_ambiguity_sensitivity(
    assumed_repetition_periods_ms: tuple[float, ...] = (
        0.01, 0.1, 1.0, 10.0, 100.0),
    assumed_max_ranges_km: tuple[float, ...] = (
        1.0, 10.0, 100.0, 1_000.0, 2_000.0),
    assumed_baselines_km: tuple[float, ...] = (10.0, 100.0, 1_000.0),
) -> dict[str, object]:
    """Signal repetition ambiguity: a periodic signal repeats its ranges.

    Exact arithmetic, not a measurement. A positioning signal that
    repeats every T seconds measures arrival time modulo T, so ranges
    are known only modulo c*T: an assumed 0.1 ms period repeats every
    about 29.98 km and a 1 ms period every about 299.79 km. Picking
    the correct cycle needs coarse time (or a prior position) good to
    better than half a period -- under 50 microseconds at 0.1 ms --
    and a wrong cycle is not a small error but a jump of the whole
    unambiguous range. For time-difference measurements the binding
    quantity is the transmitter baseline: the largest possible
    arrival-time difference is baseline/c, so an assumed 1,000 km
    baseline needs a period above about 3.34 ms to avoid wrap, while
    a 100 km baseline needs only about 0.33 ms. Short periods buy
    update rate and integration opportunities; they are paid for in
    cold-start coarse time/position and in wrong-cycle failure modes
    that residual checks may not see if every measurement wraps
    consistently. Periods, ranges and baselines are stated
    sensitivity assumptions, not a claim about any deployed signal.
    """
    if any(p <= 0 for p in assumed_repetition_periods_ms):
        raise ValueError("repetition periods must be positive")
    if any(r <= 0 for r in assumed_max_ranges_km):
        raise ValueError("max ranges must be positive")
    if any(b <= 0 for b in assumed_baselines_km):
        raise ValueError("baselines must be positive")
    c_m_s = 299_792_458.0
    by_period = []
    for period_ms in assumed_repetition_periods_ms:
        unambiguous_km = c_m_s * (period_ms / 1_000.0) / 1_000.0
        by_period.append({
            "assumed_repetition_period_ms": period_ms,
            "unambiguous_range_km": round(unambiguous_km, 4),
            "wrong_cycle_jump_km": round(unambiguous_km, 4),
            "coarse_time_needed_ms": round(period_ms / 2.0, 6),
            "coarse_position_needed_km": round(unambiguous_km / 2.0, 4),
        })
    min_period_by_range = [{
        "assumed_max_range_km": r,
        "min_period_ms_no_wrap": round(r * 1_000.0 / c_m_s * 1_000.0, 6),
    } for r in assumed_max_ranges_km]
    min_period_by_baseline = [{
        "assumed_baseline_km": b,
        "max_time_difference_ms": round(b * 1_000.0 / c_m_s * 1_000.0, 6),
        "min_period_ms_no_wrap": round(b * 1_000.0 / c_m_s * 1_000.0, 6),
    } for b in assumed_baselines_km]
    return {
        "by_repetition_period": by_period,
        "min_period_by_max_range": min_period_by_range,
        "min_period_by_baseline": min_period_by_baseline,
    }


def channel_sharing_sensitivity(
    assumed_signal_duration_ms: float = 1.0,
    assumed_max_ranges_km: tuple[float, ...] = (1.0, 10.0, 100.0, 1_000.0),
    assumed_transmitter_counts: tuple[int, ...] = (4, 6, 10, 20, 40),
    assumed_signal_durations_ms: tuple[float, ...] = (0.1, 1.0, 10.0, 100.0),
    assumed_update_rate_targets_hz: tuple[float, ...] = (1.0, 10.0, 100.0),
    assumed_speeds_kmh: tuple[float, ...] = (5.0, 100.0),
) -> dict[str, object]:
    """Channel sharing: time-divided transmitters pay guard time.

    Exact arithmetic, not a measurement. If the transmitters a
    receiver hears share one channel in time -- the simplest way to
    keep them from interfering with each other -- each slot must
    hold the signal plus a guard at least as long as the spread of
    propagation delays across the service area, about max_range/c:
    a receiver next to one transmitter hears it almost at once,
    while the previous slot's signal from an assumed 1,000 km away
    is still arriving about 3.34 ms after it was sent. With an
    assumed 1 ms signal the guard is negligible at an assumed 1 km
    range (about 0.33% of the slot) but about 77% of the slot at
    1,000 km, so ten time-shared transmitters cycle in about
    10.03 ms (about 99.7 fixes/s) at 1 km yet need about 43.36 ms
    (about 23.1/s) at 1,000 km, and a 100 Hz update target at that
    range admits at most two transmitters -- below the four a
    pseudorange fix needs, so that combination is impossible in
    time division however good the clocks are. Adding transmitters
    for redundancy divides the update rate, and the measurements
    inside one fix span the whole cycle, so an assumed 100 km/h
    user moves about 1.20 m between the first and last measurement
    of a ten-transmitter, 1,000 km cycle unless every measurement
    is referred to a common epoch. Code- or frequency-divided
    sharing escapes the guard bill and pays elsewhere (codes,
    spectrum, near-far dynamic range); either way the sharing
    scheme is part of the accuracy and update-rate claim. Signal
    durations, ranges, counts, targets and speeds are stated
    sensitivity assumptions, not a claim about any deployed signal.
    """
    if assumed_signal_duration_ms <= 0:
        raise ValueError("signal duration must be positive")
    if any(r <= 0 for r in assumed_max_ranges_km):
        raise ValueError("max ranges must be positive")
    if any(n <= 0 for n in assumed_transmitter_counts):
        raise ValueError("transmitter counts must be positive")
    if any(s <= 0 for s in assumed_signal_durations_ms):
        raise ValueError("signal durations must be positive")
    if any(r <= 0 for r in assumed_update_rate_targets_hz):
        raise ValueError("update rate targets must be positive")
    if any(v < 0 for v in assumed_speeds_kmh):
        raise ValueError("speeds must not be negative")
    c_m_s = 299_792_458.0

    def slot_ms(signal_ms: float, max_range_km: float) -> float:
        guard_ms = max_range_km * 1_000.0 / c_m_s * 1_000.0
        return signal_ms + guard_ms

    def cycle_row(count: int, signal_ms: float, max_range_km: float) -> dict:
        slot = slot_ms(signal_ms, max_range_km)
        cycle = count * slot
        row = {
            "slot_ms": round(slot, 6),
            "cycle_ms": round(cycle, 4),
            "max_update_rate_hz": round(1_000.0 / cycle, 4),
        }
        for speed in assumed_speeds_kmh:
            row[f"measurement_skew_m_at_{speed:g}_kmh"] = round(
                speed / 3.6 * cycle / 1_000.0, 4)
        return row

    by_range = []
    for max_range_km in assumed_max_ranges_km:
        guard_ms = max_range_km * 1_000.0 / c_m_s * 1_000.0
        slot = slot_ms(assumed_signal_duration_ms, max_range_km)
        by_range.append({
            "assumed_max_range_km": max_range_km,
            "assumed_transmitter_count": 10,
            "guard_ms": round(guard_ms, 6),
            "guard_share_of_slot_percent": round(100.0 * guard_ms / slot, 4),
            **cycle_row(10, assumed_signal_duration_ms, max_range_km),
        })
    widest_km = max(assumed_max_ranges_km)
    by_count = [{
        "assumed_transmitter_count": n,
        "assumed_max_range_km": widest_km,
        **cycle_row(n, assumed_signal_duration_ms, widest_km),
    } for n in assumed_transmitter_counts]
    by_signal = [{
        "assumed_signal_duration_ms": s,
        "assumed_max_range_km": 100.0,
        "assumed_transmitter_count": 10,
        **cycle_row(10, s, 100.0),
    } for s in assumed_signal_durations_ms]
    widest_slot = slot_ms(assumed_signal_duration_ms, widest_km)
    max_count_by_target = [{
        "assumed_update_rate_target_hz": rate,
        "assumed_max_range_km": widest_km,
        "max_time_shared_transmitters": int(1_000.0 / (rate * widest_slot)),
    } for rate in assumed_update_rate_targets_hz]
    return {
        "by_max_range": by_range,
        "by_transmitter_count": by_count,
        "by_signal_duration": by_signal,
        "max_transmitters_by_update_target": max_count_by_target,
    }


def time_scale_leap_second_sensitivity(
    assumed_missed_leap_seconds: tuple[int, ...] = (1, 2, 5, 18),
    assumed_smear_durations_hours: tuple[float, ...] = (1.0, 12.0, 24.0, 168.0),
    assumed_speeds_kmh: tuple[float, ...] = (5.0, 30.0, 100.0),
    assumed_range_budgets_m: tuple[float, ...] = (0.1, 1.0, 3.0, 10.0),
) -> dict[str, object]:
    """Time scale and leap seconds: a one-second bookkeeping error.

    Exact arithmetic, not a measurement. A terrestrial layer must
    say which time scale its timestamps live in: a continuous scale
    with no leap seconds, or civil time (UTC) where an inserted
    leap second repeats/skips a labelled second. The failure mode
    is not noise but bookkeeping disagreement: a receiver whose
    leap table is stale by an assumed one leap second disagrees
    with the transmitters by a full second, worth about
    299,792 km of one-way pseudorange -- and about 5.40 million km
    if an assumed 18 leap seconds were missed. If every
    transmitter and the receiver share the same wrong offset, the
    position can survive (the common part hides in the estimated
    clock bias) while the delivered time is still wrong by the
    whole offset; the damage lands when only part of the system
    disagrees, which is exactly what a stale table, a mixed fleet
    or a different leap policy produces. Smearing the leap --
    stretching/shrinking the clock rate instead of stepping --
    trades the step for a frequency error: an assumed 1 s smear
    over 24 h is about 11.57 ppm (11,574 ppb, orders of magnitude
    above oscillator drift budgets), and two ends smearing
    differently, or one smearing while the other steps, disagree
    by up to about 0.5 s (about 149,896 km) mid-event. Even with
    everyone correct, a repeated labelled second makes timestamps
    inside it ambiguous by up to 1 s, about 27.78 m of travel at
    an assumed 100 km/h. Against that, a 3 m range budget allows
    only about 10.01 ns of differential time-scale disagreement --
    about 1e-8 of one leap second -- so the scale, the leap-table
    epoch and validity, the smear policy (or its absence) and the
    behaviour across the event are part of the accuracy claim,
    not calendar trivia. Counts, durations, speeds and budgets
    are stated sensitivity assumptions, not a claim about any
    deployed clock or announced leap second.
    """
    if any(n <= 0 for n in assumed_missed_leap_seconds):
        raise ValueError("missed leap seconds must be positive")
    if any(h <= 0 for h in assumed_smear_durations_hours):
        raise ValueError("smear durations must be positive")
    if any(v < 0 for v in assumed_speeds_kmh):
        raise ValueError("speeds must not be negative")
    if any(b <= 0 for b in assumed_range_budgets_m):
        raise ValueError("range budgets must be positive")
    c_m_s = 299_792_458.0
    by_missed = [{
        "assumed_missed_leap_seconds": n,
        "offset_error_s": float(n),
        "one_way_pseudorange_error_km": round(c_m_s * n / 1_000.0, 4),
    } for n in assumed_missed_leap_seconds]
    by_smear = [{
        "assumed_smear_duration_hours": h,
        "rate_error_ppm": round(1e6 / (h * 3_600.0), 4),
        "rate_error_ppb": round(1e9 / (h * 3_600.0), 1),
        "max_disagreement_vs_step_s": 0.5,
        "max_disagreement_pseudorange_km": round(c_m_s * 0.5 / 1_000.0, 4),
    } for h in assumed_smear_durations_hours]
    by_speed = [{
        "assumed_speed_kmh": v,
        "travel_in_repeated_second_m": round(v / 3.6, 4),
    } for v in assumed_speeds_kmh]
    by_budget = [{
        "assumed_range_budget_m": b,
        "max_differential_offset_ns": round(b / c_m_s * 1e9, 4),
        "fraction_of_one_leap_second": b / c_m_s,
    } for b in assumed_range_budgets_m]
    return {
        "by_missed_leap_seconds": by_missed,
        "by_smear_duration": by_smear,
        "by_speed": by_speed,
        "by_range_budget": by_budget,
    }


def datum_epoch_crustal_motion_sensitivity(
    assumed_velocities_mm_per_year: tuple[float, ...] = (10.0, 20.0, 30.0, 50.0),
    assumed_epoch_gaps_years: tuple[float, ...] = (1.0, 5.0, 10.0, 25.0, 50.0),
    assumed_position_budgets_m: tuple[float, ...] = (0.1, 0.3, 1.0, 3.0),
    assumed_differential_velocities_mm_per_year: tuple[float, ...] = (1.0, 5.0, 10.0),
    assumed_velocity_uncertainties_mm_per_year: tuple[float, ...] = (1.0, 3.0, 10.0),
) -> dict[str, object]:
    """Datum epoch and crustal motion: coordinates have a date.

    Exact arithmetic, not a measurement. Transmitter and map
    coordinates live in a reference frame at a stated epoch, and
    the ground itself moves: a coordinate surveyed at one epoch
    and used at another, without propagation, is displaced by
    velocity times epoch gap. At an assumed 30 mm/year that is
    0.75 m over an assumed 25-year gap and 1.5 m over 50 years --
    negligible against a 30 m urban budget, decisive against a
    0.1-1 m precise layer, which at that velocity exhausts a
    0.1 m budget in about 3.33 years of epoch gap and a 1 m
    budget in about 33.3 years. Motion common to every
    transmitter and the map cancels; the damage is mixing epochs
    (assistance at one epoch, map or another layer at another),
    which shifts the whole fix against the map with no residual
    signature, exactly like a common datum shift. Differential
    motion between sites is smaller but distorts the geometry
    itself: an assumed 5 mm/year of differential velocity is
    0.125 m of relative displacement over 25 years. Propagating
    every coordinate to a common epoch with a velocity model
    reduces the error to velocity uncertainty times horizon --
    an assumed 3 mm/year of uncertainty leaves 0.075 m after
    25 years, an assumed 10 mm/year leaves 0.25 m -- so the
    frame, its epoch, the velocity model and its uncertainty,
    and a re-survey cadence derived from the budget are part of
    the accuracy claim. Velocities, gaps and budgets are stated
    sensitivity assumptions, not a claim about the motion of any
    Brazilian site; the pilot must use the frame and velocity
    model its survey actually adopted.
    """
    if any(v <= 0 for v in assumed_velocities_mm_per_year):
        raise ValueError("velocities must be positive")
    if any(g <= 0 for g in assumed_epoch_gaps_years):
        raise ValueError("epoch gaps must be positive")
    if any(b <= 0 for b in assumed_position_budgets_m):
        raise ValueError("position budgets must be positive")
    if any(v < 0 for v in assumed_differential_velocities_mm_per_year):
        raise ValueError("differential velocities must not be negative")
    if any(u < 0 for u in assumed_velocity_uncertainties_mm_per_year):
        raise ValueError("velocity uncertainties must not be negative")
    by_gap = [{
        "assumed_epoch_gap_years": g,
        "displacement_m_by_velocity": {
            str(v): round(v * g / 1_000.0, 4)
            for v in assumed_velocities_mm_per_year
        },
        "differential_displacement_m_by_velocity": {
            str(v): round(v * g / 1_000.0, 4)
            for v in assumed_differential_velocities_mm_per_year
        },
        "propagation_residual_m_by_uncertainty": {
            str(u): round(u * g / 1_000.0, 4)
            for u in assumed_velocity_uncertainties_mm_per_year
        },
    } for g in assumed_epoch_gaps_years]
    by_budget = [{
        "assumed_position_budget_m": b,
        "max_epoch_gap_years_by_velocity": {
            str(v): round(b * 1_000.0 / v, 4)
            for v in assumed_velocities_mm_per_year
        },
    } for b in assumed_position_budgets_m]
    return {"by_epoch_gap": by_gap, "by_position_budget": by_budget}



def polarization_mismatch_sensitivity(
    assumed_misalignment_degrees: tuple[float, ...] = (
        0.0, 15.0, 30.0, 45.0, 60.0, 75.0, 80.0, 85.0),
    assumed_loss_thresholds_db: tuple[float, ...] = (
        3.0, 6.0, 10.0, 15.0, 20.0, 30.0),
    assumed_path_loss_exponents: tuple[float, ...] = (2.0, 3.5),
) -> dict[str, object]:
    """Polarization mismatch: the handset points wherever it points.

    Exact arithmetic, not a measurement. A linearly polarized
    signal received by a linearly polarized antenna misaligned
    by an angle theta delivers a power factor of cos^2(theta):
    an assumed 45 degrees costs 3.01 dB, an assumed 60 degrees
    6.02 dB (half the free-space range, since range scales with
    the square root of power there), an assumed 75 degrees
    11.74 dB and an assumed 85 degrees 21.19 dB. The mean over
    uniformly random orientations is a benign-looking factor
    0.5 (-3.01 dB), but the tail is the design problem: about
    20.48% of uniform orientations lose more than an assumed
    10 dB and about 6.38% more than an assumed 20 dB, so a link
    budget written at the mean silently fails one user in five
    at the 10 dB line. Two cures price differently: circular
    polarization at one end costs a fixed 3.01 dB at every
    rotation angle and removes the tail; two orthogonal linear
    antennas, best-of selected, cap the loss at 3.01 dB (the
    45-degree point) and ideally combined recover the full
    power, since cos^2 + sin^2 = 1. Angles, thresholds and
    exponents are stated sensitivity assumptions, not a claim
    about any handset, antenna or deployed signal; the pilot
    must measure loss over handset orientations, grips and
    body shadowing, and state which percentile of orientation
    its coverage claim is written at.
    """
    if any(not 0.0 <= d < 90.0 for d in assumed_misalignment_degrees):
        raise ValueError("misalignment degrees must be in [0, 90)")
    if any(t <= 0 for t in assumed_loss_thresholds_db):
        raise ValueError("loss thresholds must be positive")
    if any(n <= 0 for n in assumed_path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    by_misalignment = []
    for d in assumed_misalignment_degrees:
        power_factor = math.cos(math.radians(d)) ** 2
        by_misalignment.append({
            "assumed_misalignment_degrees": d,
            "power_factor": round(power_factor, 4),
            "loss_db": round(-10.0 * math.log10(power_factor), 4),
            "range_factor_by_path_loss_exponent": {
                str(n): round(power_factor ** (1.0 / n), 4)
                for n in assumed_path_loss_exponents
            },
            "best_of_two_orthogonal_loss_db": round(
                -10.0 * math.log10(max(power_factor, 1.0 - power_factor)),
                4),
        })
    by_threshold = [{
        "assumed_loss_threshold_db": t,
        "fraction_of_uniform_orientations_exceeding": round(
            2.0 / math.pi * math.asin(10.0 ** (-t / 20.0)), 4),
    } for t in assumed_loss_thresholds_db]
    return {
        "by_misalignment": by_misalignment,
        "by_loss_threshold": by_threshold,
        "circular_to_linear_loss_db": round(10.0 * math.log10(2.0), 4),
        "mean_power_factor_uniform_orientation": 0.5,
        "combined_orthogonal_power_factor": 1.0,
    }


def fading_margin_sensitivity(
    assumed_margins_db: tuple[float, ...] = (
        0.0, 3.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0),
    assumed_outage_targets: tuple[float, ...] = (
        0.1, 0.05, 0.01, 0.001, 0.0001),
    assumed_path_loss_exponents: tuple[float, ...] = (2.0, 3.5),
    assumed_transmitters_in_range: int = 6,
    assumed_transmitters_needed: int = 4,
) -> dict[str, object]:
    """Fading margin: coverage written at the mean power is not coverage.

    Exact arithmetic under an assumed Rayleigh model, not a
    measurement. Where no dominant direct path exists, received
    power is exponentially distributed about its mean, so a link
    whose mean sits M dB above the usability threshold is below
    that threshold a fraction 1 - exp(-10**(-M/10)) of the time:
    an assumed 0 dB margin (mean exactly at threshold) is unusable
    about 63.21% of the time, an assumed 10 dB margin about 9.52%,
    20 dB about 0.995% and 30 dB about 0.1%. Inverting, 99%
    single-link availability needs about 19.98 dB of margin and
    99.9% about 30.00 dB -- roughly 10 dB per extra nine. Margin
    is bought with range: 20 dB of it shrinks the usable radius
    to 10% at path-loss exponent 2 and about 26.8% at 3.5, so a
    coverage map drawn at mean power overstates area by the
    square of that. Diversity is cheaper than margin: two
    independent branches, best-of selected, square the outage
    (99% needs only about 9.77 dB), and needing any 4 of an
    assumed 6 transmitters in range needs about 10.53 dB for 99%
    fix availability -- provided the fades are independent,
    which a shared obstruction, grip or body shadow breaks.
    Margins, targets and exponents are stated sensitivity
    assumptions, not a claim about any band or site; the pilot
    must measure the fading distribution per stratum (a dominant
    direct path fades far less than Rayleigh) and state the
    availability percentile its coverage claim is written at.
    """
    if any(m < 0 for m in assumed_margins_db):
        raise ValueError("margins must be non-negative")
    if any(not 0.0 < t < 1.0 for t in assumed_outage_targets):
        raise ValueError("outage targets must be in (0, 1)")
    if any(n <= 0 for n in assumed_path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    if not 1 <= assumed_transmitters_needed <= assumed_transmitters_in_range:
        raise ValueError("needed transmitters must be within range count")

    def outage(margin_db: float) -> float:
        return 1.0 - math.exp(-(10.0 ** (-margin_db / 10.0)))

    def margin_for_outage(p: float) -> float:
        return -10.0 * math.log10(-math.log(1.0 - p))

    def fix_failure(p: float) -> float:
        n, k = assumed_transmitters_in_range, assumed_transmitters_needed
        return sum(math.comb(n, j) * p ** j * (1.0 - p) ** (n - j)
                   for j in range(n - k + 1, n + 1))

    by_margin = []
    for m in assumed_margins_db:
        p = outage(m)
        by_margin.append({
            "assumed_margin_db": m,
            "single_link_outage_fraction": round(p, 6),
            "two_branch_selection_outage_fraction": round(p * p, 6),
            "fix_failure_fraction": round(fix_failure(p), 6),
            "range_factor_by_path_loss_exponent": {
                str(n): round(10.0 ** (-m / (10.0 * n)), 4)
                for n in assumed_path_loss_exponents
            },
        })
    by_target = []
    for t in assumed_outage_targets:
        lo, hi = 0.0, 1.0
        for _ in range(80):
            mid = (lo + hi) / 2.0
            if fix_failure(mid) < t:
                lo = mid
            else:
                hi = mid
        by_target.append({
            "assumed_outage_target": t,
            "margin_db_single_link": round(margin_for_outage(t), 4),
            "margin_db_two_branch_selection": round(
                margin_for_outage(math.sqrt(t)), 4),
            "margin_db_fix": round(margin_for_outage((lo + hi) / 2.0), 4),
        })
    return {"by_margin": by_margin, "by_outage_target": by_target}



def shadowing_margin_sensitivity(
    assumed_sigmas_db: tuple[float, ...] = (4.0, 6.0, 8.0, 10.0),
    assumed_margins_db: tuple[float, ...] = (0.0, 5.0, 10.0, 15.0, 20.0),
    assumed_location_availabilities: tuple[float, ...] = (
        0.90, 0.95, 0.99, 0.999),
    assumed_path_loss_exponents: tuple[float, ...] = (2.0, 3.5),
) -> dict[str, object]:
    """Lognormal shadowing: the median map leaves half the places out.

    Exact arithmetic under an assumed lognormal model, not a
    measurement. Slow shadowing by buildings, terrain and the body
    makes received power, in dB, scatter about its local median
    with an assumed standard deviation sigma. A coverage edge
    drawn at the median (0 dB margin) therefore serves only 50%
    of locations at that radius, however long the receiver
    averages: shadowing is a property of place, not of time, so
    the fast-fading margin of the previous sensitivity does not
    buy it back. Location availability A needs margin
    z(A) * sigma, where z is the standard-normal quantile
    (about 1.2816 at 90%, 1.6449 at 95%, 2.3263 at 99% and
    3.0902 at 99.9%): at an assumed sigma of 8 dB that is about
    10.25, 13.16, 18.61 and 24.72 dB, while an assumed sigma of
    4 dB needs only about 9.31 dB for 99%. At a fixed assumed
    10 dB margin the unserved location fraction is about 0.62%
    at sigma 4 dB but about 10.56% at sigma 8 dB and about
    15.87% at sigma 10 dB, so the same map is a different promise
    in each stratum. Margin is again bought with range: the
    18.61 dB for 99% at sigma 8 dB shrinks usable radius to
    about 11.7% at path-loss exponent 2 and about 29.3% at 3.5.
    Sigmas, margins and exponents are stated sensitivity
    assumptions, not a claim about any band, city or site; the
    pilot must measure sigma and its spatial correlation per
    stratum (transmitters seen through the same building or body
    shadow together, so redundancy across directions helps only
    as far as the shadows differ) and state the location
    percentile its coverage claim is written at.
    """
    if any(sg <= 0 for sg in assumed_sigmas_db):
        raise ValueError("shadowing sigmas must be positive")
    if any(m < 0 for m in assumed_margins_db):
        raise ValueError("margins must be non-negative")
    if any(not 0.0 < a < 1.0 for a in assumed_location_availabilities):
        raise ValueError("location availabilities must be in (0, 1)")
    if any(n <= 0 for n in assumed_path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")

    def normal_cdf(x: float) -> float:
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def normal_quantile(probability: float) -> float:
        lo, hi = -10.0, 10.0
        for _ in range(100):
            mid = (lo + hi) / 2.0
            if normal_cdf(mid) < probability:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0

    by_sigma = []
    for sigma in assumed_sigmas_db:
        by_sigma.append({
            "assumed_sigma_db": sigma,
            "unserved_location_fraction_by_margin_db": {
                str(m): round(normal_cdf(-m / sigma), 6)
                for m in assumed_margins_db
            },
            "margin_db_by_location_availability": {
                str(a): round(normal_quantile(a) * sigma, 4)
                for a in assumed_location_availabilities
            },
        })
    reference = []
    for a in assumed_location_availabilities:
        margin = normal_quantile(a) * max(assumed_sigmas_db)
        reference.append({
            "assumed_location_availability": a,
            "assumed_sigma_db": max(assumed_sigmas_db),
            "margin_db": round(margin, 4),
            "range_factor_by_path_loss_exponent": {
                str(n): round(10.0 ** (-margin / (10.0 * n)), 4)
                for n in assumed_path_loss_exponents
            },
        })
    return {"by_sigma": by_sigma,
            "worst_sigma_range_reference": reference}



def carrier_phase_ambiguity_sensitivity(
    assumed_frequencies_mhz: tuple[float, ...] = (
        0.1, 700.0, 900.0, 1800.0, 3500.0),
    assumed_phase_noise_degrees: tuple[float, ...] = (1.0, 10.0, 30.0),
    assumed_code_sigmas_m: tuple[float, ...] = (0.05, 0.1, 0.5, 1.0, 3.0),
    assumed_frequency_differences_mhz: tuple[float, ...] = (
        10.0, 50.0, 100.0, 900.0),
    assumed_velocity_uncertainties_m_s: tuple[float, ...] = (0.1, 1.0, 10.0),
    assumed_cycle_slip_rates_per_hour: tuple[float, ...] = (0.01, 0.1, 1.0),
) -> dict[str, object]:
    """Carrier phase: millimetre noise, unknown integer, fragile lock.

    Exact arithmetic under stated assumptions, not a measurement.
    Phase measures range modulo one wavelength lambda = c/f, so
    assumed phase noise of 10 degrees is only about 9.25 mm of
    range noise at an assumed 900 MHz (about 2.38 mm at 3,500 MHz,
    but about 83.28 m at 0.1 MHz) -- and the integer number of
    whole cycles is unknown. Rounding that integer from a code
    (envelope) estimate with assumed Gaussian sigma succeeds with
    probability erf(lambda / (2*sqrt(2)*sigma)): at 900 MHz about
    99.91% for an assumed code sigma of 0.05 m, about 90.42% at
    0.1 m, but only about 13.23% at 1 m and about 4.43% at 3 m,
    the metre scale the bandwidth sensitivity already floors code
    timing at. Reliable single-epoch rounding (3 sigma inside
    half a cycle) needs code sigma below lambda/6, about 0.0555 m
    at 900 MHz. Two frequencies beat to a longer synthetic
    wavelength c/|f1-f2| -- about 29.98 m for an assumed 10 MHz
    separation, about 6.00 m at 50 MHz -- which is why ambiguity
    resolution is a multi-frequency, multi-epoch procedure, not a
    reading. Continuity is equally fragile: one undetected cycle
    slip steps the range by exactly lambda (about 0.3331 m at
    900 MHz, about 2,997.92 m at 0.1 MHz), and a tracking gap
    loses the integer once assumed velocity uncertainty times the
    gap exceeds half a cycle -- about 0.1666 s at 900 MHz for an
    assumed 1 m/s, about 0.0167 s at 10 m/s. At an assumed slip
    rate of 0.1 per hour, at least one slip in 24 h has
    probability about 90.93%. Frequencies, noises, sigmas and
    rates are stated sensitivity assumptions, not a claim about
    any band, receiver or site; the pilot must declare whether
    phase is used at all, and if so the ambiguity-resolution
    method, time to fix, slip detection/repair and behaviour
    after loss of lock, per stratum. Centimetre claims from
    phase noise alone, without the integer, are arithmetic
    without the hard part.
    """
    if any(f <= 0 for f in assumed_frequencies_mhz):
        raise ValueError("frequencies must be positive")
    if any(d <= 0 for d in assumed_phase_noise_degrees):
        raise ValueError("phase noise must be positive")
    if any(sg <= 0 for sg in assumed_code_sigmas_m):
        raise ValueError("code sigmas must be positive")
    if any(d <= 0 for d in assumed_frequency_differences_mhz):
        raise ValueError("frequency differences must be positive")
    if any(v <= 0 for v in assumed_velocity_uncertainties_m_s):
        raise ValueError("velocity uncertainties must be positive")
    if any(r < 0 for r in assumed_cycle_slip_rates_per_hour):
        raise ValueError("cycle slip rates must be non-negative")

    by_frequency = []
    for frequency in assumed_frequencies_mhz:
        wavelength_m = SPEED_OF_LIGHT_M_S / (frequency * 1e6)
        by_frequency.append({
            "assumed_frequency_mhz": frequency,
            "wavelength_m": round(wavelength_m, 4),
            "phase_range_noise_m_by_assumed_degrees": {
                str(d): round(wavelength_m * d / 360.0, 6)
                for d in assumed_phase_noise_degrees
            },
            "max_code_sigma_m_for_3sigma_rounding":
                round(wavelength_m / 6.0, 4),
            "rounding_success_probability_by_assumed_code_sigma_m": {
                str(sg): round(math.erf(
                    wavelength_m / (2.0 * math.sqrt(2.0) * sg)), 6)
                for sg in assumed_code_sigmas_m
            },
            "one_cycle_slip_step_m": round(wavelength_m, 4),
            "max_tracking_gap_s_by_assumed_velocity_uncertainty_m_s": {
                str(v): round((wavelength_m / 2.0) / v, 4)
                for v in assumed_velocity_uncertainties_m_s
            },
        })
    beat = [{
        "assumed_frequency_difference_mhz": d,
        "synthetic_wavelength_m": round(
            SPEED_OF_LIGHT_M_S / (d * 1e6), 4),
        "max_code_sigma_m_for_3sigma_rounding": round(
            SPEED_OF_LIGHT_M_S / (d * 1e6) / 6.0, 4),
    } for d in assumed_frequency_differences_mhz]
    slips = [{
        "assumed_cycle_slip_rate_per_hour": r,
        "probability_at_least_one_in_24h": round(
            1.0 - math.exp(-r * 24.0), 6),
    } for r in assumed_cycle_slip_rates_per_hour]
    return {"by_frequency": by_frequency,
            "two_frequency_beat": beat,
            "cycle_slips": slips}



def hardware_internal_delay_sensitivity(
    assumed_cable_lengths_m: tuple[float, ...] = (
        0.1, 1.0, 10.0, 30.0, 100.0),
    assumed_velocity_factor: float = 0.66,
    assumed_range_allocations_m: tuple[float, ...] = (
        0.1, 1.0, 3.0, 10.0, 30.0),
    assumed_delay_changes_ns: tuple[float, ...] = (
        1.0, 5.0, 10.0, 50.0, 100.0),
    assumed_base_delays_ns: tuple[float, ...] = (50.0, 150.0, 1000.0),
    assumed_temperature_coefficients_ppm_per_k: tuple[float, ...] = (
        10.0, 50.0, 200.0),
    assumed_temperature_swing_k: float = 40.0,
) -> dict[str, object]:
    """Hardware internal delay: the signal is late before it leaves.

    Exact arithmetic under stated assumptions, not a measurement.
    Every transmitter and receiver adds internal delay -- cable,
    filters, electronics -- between the timestamp's reference plane
    and the antenna, and one nanosecond is about 0.2998 m of
    one-way range. At an assumed cable velocity factor of 0.66,
    each metre of cable is about 5.05 ns and about 1.52 m of
    equivalent range (1/0.66), so an assumed uncalibrated 30 m
    tower cable is about 151.6 ns, about 45.45 m of pseudorange;
    what bends position is the difference between transmitters,
    so a 1 m cable-length difference is about 1.52 m and 10 cm is
    about 0.15 m. Inverting, a 1 m range allocation tolerates
    only about 0.66 m of cable-length knowledge error (about
    3.34 ns), a 0.1 m allocation about 6.6 cm, and even the 30 m
    urban target only about 19.8 m. A delay common to every
    transmitter is absorbed by the receiver clock estimate and
    corrupts the timing output instead; a maintenance swap that
    changes one unit's delay by an assumed 10 ns steps its
    pseudorange by about 3.00 m (50 ns: about 14.99 m) with no
    change in the radiated signal. Temperature moves the delay
    too: an assumed 150 ns base delay at an assumed 50 ppm/K over
    an assumed 40 K swing drifts about 0.30 ns (about 0.09 m),
    and an assumed 1,000 ns electronics delay at 200 ppm/K drifts
    about 8.00 ns (about 2.40 m). Lengths, velocity factor,
    allocations, delay changes, base delays, coefficients and
    swing are stated sensitivity assumptions, not a claim about
    any cable, unit or site; each layer must calibrate end-to-end
    internal delay per transmitter and receiver class against a
    declared reference plane, over its temperature range, record
    it per serial number, and recalibrate after any hardware or
    cable swap. Accuracy quoted from the radiated signal alone,
    without the delay inside the box, is arithmetic missing its
    first metres.
    """
    if any(length < 0 for length in assumed_cable_lengths_m):
        raise ValueError("cable lengths must be non-negative")
    if not 0.0 < assumed_velocity_factor <= 1.0:
        raise ValueError("velocity factor must be in (0, 1]")
    if any(a <= 0 for a in assumed_range_allocations_m):
        raise ValueError("range allocations must be positive")
    if any(d < 0 for d in assumed_delay_changes_ns):
        raise ValueError("delay changes must be non-negative")
    if any(d <= 0 for d in assumed_base_delays_ns):
        raise ValueError("base delays must be positive")
    if any(c < 0 for c in
           assumed_temperature_coefficients_ppm_per_k):
        raise ValueError("temperature coefficients must be "
                         "non-negative")
    if assumed_temperature_swing_k < 0:
        raise ValueError("temperature swing must be non-negative")

    metres_per_ns = SPEED_OF_LIGHT_M_S * 1e-9
    by_cable_length = []
    for length in assumed_cable_lengths_m:
        delay_ns = length / (assumed_velocity_factor
                             * metres_per_ns)
        by_cable_length.append({
            "assumed_cable_length_m": length,
            "delay_ns": round(delay_ns, 4),
            "equivalent_range_m": round(
                length / assumed_velocity_factor, 4),
        })
    by_allocation = [{
        "assumed_range_allocation_m": allocation,
        "max_delay_error_ns": round(allocation / metres_per_ns, 4),
        "max_cable_length_knowledge_error_m": round(
            allocation * assumed_velocity_factor, 4),
    } for allocation in assumed_range_allocations_m]
    delay_changes = [{
        "assumed_delay_change_ns": change,
        "pseudorange_step_m": round(change * metres_per_ns, 4),
    } for change in assumed_delay_changes_ns]
    temperature = []
    for base in assumed_base_delays_ns:
        for coefficient in (
                assumed_temperature_coefficients_ppm_per_k):
            drift_ns = (base * coefficient * 1e-6
                        * assumed_temperature_swing_k)
            temperature.append({
                "assumed_base_delay_ns": base,
                "assumed_temperature_coefficient_ppm_per_k":
                    coefficient,
                "delay_drift_ns": round(drift_ns, 4),
                "equivalent_range_m": round(
                    drift_ns * metres_per_ns, 4),
            })
    return {"assumed_velocity_factor": assumed_velocity_factor,
            "assumed_temperature_swing_k":
                assumed_temperature_swing_k,
            "by_cable_length": by_cable_length,
            "by_range_allocation": by_allocation,
            "delay_changes": delay_changes,
            "temperature_drift": temperature}


def sampling_clock_jitter_sensitivity(
    assumed_input_frequencies_mhz: tuple[float, ...] = (
        0.1, 10.0, 100.0, 900.0, 1800.0, 3500.0),
    assumed_jitter_ps: tuple[float, ...] = (0.1, 1.0, 10.0, 100.0),
    assumed_snr_targets_db: tuple[float, ...] = (
        30.0, 40.0, 50.0, 60.0),
    assumed_thermal_snr_db: float = 40.0,
) -> dict[str, object]:
    """Sampling-clock aperture jitter: an SNR ceiling set by frequency.

    Exact arithmetic under stated assumptions, not a measurement.
    Random error t_j (rms) in the instant a converter samples a
    sinusoid of frequency f caps the achievable SNR at
    -20*log10(2*pi*f*t_j), whatever the converter's nominal
    resolution: the voltage error is the signal's slope times the
    timing error, so the ceiling falls 20 dB per decade of input
    frequency and per decade of jitter. An assumed 1 ps rms is
    about 84.04 dB at an assumed 10 MHz intermediate frequency but
    only about 44.95 dB sampling an assumed 900 MHz carrier
    directly and about 33.16 dB at an assumed 3,500 MHz; an
    assumed 10 ps is about 24.95 dB at 900 MHz (about 3.85
    effective bits) and about 13.16 dB at 3,500 MHz. Inverting, a
    50 dB jitter ceiling allows at most about 0.559 ps at
    900 MHz and about 0.144 ps at 3,500 MHz, but about 50.33 ps
    at 10 MHz -- the choice between intermediate-frequency and
    direct-RF sampling moves the clock requirement by about the
    frequency ratio (about 90x between 10 and 900 MHz). The
    ceiling adds in power with thermal noise: against an assumed
    40 dB thermal SNR, a 35 dB jitter ceiling leaves about
    33.81 dB total (about 6.19 dB lost) and a 45 dB ceiling
    about 38.81 dB (about 1.19 dB lost), so jitter only stops
    mattering once its ceiling sits well above the thermal SNR.
    The direct range effect is tiny by comparison -- c*t_j is
    about 0.03 m even at an assumed 100 ps -- so the harm runs
    through SNR and phase, not through the timestamp. Frequencies,
    jitters, targets and thermal SNR are stated sensitivity
    assumptions, not a claim about any receiver or clock; each
    layer must declare the frequency actually presented to the
    converter, the sampling clock's rms jitter over a stated
    integration bandwidth, and the measured SNR/effective bits at
    the operating input frequency, budgeted against thermal noise.
    Converter resolution quoted at a low test frequency does not
    transfer to a carrier sampled directly.
    """
    if any(f <= 0 for f in assumed_input_frequencies_mhz):
        raise ValueError("input frequencies must be positive")
    if any(t <= 0 for t in assumed_jitter_ps):
        raise ValueError("jitter values must be positive")
    if any(t < 0 for t in assumed_snr_targets_db):
        raise ValueError("SNR targets must be non-negative")
    if assumed_thermal_snr_db < 0:
        raise ValueError("thermal SNR must be non-negative")

    by_frequency = []
    for freq_mhz in assumed_input_frequencies_mhz:
        for jitter_ps in assumed_jitter_ps:
            snr_db = -20.0 * math.log10(
                2.0 * math.pi * freq_mhz * 1e6 * jitter_ps * 1e-12)
            by_frequency.append({
                "assumed_input_frequency_mhz": freq_mhz,
                "assumed_jitter_ps": jitter_ps,
                "jitter_snr_ceiling_db": round(snr_db, 4),
                "effective_bits": round((snr_db - 1.76) / 6.02, 4),
            })
    max_jitter = []
    for freq_mhz in assumed_input_frequencies_mhz:
        for target_db in assumed_snr_targets_db:
            max_ps = (10.0 ** (-target_db / 20.0)
                      / (2.0 * math.pi * freq_mhz * 1e6) * 1e12)
            max_jitter.append({
                "assumed_input_frequency_mhz": freq_mhz,
                "assumed_snr_target_db": target_db,
                "max_jitter_ps": round(max_ps, 4),
            })
    combined = []
    for row in by_frequency:
        jitter_db = row["jitter_snr_ceiling_db"]
        total_db = -10.0 * math.log10(
            10.0 ** (-assumed_thermal_snr_db / 10.0)
            + 10.0 ** (-jitter_db / 10.0))
        combined.append({
            "assumed_input_frequency_mhz":
                row["assumed_input_frequency_mhz"],
            "assumed_jitter_ps": row["assumed_jitter_ps"],
            "combined_snr_db": round(total_db, 4),
            "loss_vs_thermal_db": round(
                assumed_thermal_snr_db - total_db, 4),
        })
    range_sigma = [{
        "assumed_jitter_ps": jitter_ps,
        "direct_range_sigma_m": round(
            SPEED_OF_LIGHT_M_S * jitter_ps * 1e-12, 6),
    } for jitter_ps in assumed_jitter_ps]
    return {"assumed_thermal_snr_db": assumed_thermal_snr_db,
            "by_frequency_and_jitter": by_frequency,
            "max_jitter_for_target": max_jitter,
            "combined_with_thermal": combined,
            "direct_range_sigma": range_sigma}


def acquisition_search_sensitivity(
    assumed_code_chips: float = 1023.0,
    assumed_code_step_chips: float = 0.5,
    assumed_doppler_uncertainties_hz: tuple[float, ...] = (
        10_000.0, 5_000.0, 1_000.0, 100.0),
    assumed_dwell_ms: tuple[float, ...] = (1.0, 5.0, 10.0, 20.0),
    assumed_parallel_correlators: tuple[int, ...] = (1, 100, 1_000),
    assumed_oscillator_ppm: tuple[float, ...] = (0.1, 1.0, 10.0, 20.0),
    assumed_carrier_mhz: float = 900.0,
    assumed_false_alarm_per_cell: tuple[float, ...] = (
        1e-3, 1e-4, 1e-5, 1e-6),
) -> dict[str, object]:
    """Cold-start acquisition search space: code phase x frequency.

    Exact arithmetic under stated assumptions, not a measurement.
    Before tracking, a receiver must find the signal in code phase
    and in frequency (Doppler plus oscillator error). With an
    assumed 1,023-chip code searched every assumed 0.5 chip there
    are 2,046 code bins; an assumed +-10 kHz frequency uncertainty
    searched in assumed 500 Hz bins (the assumed rule bin width
    1/(2*dwell) at an assumed 1 ms dwell) adds 41 frequency bins,
    for 83,886 cells. At 1 ms per cell a serial search needs about
    83.89 s worst case (about 41.94 s mean if the true cell is
    uniform), an assumed 100 parallel correlators about 0.84 s and
    1,000 about 0.08 s; a 1 s search budget therefore needs at
    least 84 correlators under these assumptions. Assistance that
    cuts frequency uncertainty to an assumed +-1 kHz leaves 10,230
    cells (about 10.23 s serial) and to +-100 Hz 4,092 cells
    (about 4.09 s) -- code phase then binds, not frequency. The
    oscillator sets the frequency uncertainty before any Doppler:
    at an assumed 900 MHz carrier, an assumed 1 ppm is 900 Hz,
    10 ppm is 9,000 Hz and 20 ppm 18,000 Hz, so a cheap clock
    alone can recreate the whole +-10 kHz search. Longer dwell is
    not free either: under the assumed bin rule, dwell T narrows
    bins as 1/(2T), so cells grow with T and serial time with
    T squared -- an assumed 10 ms dwell at +-10 kHz is 820,446
    cells and about 8,204 s serial, about 98x the 1 ms case,
    which is why weak-signal acquisition needs parallelism or
    assistance, not patience. Finally the cell count taxes false
    alarms: at an assumed 1e-4 false-alarm probability per cell,
    83,886 cells expect about 8.39 false alarms per search, and
    even 1e-6 expects about 0.084, so per-cell thresholds must be
    set against the whole search space, with verification dwells
    budgeted. Code length, step, uncertainties, dwells,
    correlator counts, oscillator errors and false-alarm rates
    are stated sensitivity assumptions, not a claim about any
    receiver or signal; each layer must declare its cold-start
    search space, the assistance assumed to shrink it, parallel
    search capacity, time-to-first-fix worst case and mean without
    assistance, and the false-alarm/verification budget. A
    tracking accuracy quoted without its acquisition bill assumes
    the receiver was already locked when the crisis started.
    """
    if assumed_code_chips <= 0 or assumed_code_step_chips <= 0:
        raise ValueError("code length and step must be positive")
    if any(u < 0 for u in assumed_doppler_uncertainties_hz):
        raise ValueError("frequency uncertainties must be non-negative")
    if any(d <= 0 for d in assumed_dwell_ms):
        raise ValueError("dwells must be positive")
    if any(c <= 0 for c in assumed_parallel_correlators):
        raise ValueError("correlator counts must be positive")
    if any(p < 0 for p in assumed_oscillator_ppm):
        raise ValueError("oscillator errors must be non-negative")
    if assumed_carrier_mhz <= 0:
        raise ValueError("carrier must be positive")
    if any(not 0 < p < 1 for p in assumed_false_alarm_per_cell):
        raise ValueError("false-alarm rates must lie in (0, 1)")

    code_bins = math.ceil(assumed_code_chips / assumed_code_step_chips)
    base_dwell_ms = assumed_dwell_ms[0]

    def cells_for(uncertainty_hz: float, dwell_ms: float) -> tuple[int, int]:
        bin_width_hz = 500.0 / dwell_ms  # assumed rule: 1/(2*dwell)
        freq_bins = math.ceil(2.0 * uncertainty_hz / bin_width_hz) + 1
        return freq_bins, code_bins * freq_bins

    by_uncertainty = []
    for uncertainty in assumed_doppler_uncertainties_hz:
        freq_bins, cells = cells_for(uncertainty, base_dwell_ms)
        serial_s = cells * base_dwell_ms / 1000.0
        by_uncertainty.append({
            "assumed_frequency_uncertainty_hz": uncertainty,
            "frequency_bins": freq_bins,
            "search_cells": cells,
            "serial_worst_case_s": round(serial_s, 4),
            "serial_mean_s": round(serial_s / 2.0, 4),
            "parallel_s": {
                str(c): round(serial_s / c, 4)
                for c in assumed_parallel_correlators},
            "correlators_for_1s": math.ceil(serial_s / 1.0),
        })
    widest = max(assumed_doppler_uncertainties_hz)
    by_dwell = []
    for dwell in assumed_dwell_ms:
        freq_bins, cells = cells_for(widest, dwell)
        by_dwell.append({
            "assumed_dwell_ms": dwell,
            "assumed_bin_width_hz": round(500.0 / dwell, 4),
            "frequency_bins": freq_bins,
            "search_cells": cells,
            "serial_worst_case_s": round(cells * dwell / 1000.0, 4),
        })
    oscillator = [{
        "assumed_oscillator_ppm": ppm,
        "frequency_uncertainty_hz": round(
            ppm * assumed_carrier_mhz, 4),
    } for ppm in assumed_oscillator_ppm]
    _, widest_cells = cells_for(widest, base_dwell_ms)
    false_alarms = [{
        "assumed_false_alarm_per_cell": p,
        "expected_false_alarms_per_search": round(widest_cells * p, 4),
    } for p in assumed_false_alarm_per_cell]
    return {"code_bins": code_bins,
            "assumed_carrier_mhz": assumed_carrier_mhz,
            "by_frequency_uncertainty": by_uncertainty,
            "by_dwell_at_widest_uncertainty": by_dwell,
            "oscillator_frequency_uncertainty": oscillator,
            "expected_false_alarms": false_alarms}


def code_tracking_loop_sensitivity(
    assumed_chip_rates_mcps: tuple[float, ...] = (1.023, 10.23),
    assumed_cn0_dbhz: tuple[float, ...] = (25.0, 35.0, 45.0),
    assumed_loop_bandwidths_hz: tuple[float, ...] = (0.1, 1.0, 10.0),
    assumed_early_late_spacings_chips: tuple[float, ...] = (
        1.0, 0.5, 0.1),
    assumed_integration_ms: tuple[float, ...] = (1.0, 20.0),
    assumed_range_allocations_m: tuple[float, ...] = (1.0, 3.0, 10.0),
) -> dict[str, object]:
    """Code-tracking (DLL) thermal jitter: loop, spacing and C/N0.

    Exact arithmetic under a stated discriminator model, not a
    measurement. For an early-late code-tracking loop the thermal
    jitter in chips is modelled as sqrt(B_L*d/(2*C/N0)) for a
    coherent discriminator, times sqrt(1 + 2/((2-d)*T*C/N0)) for a
    noncoherent one, where B_L is loop noise bandwidth, d the
    early-late spacing in chips, T the predetection integration
    time and C/N0 in linear Hz; metres follow from the chip length
    c/chip-rate. At an assumed 1.023 Mchip/s (chip about 293.05 m),
    assumed B_L 1 Hz and spacing 1 chip, jitter is about 11.65 m
    coherent at assumed C/N0 25 dB-Hz, 3.68 m at 35 and 1.17 m at
    45; spacing 0.1 chip divides those by about sqrt(10) (about
    1.17 m at 35 dB-Hz) but only if the front-end bandwidth
    actually preserves the sharper correlation peak. Noncoherent
    squaring loss bites exactly where the signal is weak: at
    assumed T 1 ms it multiplies jitter by about 2.71 at 25 dB-Hz
    (about 31.54 m at spacing 1) and about 1.28 at 35, while
    assumed T 20 ms brings the 25 dB-Hz factor to about 1.15 --
    longer integration is not free under motion or data
    transitions. Loop bandwidth trades noise against dynamics:
    at assumed 35 dB-Hz, spacing 1 and T 1 ms, assumed B_L of
    0.1/1/10 Hz gives about 1.49/4.71/14.89 m, so a jitter figure
    without B_L, aiding and the dynamics it must follow is
    meaningless. Inverting at assumed B_L 1 Hz, T 1 ms and
    1.023 Mchip/s: a 1 m allocation needs C/N0 about 46.52 dB-Hz
    at spacing 1 and about 37.13 at spacing 0.1; a 10 m allocation
    about 30.67 and about 23.71 -- the noncoherent term, not the
    coherent formula (about 16.33 dB-Hz there), sets the weak-
    signal floor. Chip rate scales metres directly: assumed
    10.23 Mchip/s (chip about 29.31 m) divides every figure by
    ten at the same C/N0. Chip rates, C/N0 values, bandwidths,
    spacings, integrations and allocations are stated sensitivity
    assumptions, not a claim about any signal or receiver; each
    layer must declare discriminator type, spacing, front-end
    bandwidth, loop bandwidth and aiding, integration time and
    measured jitter against C/N0 per stratum.
    """
    if any(r <= 0 for r in assumed_chip_rates_mcps):
        raise ValueError("chip rates must be positive")
    if any(b <= 0 for b in assumed_loop_bandwidths_hz):
        raise ValueError("loop bandwidths must be positive")
    if any(not (0 < d <= 1) for d in assumed_early_late_spacings_chips):
        raise ValueError("early-late spacings must be in (0, 1] chips")
    if any(t <= 0 for t in assumed_integration_ms):
        raise ValueError("integration times must be positive")
    if any(a <= 0 for a in assumed_range_allocations_m):
        raise ValueError("range allocations must be positive")

    def jitter_m(chip_rate_mcps, cn0_dbhz, loop_bw_hz, spacing,
                 integration_ms=None):
        chip_m = SPEED_OF_LIGHT_M_S / (chip_rate_mcps * 1e6)
        cn0 = 10.0 ** (cn0_dbhz / 10.0)
        sigma_chips = math.sqrt(loop_bw_hz * spacing / (2.0 * cn0))
        if integration_ms is not None:
            sigma_chips *= math.sqrt(
                1.0 + 2.0 / ((2.0 - spacing)
                             * integration_ms / 1000.0 * cn0))
        return sigma_chips * chip_m

    base_rate = assumed_chip_rates_mcps[0]
    base_bw = 1.0 if 1.0 in assumed_loop_bandwidths_hz \
        else assumed_loop_bandwidths_hz[0]
    by_cn0_and_spacing = []
    for cn0 in assumed_cn0_dbhz:
        for spacing in assumed_early_late_spacings_chips:
            by_cn0_and_spacing.append({
                "assumed_cn0_dbhz": cn0,
                "assumed_early_late_spacing_chips": spacing,
                "coherent_jitter_m": round(jitter_m(
                    base_rate, cn0, base_bw, spacing), 4),
                "noncoherent_jitter_m": {
                    str(t): round(jitter_m(
                        base_rate, cn0, base_bw, spacing, t), 4)
                    for t in assumed_integration_ms},
            })
    mid_cn0 = assumed_cn0_dbhz[len(assumed_cn0_dbhz) // 2]
    by_loop_bandwidth = [{
        "assumed_loop_bandwidth_hz": bw,
        "assumed_early_late_spacing_chips": spacing,
        "noncoherent_jitter_m": round(jitter_m(
            base_rate, mid_cn0, bw, spacing,
            assumed_integration_ms[0]), 4),
    } for bw in assumed_loop_bandwidths_hz
        for spacing in assumed_early_late_spacings_chips]
    by_chip_rate = [{
        "assumed_chip_rate_mcps": rate,
        "chip_length_m": round(
            SPEED_OF_LIGHT_M_S / (rate * 1e6), 4),
        "noncoherent_jitter_m": round(jitter_m(
            rate, mid_cn0, base_bw,
            assumed_early_late_spacings_chips[0],
            assumed_integration_ms[0]), 4),
    } for rate in assumed_chip_rates_mcps]
    required_cn0 = []
    for allocation in assumed_range_allocations_m:
        for spacing in assumed_early_late_spacings_chips:
            chip_m = SPEED_OF_LIGHT_M_S / (base_rate * 1e6)
            sigma_chips = allocation / chip_m
            a = base_bw * spacing / 2.0
            coherent = a / sigma_chips ** 2
            k = 2.0 / ((2.0 - spacing)
                       * assumed_integration_ms[0] / 1000.0)
            noncoherent = (a + math.sqrt(
                a * a + 4.0 * sigma_chips ** 2 * a * k)
            ) / (2.0 * sigma_chips ** 2)
            required_cn0.append({
                "assumed_range_allocation_m": allocation,
                "assumed_early_late_spacing_chips": spacing,
                "required_cn0_coherent_dbhz": round(
                    10.0 * math.log10(coherent), 4),
                "required_cn0_noncoherent_dbhz": round(
                    10.0 * math.log10(noncoherent), 4),
            })
    return {"assumed_base_chip_rate_mcps": base_rate,
            "assumed_base_loop_bandwidth_hz": base_bw,
            "by_cn0_and_spacing": by_cn0_and_spacing,
            "by_loop_bandwidth": by_loop_bandwidth,
            "by_chip_rate": by_chip_rate,
            "required_cn0": required_cn0}


def code_multipath_envelope_sensitivity(
    assumed_chip_rates_mcps: tuple[float, ...] = (1.023, 10.23),
    assumed_reflection_amplitudes: tuple[float, ...] = (
        0.1, 0.3, 0.5),
    assumed_excess_paths_m: tuple[float, ...] = (
        10.0, 30.0, 100.0, 300.0),
    assumed_early_late_spacings_chips: tuple[float, ...] = (
        1.0, 0.1),
) -> dict[str, object]:
    """Single-reflection code multipath error envelope.

    Exact arithmetic under a stated ideal model, not a
    measurement: one direct ray plus one reflected ray of relative
    amplitude alpha and excess path delta, ideal triangular code
    correlation R(tau) = max(0, 1 - |tau|) in chips, and an
    early-late discriminator whose zero crossing nearest the
    direct ray is the tracking error. The reflected carrier phase
    is unknown, so the envelope is the in-phase (constructive)
    and out-of-phase (destructive) bounds, not a typical value.
    Two regimes fall out. A reflection much shorter than the
    correlator spacing cannot be resolved by spacing or chip
    rate at all: the error tends to alpha/(1+alpha)*delta
    in phase and -alpha/(1-alpha)*delta out of phase, so an
    assumed alpha 0.5 reflection with an assumed 10 m excess
    path and spacing 1 chip already bounds the error between
    about +3.33 m and -10 m at the slower assumed chip rate. Once the excess path
    exceeds the spacing, a narrow correlator caps the error
    near alpha*d/2 chips: at an assumed 1.023 Mchip/s, alpha 0.5
    and 100 m excess, spacing 1 chip gives about +33.33/-67.92 m
    while spacing 0.1 chip gives about +/-7.33 m. A faster code
    resolves longer reflections outright: at an assumed
    10.23 Mchip/s (chip about 29.31 m) an assumed 100 m excess
    path lies beyond the ideal correlation support and the
    modelled error is zero -- an artefact boundary of the
    triangular idealisation (real front-end filtering rounds
    the peak and leaves sidelobes), and that reflection then
    belongs to the separate NLOS/long-bias treatment, not to
    "no multipath". Amplitudes, excess paths, chip rates and
    spacings are stated sensitivity assumptions, not a claim
    about any environment or receiver; each layer must declare
    its multipath envelope against excess path and reflection
    strength per stratum, the discriminator and front-end
    bandwidth behind it, and measured error in reflective
    strata, because thermal jitter alone understates urban
    code error exactly where reflections are short and strong.
    """
    if any(r <= 0 for r in assumed_chip_rates_mcps):
        raise ValueError("chip rates must be positive")
    if any(not (0 <= a < 1)
           for a in assumed_reflection_amplitudes):
        raise ValueError(
            "reflection amplitudes must be in [0, 1)")
    if any(e < 0 for e in assumed_excess_paths_m):
        raise ValueError("excess paths must be non-negative")
    if any(not (0 < d <= 1)
           for d in assumed_early_late_spacings_chips):
        raise ValueError(
            "early-late spacings must be in (0, 1] chips")

    def correlation(tau_chips):
        return max(0.0, 1.0 - abs(tau_chips))

    def tracking_error_m(chip_m, alpha, excess_m, spacing,
                         phase_sign):
        delta_chips = excess_m / chip_m

        def discriminator(error_chips):
            def composite(tau_chips):
                return (correlation(tau_chips)
                        + alpha * phase_sign
                        * correlation(tau_chips - delta_chips))
            return (composite(error_chips - spacing / 2.0)
                    - composite(error_chips + spacing / 2.0))

        # Piecewise-linear discriminator: scan for sign changes
        # and bisect each, keeping the zero crossing nearest the
        # direct ray (the lock a receiver already tracking the
        # direct signal settles into).
        lo, hi, steps = -1.0, 1.0 + delta_chips, 4000
        roots = []
        prev_x = lo
        prev_v = discriminator(prev_x)
        for i in range(1, steps + 1):
            x = lo + (hi - lo) * i / steps
            v = discriminator(x)
            if prev_v == 0.0:
                roots.append(prev_x)
            elif prev_v * v < 0:
                a, b = prev_x, x
                for _ in range(80):
                    mid = (a + b) / 2.0
                    if discriminator(a) * discriminator(mid) <= 0:
                        b = mid
                    else:
                        a = mid
                roots.append((a + b) / 2.0)
            prev_x, prev_v = x, v
        if not roots:
            raise ValueError("no discriminator zero crossing found")
        return min(roots, key=abs) * chip_m

    rows = []
    for rate in assumed_chip_rates_mcps:
        chip_m = SPEED_OF_LIGHT_M_S / (rate * 1e6)
        for alpha in assumed_reflection_amplitudes:
            for excess_m in assumed_excess_paths_m:
                for spacing in assumed_early_late_spacings_chips:
                    in_phase = tracking_error_m(
                        chip_m, alpha, excess_m, spacing, 1.0)
                    out_phase = tracking_error_m(
                        chip_m, alpha, excess_m, spacing, -1.0)
                    rows.append({
                        "assumed_chip_rate_mcps": rate,
                        "chip_length_m": round(chip_m, 4),
                        "assumed_reflection_amplitude": alpha,
                        "assumed_excess_path_m": excess_m,
                        "assumed_early_late_spacing_chips":
                            spacing,
                        "in_phase_error_m": round(in_phase, 4) or 0.0,
                        "out_of_phase_error_m":
                            round(out_phase, 4) or 0.0,
                        "envelope_max_abs_m": round(
                            max(abs(in_phase), abs(out_phase)), 4),
                        "narrow_correlator_cap_m": round(
                            alpha * spacing / 2.0 * chip_m, 4),
                    })
    short_reflection_limits = [{
        "assumed_reflection_amplitude": alpha,
        "assumed_excess_path_m": excess_m,
        "in_phase_limit_m": round(
            alpha / (1.0 + alpha) * excess_m, 4),
        "out_of_phase_limit_m": round(
            -alpha / (1.0 - alpha) * excess_m, 4),
    } for alpha in assumed_reflection_amplitudes
        for excess_m in assumed_excess_paths_m]
    return {"rows": rows,
            "short_reflection_limits": short_reflection_limits}


def adc_quantization_sensitivity(
    assumed_bits: tuple[int, ...] = (1, 2, 3, 4),
    assumed_agc_scale_factors: tuple[float, ...] = (
        0.5, 0.7071, 1.0, 1.4142, 2.0),
    assumed_cn0_dbhz: tuple[float, ...] = (25.0, 35.0),
    assumed_chip_rate_mcps: float = 1.023,
    assumed_early_late_spacing_chips: float = 1.0,
    assumed_loop_bandwidth_hz: float = 1.0,
) -> dict[str, object]:
    """Converter quantization loss: bits and gain-control error.

    Exact arithmetic under a stated model, not a measurement:
    the analogue front end is digitised by a quantizer with
    2**bits levels, the input is Gaussian (noise-dominated, as
    in weak-signal correlation), and the quantizer is the
    optimal Lloyd-Max design for unit input variance, found by
    Lloyd iteration -- so every loss below is a lower bound; a
    uniform-step converter loses slightly more. Detection
    efficiency is the Bussgang correlation ratio
    eta = E[x*Q(x)]**2 / (E[x**2]*E[Q(x)**2]), the effective
    C/N0 loss is -10*log10(eta) dB, and coherent code jitter
    (the tracking-loop model of the earlier sensitivity)
    scales by 1/sqrt(eta). One bit is scale-invariant and
    costs about 1.96 dB (eta = 2/pi) whatever the gain control
    does; two bits cost about 0.54 dB at the design point,
    about 0.69 dB with the input RMS an assumed factor 0.7071
    low and about 1.19 dB at an assumed factor 0.5 low --
    gain-control error spends the second bit. Three bits cost
    about 0.15 dB and four about 0.04 dB at the design point,
    so the tax is a cheap-front-end tax, not a law of nature.
    At assumed C/N0 25 dB-Hz, spacing 1 chip, loop bandwidth
    1 Hz and 1.023 Mchip/s, coherent jitter of about 11.65 m
    becomes about 14.60 m with one bit and about 12.41 m with
    two. Bits, scale factors, C/N0 values, chip rate, spacing
    and loop bandwidth are stated sensitivity assumptions,
    not a claim about any handset or receiver; each layer must
    declare converter bits, gain-control accuracy and measured
    loss against input level, because a C/N0 budget that
    starts after the converter hides a permanent tax exactly
    in the cheap devices the plan depends on.
    """
    if any(not isinstance(b, int) or b < 1 or b > 8
           for b in assumed_bits):
        raise ValueError("bits must be integers in [1, 8]")
    if any(s <= 0 for s in assumed_agc_scale_factors):
        raise ValueError("AGC scale factors must be positive")
    if assumed_chip_rate_mcps <= 0:
        raise ValueError("chip rate must be positive")
    if not (0 < assumed_early_late_spacing_chips <= 1):
        raise ValueError("spacing must be in (0, 1] chips")
    if assumed_loop_bandwidth_hz <= 0:
        raise ValueError("loop bandwidth must be positive")

    def phi(x):
        return math.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi)

    def cdf(x):
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def lloyd_max(levels):
        normal = statistics.NormalDist()
        thresholds = [normal.inv_cdf(i / levels)
                      for i in range(1, levels)]
        reconstructions = [0.0] * levels
        for _ in range(500):
            bounds = [-math.inf] + thresholds + [math.inf]
            for i in range(levels):
                a, b = bounds[i], bounds[i + 1]
                prob = cdf(b) - cdf(a)
                fa = phi(a) if math.isfinite(a) else 0.0
                fb = phi(b) if math.isfinite(b) else 0.0
                reconstructions[i] = (fa - fb) / prob
            updated = [(reconstructions[i]
                        + reconstructions[i + 1]) / 2.0
                       for i in range(levels - 1)]
            shift = max((abs(u - t) for u, t
                         in zip(updated, thresholds)),
                        default=0.0)
            thresholds = updated
            if shift < 1e-14:
                break
        return thresholds, reconstructions

    def efficiency(thresholds, reconstructions, scale):
        bounds = [-math.inf] + thresholds + [math.inf]
        e_q2 = 0.0
        e_xq = 0.0
        for i, level in enumerate(reconstructions):
            a, b = bounds[i] / scale, bounds[i + 1] / scale
            prob = cdf(b) - cdf(a)
            fa = phi(a) if math.isfinite(a) else 0.0
            fb = phi(b) if math.isfinite(b) else 0.0
            e_q2 += level * level * prob
            e_xq += level * scale * (fa - fb)
        return e_xq * e_xq / (scale * scale * e_q2)

    chip_m = SPEED_OF_LIGHT_M_S / (assumed_chip_rate_mcps * 1e6)
    rows = []
    agc_rows = []
    for bits in assumed_bits:
        thresholds, reconstructions = lloyd_max(2 ** bits)
        eta = efficiency(thresholds, reconstructions, 1.0)
        jitter = {}
        for cn0_dbhz in assumed_cn0_dbhz:
            cn0 = 10.0 ** (cn0_dbhz / 10.0)
            base = chip_m * math.sqrt(
                assumed_loop_bandwidth_hz
                * assumed_early_late_spacing_chips
                / (2.0 * cn0))
            jitter[str(cn0_dbhz)] = {
                "unquantized_jitter_m": round(base, 4),
                "quantized_jitter_m": round(
                    base / math.sqrt(eta), 4),
            }
        rows.append({
            "assumed_bits": bits,
            "levels": 2 ** bits,
            "efficiency": round(eta, 6),
            "cn0_loss_db": round(-10.0 * math.log10(eta), 4),
            "jitter_multiplier": round(1.0 / math.sqrt(eta), 4),
            "coherent_jitter_by_assumed_cn0_dbhz": jitter,
        })
        for scale in assumed_agc_scale_factors:
            eta_scaled = efficiency(
                thresholds, reconstructions, scale)
            agc_rows.append({
                "assumed_bits": bits,
                "assumed_agc_scale_factor": scale,
                "efficiency": round(eta_scaled, 6),
                "cn0_loss_db": round(
                    -10.0 * math.log10(eta_scaled), 4),
            })
    return {"rows": rows, "agc_mismatch_rows": agc_rows,
            "chip_length_m": round(chip_m, 4)}


def receiver_noise_figure_sensitivity(
    assumed_noise_figures_db: tuple[float, ...] = (
        1.0, 2.0, 4.0, 7.0, 10.0),
    assumed_antenna_temperatures_k: tuple[float, ...] = (
        50.0, 290.0),
    assumed_cn0_targets_dbhz: tuple[float, ...] = (
        25.0, 35.0, 45.0),
    assumed_path_loss_exponents: tuple[float, ...] = (2.0, 3.5),
    assumed_reference_noise_figure_db: float = 2.0,
    assumed_cable_loss_db: float = 3.0,
) -> dict[str, object]:
    """Receiver noise figure and system temperature.

    Exact arithmetic under a stated model, not a measurement:
    noise density N0 = k*(T_ant + T_e) with Boltzmann constant
    k = 1.380649e-23 J/K (exact SI), receiver noise temperature
    T_e = (F - 1)*T0, F = 10**(NF/10) and reference T0 = 290 K
    assumed. With antenna temperature also 290 K assumed the
    system temperature is 290*F and N0 is about -173.98 + NF
    dBm/Hz, so each decibel of noise figure is a decibel of
    required received power at any C/N0 target: an assumed
    35 dB-Hz target needs about -136.98 dBm at assumed NF 2 dB
    and about -128.98 dBm at assumed NF 10 dB. That assumed
    8 dB gap is not abstract: at assumed path-loss exponent 2
    it cuts range to about 0.398 of the reference, area to
    about 0.158 and multiplies the site count for the same
    covered area by about 6.31 (exponent 3.5: range about
    0.591, sites about 2.86), and code jitter at fixed received
    power grows by about 2.51x. Antenna temperature only
    matters once the receiver is quiet: cooling the antenna
    from an assumed 290 K to an assumed 50 K gains about
    3.21 dB at assumed NF 2 dB but only about 0.38 dB at
    assumed NF 10 dB, where receiver noise swamps the antenna.
    A passive cable loss before the first amplifier at the
    reference temperature adds decibel for decibel to noise
    figure (Friis), so an assumed 3 dB of cable before the
    first gain stage cuts free-space range to about 0.708
    before any signal processing. Thermal noise is a floor,
    not the whole noise: atmospheric and man-made noise sit on
    top of it, decisively so at low frequencies, so every
    figure here is an optimistic bound. Noise figures, antenna
    temperatures, C/N0 targets, exponents and cable loss are
    stated sensitivity assumptions, not a claim about any
    handset or receiver; each layer must declare noise figure
    (or system temperature), where the first gain stage sits
    relative to cable and antenna losses, and measured C/N0
    against received power, because sensitivity quoted without
    noise figure can hide a multiple of the site count.
    """
    if any(nf < 0 for nf in assumed_noise_figures_db):
        raise ValueError("noise figures must be non-negative")
    if any(t <= 0 for t in assumed_antenna_temperatures_k):
        raise ValueError("antenna temperatures must be positive")
    if any(n <= 0 for n in assumed_path_loss_exponents):
        raise ValueError("path-loss exponents must be positive")
    if assumed_reference_noise_figure_db < 0:
        raise ValueError("reference noise figure must be "
                         "non-negative")
    if assumed_cable_loss_db < 0:
        raise ValueError("cable loss must be non-negative")

    boltzmann = 1.380649e-23
    t0_k = 290.0

    def noise_density_dbm_hz(nf_db, antenna_k):
        factor = 10.0 ** (nf_db / 10.0)
        system_k = antenna_k + (factor - 1.0) * t0_k
        return system_k, 10.0 * math.log10(
            boltzmann * system_k * 1000.0)

    rows = []
    for nf_db in assumed_noise_figures_db:
        system_k, n0 = noise_density_dbm_hz(nf_db, t0_k)
        gap_db = nf_db - assumed_reference_noise_figure_db
        ranges = {}
        for exponent in assumed_path_loss_exponents:
            ratio = 10.0 ** (-gap_db / (10.0 * exponent))
            ranges[str(exponent)] = {
                "range_ratio_vs_reference": round(ratio, 4),
                "area_ratio_vs_reference": round(ratio * ratio, 4),
                "site_count_multiplier_vs_reference": round(
                    1.0 / (ratio * ratio), 4),
            }
        rows.append({
            "assumed_noise_figure_db": nf_db,
            "receiver_noise_temperature_k": round(
                (10.0 ** (nf_db / 10.0) - 1.0) * t0_k, 1),
            "system_temperature_k_at_290k_antenna": round(
                system_k, 1),
            "noise_density_dbm_hz": round(n0, 4),
            "required_received_power_dbm_by_cn0_target": {
                str(target): round(n0 + target, 2)
                for target in assumed_cn0_targets_dbhz},
            "jitter_multiplier_vs_reference": round(
                10.0 ** (gap_db / 20.0), 4),
            "range_by_assumed_path_loss_exponent": ranges,
        })
    antenna_rows = []
    for nf_db in assumed_noise_figures_db:
        densities = {}
        for antenna_k in assumed_antenna_temperatures_k:
            _, n0 = noise_density_dbm_hz(nf_db, antenna_k)
            densities[str(antenna_k)] = round(n0, 4)
        antenna_rows.append({
            "assumed_noise_figure_db": nf_db,
            "noise_density_dbm_hz_by_antenna_k": densities,
        })
    cable_ranges = {
        str(exponent): round(
            10.0 ** (-assumed_cable_loss_db
                      / (10.0 * exponent)), 4)
        for exponent in assumed_path_loss_exponents}
    return {"rows": rows, "antenna_temperature_rows": antenna_rows,
            "assumed_cable_loss_db": assumed_cable_loss_db,
            "cable_loss_range_ratio_by_exponent": cable_ranges}


def oscillator_temperature_sensitivity(
    assumed_temperatures_c: tuple[float, ...] = (
        0.0, 25.0, 40.0, 60.0, 85.0),
    assumed_reference_c: float = 25.0,
    assumed_parabolic_ppm_per_c2: float = 0.04,
    assumed_compensated_slope_ppm_per_c: float = 0.02,
    assumed_ovenized_slope_ppm_per_c: float = 0.0001,
    assumed_carrier_hz: float = 900_000_000.0,
    assumed_budgets_ns: tuple[float, ...] = (100.0, 1_000.0),
    assumed_ramp_from_c: float = 25.0,
    assumed_ramp_to_c: float = 40.0,
    assumed_ramp_seconds: float = 3_600.0,
) -> dict[str, object]:
    """Oscillator frequency against temperature: heat is a clock error.

    Exact arithmetic under a stated model, not a measurement.
    Three assumed oscillator classes, all zeroed at the assumed
    reference temperature: uncompensated crystal with assumed
    parabolic offset -k*(T - T_ref)**2 ppm, compensated with
    assumed residual slope in ppm per degree, and ovenized with
    an assumed residual slope four orders smaller. Temperature
    turns the class into an effective drift: 1 ppm is 1 us of
    time error per second of free running, so at an assumed
    60 C enclosure (sun-heated cabinet, vehicle interior, handset
    against a hot surface) the uncompensated class sits at an
    assumed -49 ppm and spends an assumed 100 ns holdover budget
    in about 2 ms and an assumed 1 us budget in about 20 ms,
    while the compensated class at an assumed 0.7 ppm spends
    them in about 0.14 s and 1.4 s and only the ovenized class,
    at an assumed 3.5 ppb, holds 100 ns for about 29 s. The same
    offset is frequency uncertainty before any Doppler: at an
    assumed 900 MHz carrier, assumed 49 ppm is about 44.1 kHz of
    search width the acquisition stage must cover, against about
    630 Hz compensated and about 3.2 Hz ovenized. A warming ramp
    integrates, it does not average away: warming linearly from
    an assumed 25 C to an assumed 40 C over an assumed hour
    accumulates about 10.8 ms of time error in the uncompensated
    class (exact integral of the parabola), about 540 us
    compensated and about 2.7 us ovenized -- and because the
    parabola is one-signed, a full hot day and cold night do not
    cancel; both sides of the reference drift the same way.
    Coefficients, temperatures, carrier, budgets and ramp are
    stated sensitivity assumptions, not a claim about any
    oscillator, handset or cabinet; each layer must declare
    oscillator class and measured offset against temperature
    over the enclosure range it will actually sit in, holdover
    quoted at the hottest assumed enclosure temperature rather
    than at room temperature, and the frequency-search width
    that offset forces, because a clock specified at 25 C is
    unspecified where Brazil will run it.
    """
    if assumed_parabolic_ppm_per_c2 <= 0:
        raise ValueError("parabolic coefficient must be positive")
    if assumed_compensated_slope_ppm_per_c < 0:
        raise ValueError("compensated slope must be non-negative")
    if assumed_ovenized_slope_ppm_per_c < 0:
        raise ValueError("ovenized slope must be non-negative")
    if assumed_carrier_hz <= 0:
        raise ValueError("carrier must be positive")
    if any(b <= 0 for b in assumed_budgets_ns):
        raise ValueError("budgets must be positive")
    if assumed_ramp_seconds <= 0:
        raise ValueError("ramp duration must be positive")

    def offsets_ppm(temp_c):
        delta = temp_c - assumed_reference_c
        return {
            "uncompensated": -assumed_parabolic_ppm_per_c2
                             * delta * delta,
            "compensated": assumed_compensated_slope_ppm_per_c
                           * delta,
            "ovenized": assumed_ovenized_slope_ppm_per_c * delta,
        }

    rows = []
    for temp_c in assumed_temperatures_c:
        classes = {}
        for name, offset in offsets_ppm(temp_c).items():
            classes[name] = {
                "offset_ppm": round(offset, 6) + 0.0,
                "drift_us_per_hour": round(
                    abs(offset) * 3_600.0, 3),
                "holdover_seconds_by_budget_ns": {
                    str(budget): (None if offset == 0 else round(
                        budget / 1_000.0 / abs(offset), 6))
                    for budget in assumed_budgets_ns},
                "carrier_offset_hz": round(
                    abs(offset) * 1e-6 * assumed_carrier_hz, 4),
            }
        rows.append({"assumed_temperature_c": temp_c,
                     "classes": classes})

    # Exact integral of the offset over a linear temperature ramp.
    start = assumed_ramp_from_c - assumed_reference_c
    end = assumed_ramp_to_c - assumed_reference_c
    # Integral of (start + (end-start)*u)**2 du over u in [0, 1]
    # is (start**2 + start*end + end**2) / 3.
    parabolic_mean_ppm = -assumed_parabolic_ppm_per_c2 * (
        start * start + start * end + end * end) / 3.0
    ramp = {
        "uncompensated_time_error_us": round(
            abs(parabolic_mean_ppm) * assumed_ramp_seconds, 3),
        "compensated_time_error_us": round(
            abs(assumed_compensated_slope_ppm_per_c
                * (start + end) / 2.0) * assumed_ramp_seconds, 3),
        "ovenized_time_error_us": round(
            abs(assumed_ovenized_slope_ppm_per_c
                * (start + end) / 2.0) * assumed_ramp_seconds, 3),
    }
    return {"rows": rows, "assumed_ramp": {
        "from_c": assumed_ramp_from_c, "to_c": assumed_ramp_to_c,
        "seconds": assumed_ramp_seconds, **ramp}}


def vegetation_attenuation_sensitivity(
    assumed_bands: tuple[tuple[float, float], ...] = (
        (0.1, 0.0005), (900.0, 0.15), (1800.0, 0.25), (3500.0, 0.40)),
    assumed_depths_m: tuple[float, ...] = (10.0, 50.0, 100.0, 400.0),
    assumed_saturation_cap_db: float = 30.0,
    assumed_wet_multiplier: float = 1.5,
    assumed_margins_db: tuple[float, ...] = (10.0, 20.0),
    assumed_canopy_height_m: float = 30.0,
    assumed_elevation_angles_deg: tuple[float, ...] = (90.0, 30.0, 10.0),
) -> dict[str, object]:
    """Vegetation attenuation: the canopy is a frequency filter.

    Exact arithmetic under a stated model, not a measurement.
    Each assumed band carries an assumed specific attenuation in
    dB per metre of foliage depth, loss capped at an assumed
    saturation ceiling (deep foliage stops getting linearly
    worse because the surviving path goes around, not through),
    and rain-soaked foliage multiplies the coefficient by an
    assumed wet factor. Under those assumptions the layer split
    is stark: at an assumed 0.1 MHz even an assumed 400 m of
    foliage costs only about 0.2 dB, while at an assumed
    900 MHz an assumed 100 m costs about 15 dB dry and about
    22.5 dB wet -- free-space range cut to about 0.178 of the
    open value, about 31.6 times the sites for the same area,
    and code jitter multiplied by about 5.62 at fixed geometry.
    An assumed 10 dB margin is spent by about 66.7 m of dry
    foliage at 900 MHz (about 44.4 m wet) and by about 25 m at
    an assumed 3500 MHz, against about 20 km at 0.1 MHz. Depth
    is not only horizontal: through an assumed 30 m canopy the
    slant path is 30 m overhead, 60 m at an assumed 30 degrees
    elevation and about 172.8 m at an assumed 10 degrees, so a
    low-elevation link at 900 MHz pays about 25.9 dB dry where
    the overhead link pays about 4.5 dB. Coefficients, depths,
    cap, wet factor, margins, canopy height and angles are
    stated sensitivity assumptions, not a claim about any band,
    forest or site; each layer must declare measured foliage
    loss by stratum and season (dry against rain-soaked), the
    depth and elevation distribution its coverage map assumes,
    and whether forest strata are served by the low-frequency
    layer, by elevated antennas, or not claimed at all, because
    a coverage map drawn in open field is not coverage under
    canopy.
    """
    if any(freq <= 0 or gamma < 0 for freq, gamma in assumed_bands):
        raise ValueError("bands need positive frequency, non-negative loss")
    if any(d < 0 for d in assumed_depths_m):
        raise ValueError("depths must be non-negative")
    if assumed_saturation_cap_db <= 0:
        raise ValueError("saturation cap must be positive")
    if assumed_wet_multiplier < 1:
        raise ValueError("wet multiplier must be at least 1")
    if any(m <= 0 for m in assumed_margins_db):
        raise ValueError("margins must be positive")
    if assumed_canopy_height_m <= 0:
        raise ValueError("canopy height must be positive")
    if any(not 0 < a <= 90 for a in assumed_elevation_angles_deg):
        raise ValueError("elevation angles must be in (0, 90]")

    def loss_db(gamma: float, depth_m: float, wet: bool) -> float:
        factor = assumed_wet_multiplier if wet else 1.0
        return min(gamma * factor * depth_m, assumed_saturation_cap_db)

    rows = []
    for freq_mhz, gamma in assumed_bands:
        depths = {}
        for depth in assumed_depths_m:
            dry = loss_db(gamma, depth, wet=False)
            depths[str(depth)] = {
                "dry_loss_db": round(dry, 4),
                "wet_loss_db": round(loss_db(gamma, depth, wet=True), 4),
                "dry_range_ratio_free_space": round(10 ** (-dry / 20.0), 4),
                "dry_site_multiplier": round(10 ** (dry / 10.0), 4),
                "dry_jitter_multiplier": round(10 ** (dry / 20.0), 4),
            }
        rows.append({
            "assumed_frequency_mhz": freq_mhz,
            "assumed_specific_attenuation_db_per_m": gamma,
            "by_depth_m": depths,
            "depth_to_spend_margin_m": {
                str(margin): {
                    "dry": (None if gamma == 0 or margin >= assumed_saturation_cap_db
                            else round(margin / gamma, 4)),
                    "wet": (None if gamma == 0 or margin >= assumed_saturation_cap_db
                            else round(margin / (gamma * assumed_wet_multiplier), 4)),
                } for margin in assumed_margins_db},
        })

    slant = []
    for angle in assumed_elevation_angles_deg:
        path_m = assumed_canopy_height_m / math.sin(math.radians(angle))
        slant.append({
            "assumed_elevation_deg": angle,
            "slant_path_m": round(path_m, 4),
            "dry_loss_db_by_frequency_mhz": {
                str(freq): round(loss_db(gamma, path_m, wet=False), 4)
                for freq, gamma in assumed_bands},
        })
    return {"rows": rows, "assumed_canopy_slant": slant}


def smoothing_lag_sensitivity(
    assumed_input_sigma_m: float = 15.0,
    assumed_dt_s: float = 1.0,
    assumed_gains: tuple[float, ...] = (0.5, 0.25, 0.1),
    assumed_speeds_m_s: tuple[float, ...] = (1.4, 50.0 / 3.6, 100.0 / 3.6),
    assumed_turn_speed_m_s: float = 50.0 / 3.6,
    assumed_turn_radius_m: float = 50.0,
    assumed_step_m: float = 100.0,
) -> dict[str, object]:
    """Smoothing trades noise for lag; the optimum moves with speed.

    Exact discrete arithmetic for a first-order exponential smoother
    (gain alpha, sample interval dt), not a measurement. Output noise
    sigma is sigma_in*sqrt(alpha/(2-alpha)) for independent input
    fixes; under constant velocity the estimate trails the truth by
    lag_time = dt*(1-alpha)/alpha, i.e. lag_m = v*lag_time, which no
    amount of averaging removes. With assumed sigma_in 15 m and
    dt 1 s: alpha 0.5 gives sigma about 8.66 m and 1 s of lag,
    alpha 0.25 gives about 5.67 m and 3 s, alpha 0.1 gives about
    3.44 m and 9 s. At an assumed walking 1.4 m/s the total RMS
    (noise and lag in quadrature) is best at alpha 0.25 (about
    7.06 m, against 8.77 m at alpha 0.5 and 13.06 m at alpha 0.1);
    at an assumed 50 km/h the same alpha 0.25 trails about 41.7 m
    behind and the total is about 42.1 m, worse than the raw fixes,
    while alpha 0.5 trails about 13.9 m for a total of about
    16.4 m. A velocity state (alpha-beta / Kalman constant-velocity
    model) removes the steady ramp lag, but unmodelled acceleration
    still displaces truth from the model by about 0.5*a*lag_time^2:
    an assumed 50 km/h turn on an assumed 50 m radius is about
    3.86 m/s^2, about 1.93 m at 1 s of effective lag and about
    17.4 m at 3 s (simplified bound, not a filter simulation).
    Reacquisition is also slow: after an assumed 100 m step (outage
    exit, layer switch) alpha 0.25 still carries about 42.2 m of
    the step after 3 samples and needs about 10.4 samples to shed
    95% of it. Gains, speeds, turn and step are stated assumptions;
    each layer must declare filter type and gain or process noise
    per speed class, the lag at that speed, and step/turn response,
    because a smoothed sigma quoted without its lag is a position
    the user occupied seconds ago.
    """
    if assumed_input_sigma_m <= 0 or assumed_dt_s <= 0:
        raise ValueError("sigma and dt must be positive")
    if any(not 0 < a <= 1 for a in assumed_gains):
        raise ValueError("gains must be in (0, 1]")
    if any(v < 0 for v in assumed_speeds_m_s):
        raise ValueError("speeds must be non-negative")
    if assumed_turn_radius_m <= 0 or assumed_turn_speed_m_s < 0:
        raise ValueError("turn radius must be positive, speed non-negative")
    if assumed_step_m < 0:
        raise ValueError("step must be non-negative")

    accel = assumed_turn_speed_m_s ** 2 / assumed_turn_radius_m
    rows = []
    for alpha in assumed_gains:
        sigma_out = assumed_input_sigma_m * math.sqrt(alpha / (2.0 - alpha))
        lag_s = assumed_dt_s * (1.0 - alpha) / alpha
        by_speed = {}
        for v in assumed_speeds_m_s:
            lag_m = v * lag_s
            by_speed[str(round(v, 4))] = {
                "lag_m": round(lag_m, 4),
                "total_rms_m": round(math.hypot(sigma_out, lag_m), 4),
            }
        rows.append({
            "assumed_gain": alpha,
            "sigma_out_m": round(sigma_out, 4),
            "lag_time_s": round(lag_s, 4),
            "by_speed_m_s": by_speed,
            "turn_mismatch_m": round(0.5 * accel * lag_s ** 2, 4),
            "step_residual_after_3_samples_m": round(
                assumed_step_m * (1.0 - alpha) ** 3, 4),
            "samples_to_shed_95pct_step": (
                1.0 if alpha == 1 else round(
                    math.log(0.05) / math.log(1.0 - alpha), 4)),
        })
    return {"rows": rows, "assumed_turn_accel_m_s2": round(accel, 4)}

def robust_contamination_sensitivity(
    assumed_sigma0_m: float = 10.0,
    assumed_sigma1_m: float = 100.0,
    assumed_epsilons: tuple[float, ...] = (0.0, 0.01, 0.05, 0.10, 0.20),
    assumed_n: int = 25,
    assumed_target_sigma_m: float = 2.0,
    assumed_target_epsilon: float = 0.10,
    assumed_outlier_m: float = 300.0,
) -> dict[str, object]:
    """Mean vs median under contaminated fixes; under 1% bad fixes flip it.

    Exact mixture arithmetic, not a measurement: 1-D fix error is the
    assumed symmetric mixture (1-eps)*N(0, sigma0^2) + eps*N(0, sigma1^2)
    with assumed sigma0 10 m and sigma1 100 m. The sample mean has exact
    variance mixture_var/n; the sample median has asymptotic variance
    1/(4*n*f(0)^2). Clean, the median loses by sqrt(pi/2) (about 1.253);
    the crossover is at eps about 0.0059, so under 1% contaminated fixes
    already make the plain mean the worse aggregator. At assumed n 25
    and eps 0.10 the mean sigma is about 6.60 m against about 2.76 m for
    the median, and an assumed 2 m target then needs about 273 fixes by
    mean against about 48 by median. One assumed 300 m outlier biases
    the mean by 60 m at n 5 and 12 m at n 25 (breakdown 1/n); the median
    does not follow the outlier magnitude (breakdown about 50%).
    Honest limit: the mixture is symmetric; a majority one-sided bias
    (for example excess path length) is not removed by a median and
    needs its own treatment. Aggregation of fixes and campaign estimates
    therefore uses a robust estimator (median, trimmed mean or Huber)
    with epsilon estimated per stratum, and sample-size targets declare
    estimator and assumed epsilon -- never a plain mean by default.
    """
    if assumed_sigma0_m <= 0 or assumed_sigma1_m <= 0:
        raise ValueError("sigmas must be positive")
    if any(not 0 <= e < 1 for e in assumed_epsilons):
        raise ValueError("epsilons must be in [0, 1)")
    if assumed_n < 1 or assumed_target_sigma_m <= 0:
        raise ValueError("n and target sigma must be positive")
    if not 0 <= assumed_target_epsilon < 1:
        raise ValueError("target epsilon must be in [0, 1)")

    def mean_sd(eps: float, n: float) -> float:
        var = (1 - eps) * assumed_sigma0_m ** 2 + eps * assumed_sigma1_m ** 2
        return math.sqrt(var / n)

    def median_sd(eps: float, n: float) -> float:
        f0 = ((1 - eps) / (math.sqrt(2 * math.pi) * assumed_sigma0_m)
              + eps / (math.sqrt(2 * math.pi) * assumed_sigma1_m))
        return math.sqrt(1.0 / (4 * n * f0 ** 2))

    rows = []
    for eps in assumed_epsilons:
        m, md = mean_sd(eps, assumed_n), median_sd(eps, assumed_n)
        rows.append({
            "assumed_epsilon": eps,
            "mean_sigma_m": round(m, 4),
            "median_sigma_m": round(md, 4),
            "mean_over_median_ratio": round(m / md, 4),
        })
    lo, hi = 0.0, 0.5
    for _ in range(80):
        mid = (lo + hi) / 2
        if mean_sd(mid, assumed_n) < median_sd(mid, assumed_n):
            lo = mid
        else:
            hi = mid
    return {
        "rows": rows,
        "crossover_epsilon": round(lo, 4),
        "clean_median_penalty_ratio": round(
            median_sd(0.0, assumed_n) / mean_sd(0.0, assumed_n), 4),
        "n_for_target_by_mean": math.ceil(
            (mean_sd(assumed_target_epsilon, 1) / assumed_target_sigma_m) ** 2),
        "n_for_target_by_median": math.ceil(
            (median_sd(assumed_target_epsilon, 1) / assumed_target_sigma_m) ** 2),
        "single_outlier_mean_bias_n5_m": round(assumed_outlier_m / 5, 4),
        "single_outlier_mean_bias_n25_m": round(assumed_outlier_m / 25, 4),
    }


def magnetic_declination_sensitivity(
    assumed_declinations_deg: tuple[float, ...] = (1.0, 5.0, 10.0, 20.0),
    assumed_residuals_deg: tuple[float, ...] = (0.5, 1.0, 2.0),
    assumed_budgets_m: tuple[float, ...] = (10.0, 30.0),
    assumed_secular_rates_deg_per_year: tuple[float, ...] = (0.1, 0.2),
    assumed_gradient_deg_per_200km: float = 1.0,
    assumed_gradient_offsets_km: tuple[float, ...] = (10.0, 50.0, 100.0),
    assumed_inclination_deg: float = 35.0,
    assumed_tilts_deg: tuple[float, ...] = (2.0, 5.0, 10.0),
) -> dict[str, object]:
    """Magnetic declination: uncorrected compass heading is a bias.

    Exact geometry, not a measurement: a constant heading error theta
    displaces a dead-reckoned track cross-track by d*sin(theta) and
    shortens it along-track by d*(1-cos(theta)). With assumed
    declinations, an assumed 20 degrees already displaces about
    34.20 m cross-track in 100 m travelled and about 342.02 m in
    1,000 m, consuming an assumed 30 m cross-track budget after only
    about 87.7 m; even an assumed 1 degree is about 17.45 m in
    1,000 m. Correction does not end the matter: an assumed 0.5-degree
    residual is still about 8.73 m in 1,000 m (30 m budget after about
    3,438 m), and assumed secular variation of 0.1-0.2 degrees/year
    rebuilds a 0.5-2 degree residual in 5-10 years without an update,
    so a declination model carries epoch and expiry like any other
    assistance data and must be on the device before the crisis. An
    assumed spatial gradient of 1 degree per 200 km leaves an assumed
    0.25-degree residual 50 km from the grid point (about 4.36 m in
    1,000 m). After correction, tilt dominates: in the simplified
    model atan(tan(inclination)*sin(tilt)) with assumed inclination
    35 degrees, an assumed 5-degree handset tilt is about a
    3.49-degree heading error (about 60.91 m in 1,000 m). No value
    here states the real declination anywhere; the pilot obtains the
    current geomagnetic model and declares epoch and validity. Each
    compass layer therefore declares the correction applied (model,
    epoch, validity, offline grid), residual heading error after
    correction, tilt compensation, local magnetic-interference
    calibration, and the correction interval that residual imposes.
    """
    if any(not 0 <= t < 90 for t in assumed_declinations_deg):
        raise ValueError("declinations must be in [0, 90)")
    if any(not 0 < t < 90 for t in assumed_residuals_deg):
        raise ValueError("residuals must be in (0, 90)")
    if any(b <= 0 for b in assumed_budgets_m):
        raise ValueError("budgets must be positive")
    if any(r <= 0 for r in assumed_secular_rates_deg_per_year):
        raise ValueError("secular rates must be positive")
    if assumed_gradient_deg_per_200km < 0 or any(
            o < 0 for o in assumed_gradient_offsets_km):
        raise ValueError("gradient and offsets must be non-negative")
    if not 0 <= assumed_inclination_deg < 90:
        raise ValueError("inclination must be in [0, 90)")
    if any(not 0 <= t < 90 for t in assumed_tilts_deg):
        raise ValueError("tilts must be in [0, 90)")

    def cross(d_m: float, theta_deg: float) -> float:
        return d_m * math.sin(math.radians(theta_deg))

    def dist_to_budget(budget_m: float, theta_deg: float) -> float:
        return budget_m / math.sin(math.radians(theta_deg))

    rows = []
    for theta in assumed_declinations_deg:
        rows.append({
            "assumed_declination_deg": theta,
            "cross_track_100m_m": round(cross(100.0, theta), 4),
            "cross_track_1000m_m": round(cross(1000.0, theta), 4),
            "along_track_shortfall_1000m_m": round(
                1000.0 * (1.0 - math.cos(math.radians(theta))), 4),
            "distance_to_budget_m": {
                str(b): (None if theta == 0 else
                         round(dist_to_budget(b, theta), 4))
                for b in assumed_budgets_m},
        })
    residual_rows = [{
        "assumed_residual_deg": theta,
        "cross_track_1000m_m": round(cross(1000.0, theta), 4),
        "distance_to_30m_budget_m": round(dist_to_budget(30.0, theta), 4),
    } for theta in assumed_residuals_deg]
    secular_rows = [{
        "assumed_rate_deg_per_year": rate,
        "years_to_0p5_deg_residual": round(0.5 / rate, 4),
        "years_to_1_deg_residual": round(1.0 / rate, 4),
        "residual_after_10_years_deg": round(rate * 10.0, 4),
    } for rate in assumed_secular_rates_deg_per_year]
    gradient_rows = []
    for offset in assumed_gradient_offsets_km:
        residual = assumed_gradient_deg_per_200km * offset / 200.0
        gradient_rows.append({
            "assumed_offset_km": offset,
            "residual_deg": round(residual, 4),
            "cross_track_1000m_m": round(cross(1000.0, residual), 4),
        })
    tilt_rows = []
    for tilt in assumed_tilts_deg:
        err = math.degrees(math.atan(
            math.tan(math.radians(assumed_inclination_deg))
            * math.sin(math.radians(tilt))))
        tilt_rows.append({
            "assumed_tilt_deg": tilt,
            "heading_error_deg": round(err, 4),
            "cross_track_1000m_m": round(cross(1000.0, err), 4),
            "distance_to_30m_budget_m": (
                None if err == 0 else round(dist_to_budget(30.0, err), 4)),
        })
    return {"rows": rows, "residual_rows": residual_rows,
            "secular_rows": secular_rows, "gradient_rows": gradient_rows,
            "tilt_rows": tilt_rows}



def barometer_altitude_sensitivity(
    assumed_air_density_kg_m3: float = 1.2,
    assumed_reference_errors_hpa: tuple[float, ...] = (0.1, 1.0, 3.0, 10.0, 30.0),
    assumed_drift_rates_hpa_per_hour: tuple[float, ...] = (0.1, 0.5, 1.0, 2.0),
    assumed_budgets_m: tuple[float, ...] = (3.0, 10.0),
    assumed_column_temperature_error_k: float = 10.0,
    assumed_reference_temperature_k: float = 288.15,
    assumed_height_differences_m: tuple[float, ...] = (30.0, 100.0, 1000.0),
    assumed_indoor_offsets_pa: tuple[float, ...] = (10.0, 25.0, 50.0),
    assumed_horizontal_gradients_hpa_per_100km: tuple[float, ...] = (1.0, 3.0),
    assumed_reference_distances_km: tuple[float, ...] = (10.0, 50.0, 100.0),
    assumed_sensor_noise_pa: float = 5.0,
    assumed_averaged_samples: int = 100,
) -> dict[str, object]:
    """Barometer altitude: calibration age, not sensor noise, is the budget.

    Exact hydrostatic arithmetic, not a measurement: with assumed air
    density 1.2 kg/m3 and g = 9.80665 m/s2, pressure falls about
    11.77 Pa per metre, so an assumed 1 hPa reference-pressure error is
    about 8.50 m of altitude error and an assumed 3 m floor is only
    about 35.3 Pa. A stale reference dominates: assumed errors of
    1/3/10/30 hPa displace altitude by about 8.50/25.49/84.98/254.93 m.
    Calibration therefore expires: at an assumed drift of 0.5 hPa/h an
    assumed 3 m (one-floor) budget lasts about 0.71 h (about 42 min),
    at an assumed 1 hPa/h about 0.35 h (about 21 min), and even at an
    assumed 0.1 hPa/h only about 3.53 h; an assumed 10 m budget lasts
    about 3.3 times longer. An assumed 10 K error in mean column
    temperature scales a height difference by about 3.47% (about
    1.04 m in 30 m, 3.47 m in 100 m, 34.70 m in 1,000 m), so it is
    below one floor inside a building but dominates in relief. Assumed
    indoor pressurization offsets of 10/25/50 Pa displace altitude by
    about 0.85/2.12/4.25 m -- at an assumed 50 Pa, more than one floor,
    so a street calibration does not hold indoors uncorrected. A
    distant reference leaves its own residual: an assumed horizontal
    gradient of 1 hPa per 100 km leaves about 0.85 m using a reference
    10 km away and about 8.50 m at 100 km (about 25.49 m at an assumed
    3 hPa per 100 km). By contrast assumed sensor noise of 5 Pa RMS is
    about 0.42 m per sample and about 0.04 m averaged over an assumed
    100 independent samples: noise is not the bottleneck, reference,
    drift and pressurization are. No value here states any real sensor,
    building or weather regime. Barometric height is therefore only
    published with calibration point and time, a declared maximum age
    per error budget (floor vs relief), reference-pressure source,
    distance and age, assumed column temperature, indoor-pressurization
    treatment, and uncertainty growing with time since calibration;
    floor identification requires recalibration on entry or an indoor
    reference, and absolute height without recent recalibration is a
    wide band, never a point number.
    """
    if assumed_air_density_kg_m3 <= 0:
        raise ValueError("air density must be positive")
    if any(e < 0 for e in assumed_reference_errors_hpa):
        raise ValueError("reference errors must be non-negative")
    if any(r <= 0 for r in assumed_drift_rates_hpa_per_hour):
        raise ValueError("drift rates must be positive")
    if any(b <= 0 for b in assumed_budgets_m):
        raise ValueError("budgets must be positive")
    if assumed_reference_temperature_k <= 0:
        raise ValueError("reference temperature must be positive")
    if any(h < 0 for h in assumed_height_differences_m):
        raise ValueError("height differences must be non-negative")
    if any(o < 0 for o in assumed_indoor_offsets_pa):
        raise ValueError("indoor offsets must be non-negative")
    if any(gr < 0 for gr in assumed_horizontal_gradients_hpa_per_100km):
        raise ValueError("gradients must be non-negative")
    if any(d < 0 for d in assumed_reference_distances_km):
        raise ValueError("reference distances must be non-negative")
    if assumed_sensor_noise_pa < 0 or assumed_averaged_samples < 1:
        raise ValueError("noise must be non-negative and samples at least 1")

    g = 9.80665
    pa_per_m = assumed_air_density_kg_m3 * g
    m_per_hpa = 100.0 / pa_per_m
    reference_rows = [{
        "assumed_reference_error_hpa": e,
        "altitude_error_m": round(e * m_per_hpa, 4),
    } for e in assumed_reference_errors_hpa]
    calibration_rows = []
    for rate in assumed_drift_rates_hpa_per_hour:
        calibration_rows.append({
            "assumed_drift_hpa_per_hour": rate,
            "hours_to_budget": {
                str(b): round(b / (rate * m_per_hpa), 4)
                for b in assumed_budgets_m},
        })
    temperature_rows = [{
        "assumed_height_difference_m": h,
        "altitude_error_m": round(
            h * assumed_column_temperature_error_k
            / assumed_reference_temperature_k, 4),
    } for h in assumed_height_differences_m]
    indoor_rows = [{
        "assumed_indoor_offset_pa": o,
        "altitude_error_m": round(o / pa_per_m, 4),
    } for o in assumed_indoor_offsets_pa]
    distance_rows = []
    for gradient in assumed_horizontal_gradients_hpa_per_100km:
        for distance in assumed_reference_distances_km:
            distance_rows.append({
                "assumed_gradient_hpa_per_100km": gradient,
                "assumed_reference_distance_km": distance,
                "altitude_error_m": round(
                    gradient * distance / 100.0 * m_per_hpa, 4),
            })
    return {
        "pa_per_metre": round(pa_per_m, 4),
        "metres_per_hpa": round(m_per_hpa, 4),
        "reference_rows": reference_rows,
        "calibration_rows": calibration_rows,
        "temperature_rows": temperature_rows,
        "indoor_rows": indoor_rows,
        "distance_rows": distance_rows,
        "sensor_noise_m_per_sample": round(
            assumed_sensor_noise_pa / pa_per_m, 4),
        "sensor_noise_m_averaged": round(
            assumed_sensor_noise_pa / pa_per_m
            / math.sqrt(assumed_averaged_samples), 4),
    }


def aoa_bearing_sensitivity(
    assumed_bearing_errors_deg: tuple[float, ...] = (1.0, 3.0, 5.0, 10.0),
    assumed_distances_m: tuple[float, ...] = (100.0, 300.0, 500.0, 1000.0, 3000.0),
    assumed_cross_track_budget_m: float = 30.0,
    assumed_intersection_angles_deg: tuple[float, ...] = (90.0, 60.0, 30.0, 15.0, 10.0),
    assumed_array_cases: tuple[tuple[float, float], ...] = (
        (900e6, 10.0), (900e6, 20.0), (2.4e9, 10.0)),
    assumed_calibration_bias_deg: float = 2.0,
) -> dict[str, object]:
    """Angle of arrival: angular precision is meaningless without distance.

    Exact geometry under assumed premises, not a measurement: a bearing
    error theta at distance d displaces the fix cross-track by
    d*sin(theta), linear in distance, so an assumed 5-degree error is
    about 8.72 m at an assumed 100 m but about 87.16 m at 1,000 m, and
    an assumed 3 degrees at 500 m is already about 26.17 m. Inverting,
    an assumed 30 m cross-track budget allows a maximum bearing error
    of about 17.46 degrees at 100 m, 5.74 degrees at 300 m, 3.44
    degrees at 500 m, 1.72 degrees at 1,000 m and 0.57 degrees at
    3,000 m -- or, at an assumed 5-degree bearing, a maximum range of
    only about 344 m for that budget. Angle of arrival is therefore a
    short-range or large-array infrastructure layer, not a handset
    layer at kilometres. Two bearings intersect with a 1/sin(phi)
    degradation in the intersection angle phi: assumed phi of
    30/15/10 degrees multiplies the error by about 2.00/3.86/5.76, so
    intersection geometry belongs in the coverage stratum. The array
    aperture behind the angle is itself a constraint under the assumed
    order-of-magnitude model sigma_theta ~ 1/(2*pi*(D/lambda)*
    sqrt(2*SNR)): reaching the assumed 1.72 degrees at an assumed
    900 MHz and assumed 10 dB SNR needs an aperture of about
    1.19 wavelengths, about 0.40 m -- larger than a handset -- while an
    assumed 20 dB SNR needs about 0.12 m and an assumed 2.4 GHz at
    10 dB about 0.15 m; frequency and SNR, not algorithms alone, decide
    handset feasibility. A calibration/orientation bias does not
    average away: an assumed 2-degree bias is about 34.90 m systematic
    at 1,000 m however many samples are averaged. No value here states
    any real array, handset or deployment. Angle of arrival is
    therefore only published with maximum distance per error budget
    (maximum theta), minimum intersection angle between bearings,
    array aperture, SNR and frequency, and calibration bias measured
    per device class; angular precision is never quoted without the
    distance at which it holds.
    """
    if any(t < 0 for t in assumed_bearing_errors_deg):
        raise ValueError("bearing errors must be non-negative")
    if any(d <= 0 for d in assumed_distances_m):
        raise ValueError("distances must be positive")
    if assumed_cross_track_budget_m <= 0:
        raise ValueError("cross-track budget must be positive")
    if any(not 0 < p <= 90 for p in assumed_intersection_angles_deg):
        raise ValueError("intersection angles must be in (0, 90]")
    if any(f <= 0 for f, _ in assumed_array_cases):
        raise ValueError("frequencies must be positive")
    if assumed_calibration_bias_deg < 0:
        raise ValueError("calibration bias must be non-negative")

    cross_track_rows = []
    for theta in assumed_bearing_errors_deg:
        cross_track_rows.append({
            "assumed_bearing_error_deg": theta,
            "cross_track_error_m": {
                str(d): round(d * math.sin(math.radians(theta)), 4)
                for d in assumed_distances_m},
            "max_distance_for_budget_m": round(
                assumed_cross_track_budget_m
                / math.sin(math.radians(theta)), 4) if theta > 0 else None,
        })
    budget_rows = [{
        "assumed_distance_m": d,
        "max_bearing_error_deg": round(math.degrees(
            math.asin(min(1.0, assumed_cross_track_budget_m / d))), 4),
    } for d in assumed_distances_m]
    intersection_rows = [{
        "assumed_intersection_angle_deg": phi,
        "error_multiplier": round(1.0 / math.sin(math.radians(phi)), 4),
    } for phi in assumed_intersection_angles_deg]
    # Aperture for the tightest budget row (largest assumed distance
    # within 1,000 m if present, else the largest distance).
    reference_distance = max(
        (d for d in assumed_distances_m if d <= 1000.0),
        default=max(assumed_distances_m))
    sigma_rad = math.asin(min(
        1.0, assumed_cross_track_budget_m / reference_distance))
    array_rows = []
    for freq, snr_db in assumed_array_cases:
        wavelength = SPEED_OF_LIGHT_M_S / freq
        snr = 10 ** (snr_db / 10.0)
        aperture_wavelengths = 1.0 / (
            2 * math.pi * sigma_rad * math.sqrt(2 * snr))
        array_rows.append({
            "assumed_frequency_hz": freq,
            "assumed_snr_db": snr_db,
            "wavelength_m": round(wavelength, 4),
            "aperture_wavelengths": round(aperture_wavelengths, 4),
            "aperture_m": round(aperture_wavelengths * wavelength, 4),
        })
    return {
        "cross_track_rows": cross_track_rows,
        "budget_rows": budget_rows,
        "intersection_rows": intersection_rows,
        "array_reference_distance_m": reference_distance,
        "array_rows": array_rows,
        "calibration_bias_cross_track_m": {
            str(d): round(
                d * math.sin(math.radians(assumed_calibration_bias_deg)), 4)
            for d in assumed_distances_m},
    }



def rssi_ranging_sensitivity(
    assumed_exponents: tuple[float, ...] = (2.0, 3.0, 4.0),
    assumed_sigmas_db: tuple[float, ...] = (3.0, 6.0, 10.0),
    assumed_distances_m: tuple[float, ...] = (100.0, 1000.0),
    assumed_calibration_offset_db: float = 3.0,
    assumed_exponent_mismatch_cases: tuple[tuple[float, float], ...] = (
        (3.0, 2.0), (2.0, 3.0)),
    assumed_distance_ratios: tuple[float, ...] = (10.0, 100.0),
    assumed_factor_budget: float = 1.3,
    assumed_averaging_sigma_db: float = 6.0,
    assumed_averaged_sigma_db: float = 1.0,
) -> dict[str, object]:
    """RSSI ranging: the error is multiplicative, not additive in metres.

    Exact arithmetic under the assumed log-distance model
    P = P0 - 10*n*log10(d/d0) + X, with X Gaussian of assumed sigma
    in dB and assumed exponent n; sigmas and exponents are stated
    sensitivity premises, not data about any handset, operator or
    real environment. A sigma in dB becomes a factor in distance,
    10**(sigma/(10*n)): at assumed n = 2, assumed sigma of 3/6/10 dB
    gives a 1-sigma factor of about 1.4125/1.9953/3.1623, so an
    assumed sigma of 6 dB puts the 1-sigma estimate at an assumed
    100 m between about 50.12 m and 199.53 m, and at an assumed
    1,000 m between about 501.19 m and 1,995.26 m. RSSI alone
    delivers order of magnitude, not an absolute metre band; any
    metre target must declare the distance at which it holds. A
    larger exponent helps only arithmetically (assumed n = 3 and
    sigma 6 dB: about 1.5849; n = 4: about 1.4125) and high n
    usually arrives with high sigma in the same environment, so
    the two are not chosen separately. The factor-2 tail is wide:
    assumed n = 2 and sigma 6 dB err by more than 2x either way in
    about 31.57% of estimates (sigma 3 dB: about 4.48%; n = 3 and
    sigma 6 dB: about 13.23%), and the mean of estimates in metres
    is biased upward even with symmetric X -- median right, mean
    about 1.2695x at assumed n = 2 and sigma 6 dB, about 1.9401x at
    sigma 10 dB -- so filtering RSSI in metres without correcting
    the lognormal bias pushes the fix systematically away from the
    antennas. Calibration matters as much as noise: an assumed
    3 dB P0 difference between device classes is a systematic
    factor of about 1.4125 at n = 2 (about 1.2589 at n = 3) in
    every measurement from that device, which time averaging does
    not remove; a wrong exponent is worse and grows with distance
    (assumed true n = 3 read as 2 estimates about 3.1623x the true
    distance at assumed d/d0 = 10 and 10x at 100; the inverse
    estimates about 0.4642x at d/d0 = 10), so one national n/P0
    table embeds that error per environment stratum and device
    class. Time averaging has a floor: taking assumed sigma from
    6 dB to 1 dB needs about 36 independent samples (1-sigma
    factor about 1.1220 at n = 2), but shadowing and multipath
    correlated in time and across neighbouring antennas make the
    effective N far smaller than the collected N; standing still,
    the user averages the same local bias forever. For an assumed
    1-sigma factor of at most 1.3, effective sigma must be at most
    about 2.2789 dB at n = 2 (about 3.4183 dB at n = 3) -- that
    measured effective sigma, not the nominal one, is what the
    pilot must demonstrate per stratum. RSSI is therefore used
    only as a weak, relative constraint (near/far, antenna
    ordering, change detection) inside fusion with time-of-flight
    layers, never as a pseudorange with a fixed sigma in metres,
    and every RSSI estimate declares n and P0 per environment
    stratum and device class with its calibration method, measured
    sigma in dB and effective sigma after averaging with declared
    correlation, 1-sigma factor and rate of errors above 2x per
    stratum, lognormal-bias correction or filtering in the log
    domain, and the maximum distance at which the promised metre
    band holds.
    """
    if any(n <= 0 for n in assumed_exponents):
        raise ValueError("exponents must be positive")
    if any(s < 0 for s in assumed_sigmas_db):
        raise ValueError("sigmas must be non-negative")
    if any(d <= 0 for d in assumed_distances_m):
        raise ValueError("distances must be positive")
    if assumed_calibration_offset_db < 0:
        raise ValueError("calibration offset must be non-negative")
    if any(t <= 0 or a <= 0 for t, a in assumed_exponent_mismatch_cases):
        raise ValueError("mismatch exponents must be positive")
    if any(r <= 0 for r in assumed_distance_ratios):
        raise ValueError("distance ratios must be positive")
    if assumed_factor_budget <= 1:
        raise ValueError("factor budget must exceed 1")
    if assumed_averaging_sigma_db < 0 or assumed_averaged_sigma_db <= 0:
        raise ValueError("averaging sigmas must be non-negative/positive")

    def factor(sigma_db: float, n: float) -> float:
        return 10 ** (sigma_db / (10 * n))

    def tail_above_2x(sigma_db: float, n: float) -> float:
        if sigma_db == 0:
            return 0.0
        z = 10 * n * math.log10(2.0) / sigma_db
        return math.erfc(z / math.sqrt(2))

    factor_rows = []
    for n in assumed_exponents:
        for sigma in assumed_sigmas_db:
            f = factor(sigma, n)
            factor_rows.append({
                "assumed_exponent": n,
                "assumed_sigma_db": sigma,
                "one_sigma_factor": round(f, 4),
                "one_sigma_interval_m": {
                    str(d): [round(d / f, 4), round(d * f, 4)]
                    for d in assumed_distances_m},
                "rate_error_above_2x": round(tail_above_2x(sigma, n), 4),
                "mean_bias_factor": round(math.exp(
                    (math.log(10) * sigma / (10 * n)) ** 2 / 2), 4),
            })
    mismatch_rows = [{
        "assumed_true_exponent": true_n,
        "assumed_read_exponent": read_n,
        "estimated_over_true": {
            str(r): round(r ** (true_n / read_n - 1), 4)
            for r in assumed_distance_ratios},
    } for true_n, read_n in assumed_exponent_mismatch_cases]
    return {
        "factor_rows": factor_rows,
        "calibration_offset_factor": {
            str(n): round(factor(assumed_calibration_offset_db, n), 4)
            for n in assumed_exponents},
        "exponent_mismatch_rows": mismatch_rows,
        "independent_samples_to_average": round(
            (assumed_averaging_sigma_db / assumed_averaged_sigma_db) ** 2, 4),
        "averaged_one_sigma_factor": {
            str(n): round(factor(assumed_averaged_sigma_db, n), 4)
            for n in assumed_exponents},
        "max_effective_sigma_db_for_factor_budget": {
            str(n): round(
                10 * n * math.log10(assumed_factor_budget), 4)
            for n in assumed_exponents},
    }


def map_matching_sensitivity(
    assumed_separations_m: tuple[float, ...] = (20.0, 30.0, 50.0),
    assumed_cross_track_sigmas_m: tuple[float, ...] = (5.0, 10.0, 15.0, 30.0),
    assumed_wrong_road_budgets: tuple[float, ...] = (0.01, 0.001),
    assumed_crossing_angles_deg: tuple[float, ...] = (5.0, 10.0, 30.0),
    assumed_lateral_separation_m: float = 30.0,
) -> dict[str, object]:
    """Map matching (snap-to-road): the snap hides error until it jumps.

    Exact arithmetic under a declared model -- Gaussian cross-track
    error of assumed sigma, parallel roads an assumed separation D
    apart, snap to the nearest road -- not a measurement. Separations
    and sigmas are stated sensitivity premises, not data about any
    real street grid or handset. The wrong road is a Gaussian tail,
    P(wrong) = Q(D/(2*sigma)): at an assumed 30 m separation, assumed
    cross-track sigma of 5/10/15 m snaps to the wrong parallel road
    in about 0.13%/6.68%/15.87% of independent fixes, and an assumed
    sigma of 30 m -- the plan's urban target read as a sigma -- errs
    in about 30.85%, little better than a coin in a dense grid.
    Inverting, an assumed wrong-road rate of at most 1% at an assumed
    30 m separation needs cross-track sigma of at most about 6.45 m
    (about 4.85 m for 0.1%; about 10.75 m at an assumed 50 m
    separation for 1%): snap reliability is set by grid spacing
    against sigma, not by the headline accuracy band. The displayed
    error lies both ways: a correct snap shows zero cross-track
    error however large the raw error was, and a wrong snap displaces
    the displayed position by the full separation -- an RMS jump
    contribution D*sqrt(P) of about 7.75 m at assumed D = 30 m and
    sigma = 10 m, larger than the precision the screen suggests.
    Accuracy measured after the snap is accuracy conditioned on
    choosing the right road, and the two must be reported separately.
    The snap does nothing along the road: longitudinal error passes
    through untouched, a displaced map centreline becomes displayed
    bias in full, and an off-road user (pavement, square, inside a
    block) is pulled onto the road, so the displayed error becomes
    the real distance to the road, created by the snap itself.
    Heading disambiguates crossings, not parallels: roads crossing at
    an assumed 10 degrees separate laterally by an assumed 30 m only
    after about 172.76 m travelled (about 344.21 m at 5 degrees,
    60.0 m at 30 degrees), while parallel roads share a heading and
    never separate by heading -- there only smaller cross-track
    sigma, trajectory history or an independent layer resolves them,
    and a trajectory filter inherits the opposite risk of locking
    onto the wrong road and defending it. Every snapped position
    therefore declares the raw position and uncertainty before the
    snap, the chosen road with its probability or margin over the
    second candidate, the minimum grid separation in the stratum,
    the wrong-road rate measured in the pilot per grid stratum
    (dense/parallel/isolated), off-road behaviour and the embedded
    offline map's centreline error; the plan's public metric is never
    collected only over snapped positions, and the pilot reports raw
    and snapped side by side.
    """
    if any(d <= 0 for d in assumed_separations_m):
        raise ValueError("separations must be positive")
    if any(s <= 0 for s in assumed_cross_track_sigmas_m):
        raise ValueError("cross-track sigmas must be positive")
    if any(not 0 < p < 0.5 for p in assumed_wrong_road_budgets):
        raise ValueError("wrong-road budgets must lie in (0, 0.5)")
    if any(not 0 < a <= 90 for a in assumed_crossing_angles_deg):
        raise ValueError("crossing angles must lie in (0, 90]")
    if assumed_lateral_separation_m <= 0:
        raise ValueError("lateral separation must be positive")

    def q(x: float) -> float:
        return 0.5 * math.erfc(x / math.sqrt(2))

    def sigma_max(separation_m: float, budget: float) -> float:
        lo, hi = 0.0, 10.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if q(mid) > budget:
                lo = mid
            else:
                hi = mid
        return separation_m / (2 * (lo + hi) / 2)

    rows = []
    for d in assumed_separations_m:
        for sigma in assumed_cross_track_sigmas_m:
            p = q(d / (2 * sigma))
            rows.append({
                "assumed_separation_m": d,
                "assumed_cross_track_sigma_m": sigma,
                "wrong_road_rate": round(p, 4),
                "wrong_snap_jump_rms_m": round(d * math.sqrt(p), 4),
            })
    return {
        "wrong_road_rows": rows,
        "max_cross_track_sigma_m": {
            str(d): {str(p): round(sigma_max(d, p), 4)
                     for p in assumed_wrong_road_budgets}
            for d in assumed_separations_m},
        "crossing_disambiguation_distance_m": {
            str(a): round(assumed_lateral_separation_m
                          / math.sin(math.radians(a)), 4)
            for a in assumed_crossing_angles_deg},
    }


def step_counting_sensitivity(
    assumed_stride_m: float = 0.75,
    assumed_scale_errors_pct: tuple[float, ...] = (1.0, 2.0, 5.0, 10.0),
    assumed_budgets_m: tuple[float, ...] = (30.0, 5.0),
    assumed_step_cv_pct: float = 5.0,
    assumed_step_counts: tuple[int, ...] = (1_000, 10_000),
    assumed_calibration_se_pct: tuple[float, ...] = (0.5, 0.2),
    assumed_false_steps_per_min: tuple[float, ...] = (1.0, 2.0),
    assumed_heading_errors_deg: tuple[float, ...] = (1.0, 3.0),
    assumed_combined_scale_pct: float = 2.0,
) -> dict[str, object]:
    """Step counting between fixes: systematic stride error dominates.

    Exact arithmetic under stated premises, not a measurement: an
    assumed stride, assumed scale errors, budgets, step-to-step
    coefficient of variation, calibration targets, false-step rates
    and heading errors -- no value states any real handset or person.
    A stride wrong by an assumed 1/2/5/10% consumes an assumed 30 m
    budget after about 3,000/1,500/600/300 m travelled (an assumed
    5 m allocation after 500/250/100/50 m), even with perfect step
    detection: uncalibrated step bridging is measured in hundreds of
    metres, not kilometres. Step-to-step randomness is the minor
    term: an assumed 5% coefficient of variation gives sigma of only
    about 1.19 m over an assumed 1,000 steps (750 m) and 3.75 m over
    10,000 steps (7,500 m), growing with the square root of the step
    count, while an assumed 5% systematic error over the same 750 m
    is already 37.5 m, over 30 times larger; smoothing steps does
    not repair a wrong scale. Missed or extra steps at a constant
    rate are the identical scale error -- missing an assumed 1% of
    steps is a stride 1% short -- so detection rate and stride are
    one scale parameter and calibrating one without measuring the
    other does not close the budget. Calibration is cheap against
    randomness and expensive against context: at assumed 5% CV,
    estimating mean stride to an assumed 0.5% standard error needs
    about 100 steps (75 m of known course) and 0.2% about 625 steps
    (468.75 m), but a context change after calibration -- speed,
    slope, load, footwear, surface, where the handset is carried --
    shifts the whole mean stride, and an assumed 10% shift returns
    the 30 m budget to about 300 m, annulling the calibration; the
    valid parameter is per context, not per person. False steps
    while stationary drift without displacement: an assumed
    1 false step/min moves the position about 45 m/h along the
    current heading, 2/min about 90 m/h, so queues and waiting
    become phantom motion without stillness detection. Combined
    with heading in root-sum-square, assumed 2% scale with 1 degree
    consumes 30 m after about 1,130.17 m -- consistent with the
    plan's dead-reckoning model -- and with 3 degrees after about
    535.24 m: step counting does not relax the correction interval,
    it explains it from inside. The step bridge therefore declares,
    per device class, calibrated stride and its calibration context,
    missed/extra-step rate measured in the pilot, stillness
    detection with residual false-step rate, maximum bridge distance
    per budget derived from the systematic term (never the random
    term), and calibration invalidation on context change; displayed
    uncertainty grows linearly with distance since the last fix at
    the declared scale coefficient, never as a square-root-of-N
    sigma alone, which understates the dominant error.
    """
    if assumed_stride_m <= 0:
        raise ValueError("stride must be positive")
    if any(e <= 0 for e in assumed_scale_errors_pct):
        raise ValueError("scale errors must be positive")
    if any(b <= 0 for b in assumed_budgets_m):
        raise ValueError("budgets must be positive")
    if assumed_step_cv_pct <= 0 or any(n <= 0 for n in assumed_step_counts):
        raise ValueError("step CV and counts must be positive")
    if any(se <= 0 for se in assumed_calibration_se_pct):
        raise ValueError("calibration standard errors must be positive")
    if any(r < 0 for r in assumed_false_steps_per_min):
        raise ValueError("false-step rates must be non-negative")
    if any(h < 0 for h in assumed_heading_errors_deg):
        raise ValueError("heading errors must be non-negative")
    if assumed_combined_scale_pct <= 0:
        raise ValueError("combined scale error must be positive")
    rows = []
    for pct in assumed_scale_errors_pct:
        row = {"assumed_scale_error_pct": pct}
        for budget in assumed_budgets_m:
            row[f"distance_to_{budget:g}m_budget_m"] = round(
                budget / (pct / 100.0), 4)
        rows.append(row)
    return {
        "systematic_scale_rows": rows,
        "random_sigma_m": {
            str(n): round(assumed_step_cv_pct / 100.0 * assumed_stride_m
                          * math.sqrt(n), 4)
            for n in assumed_step_counts},
        "calibration_steps": {
            str(se): round((assumed_step_cv_pct / se) ** 2, 4)
            for se in assumed_calibration_se_pct},
        "calibration_course_m": {
            str(se): round((assumed_step_cv_pct / se) ** 2
                           * assumed_stride_m, 4)
            for se in assumed_calibration_se_pct},
        "stationary_false_drift_m_per_h": {
            str(r): round(r * 60.0 * assumed_stride_m, 4)
            for r in assumed_false_steps_per_min},
        "combined_scale_heading_distance_to_30m_m": {
            str(h): round(30.0 / math.hypot(
                assumed_combined_scale_pct / 100.0, math.radians(h)), 4)
            for h in assumed_heading_errors_deg},
    }


def inertial_bias_sensitivity(
    assumed_accel_biases_mg: tuple[float, ...] = (0.1, 1.0, 10.0),
    assumed_tilt_errors_deg: tuple[float, ...] = (0.05, 0.1, 0.5, 1.0),
    assumed_gyro_biases_deg_per_h: tuple[float, ...] = (1.0, 10.0, 100.0),
    assumed_speeds_m_s: tuple[float, ...] = (1.4, 30.0),
    assumed_budgets_m: tuple[float, ...] = (30.0, 5.0),
    assumed_bridge_s: float = 60.0,
    assumed_gravity_m_s2: float = 9.80665,
) -> dict[str, object]:
    """Inertial bias between fixes grows with t squared, not distance.

    Exact arithmetic under assumed premises, not a measurement: a constant
    accelerometer bias or gravity leakage from residual tilt integrates
    twice, so position error is 0.5*a*t^2 even while stationary in a queue.
    A constant gyro bias makes heading error linear in time and cross-track
    error 0.5*v*bias*t^2, so higher speed shortens the bridge for the same
    sensor. Step counting, map matching and zero-velocity updates are the
    mitigations, not part of this pure-inertial model. No value states any
    real sensor or handset.
    """
    if any(b <= 0 for b in assumed_accel_biases_mg):
        raise ValueError("accelerometer biases must be positive")
    if any(d <= 0 for d in assumed_tilt_errors_deg):
        raise ValueError("tilt errors must be positive")
    if any(b <= 0 for b in assumed_gyro_biases_deg_per_h):
        raise ValueError("gyro biases must be positive")
    if any(v <= 0 for v in assumed_speeds_m_s):
        raise ValueError("speeds must be positive")
    if any(b <= 0 for b in assumed_budgets_m):
        raise ValueError("budgets must be positive")
    if assumed_bridge_s <= 0 or assumed_gravity_m_s2 <= 0:
        raise ValueError("bridge time and gravity must be positive")
    g = assumed_gravity_m_s2
    accel_rows = []
    for mg in assumed_accel_biases_mg:
        a = mg * 1e-3 * g
        row = {"assumed_accel_bias_mg": mg,
               "error_at_bridge_m": round(0.5 * a * assumed_bridge_s ** 2, 4)}
        for budget in assumed_budgets_m:
            row[f"time_to_{budget:g}m_budget_s"] = round(
                math.sqrt(2 * budget / a), 4)
        accel_rows.append(row)
    tilt_rows = []
    for deg in assumed_tilt_errors_deg:
        a = g * math.sin(math.radians(deg))
        tilt_rows.append({
            "assumed_tilt_error_deg": deg,
            "equivalent_bias_mg": round(a / g * 1000.0, 4),
            "error_at_bridge_m": round(0.5 * a * assumed_bridge_s ** 2, 4),
            "time_to_30m_budget_s": round(math.sqrt(60.0 / a), 4)})
    gyro_rows = []
    for bias in assumed_gyro_biases_deg_per_h:
        row = {"assumed_gyro_bias_deg_per_h": bias,
               "heading_error_10min_deg": round(bias / 6.0, 4)}
        for v in assumed_speeds_m_s:
            row[f"time_to_30m_at_{v:g}_m_s_s"] = round(
                math.sqrt(60.0 / (v * math.radians(bias / 3600.0))), 4)
        gyro_rows.append(row)
    return {
        "accelerometer_bias_rows": accel_rows,
        "tilt_leakage_rows": tilt_rows,
        "gyro_bias_rows": gyro_rows,
        "doubling_time_error_factor": 4.0,
    }

def atmospheric_noise_sensitivity(
    assumed_fa_db: tuple[float, ...] = (0.0, 20.0, 40.0, 60.0),
    assumed_swings_db: tuple[float, ...] = (10.0, 20.0),
    assumed_blanking_fractions: tuple[float, ...] = (0.01, 0.10, 0.50),
    assumed_cn0_db_hz: float = 35.0,
    assumed_bandwidth_hz: float = 20_000.0,
    assumed_t0_k: float = 290.0,
    assumed_path_loss_exponent: float = 3.5,
) -> dict[str, object]:
    """External noise above kT, not the thermal floor, sizes the long-wave layer.

    Exact arithmetic under assumed premises, not a measurement: Fa is the
    assumed external noise in dB above k*T0 (k exact in the SI), so the
    required received power for an assumed C/N0 target rises by Fa, free-space
    range falls by 10^(-Fa/20) and site count for the same area rises by the
    same factor as power. A seasonal/hourly Fa swing moves power and sites by
    10^(swing/10) in free space, and impulsive-noise blanking of a fraction f
    costs -10*log10(1-f) dB of integration. No value states any real band,
    site, season or Brazilian measurement; the model is stationary Gaussian
    noise plus ideal blanking, which real impulsive noise can degrade further.
    """
    if any(fa < 0 for fa in assumed_fa_db):
        raise ValueError("Fa values must be non-negative")
    if any(sw <= 0 for sw in assumed_swings_db):
        raise ValueError("Fa swings must be positive")
    if any(not 0 <= f < 1 for f in assumed_blanking_fractions):
        raise ValueError("blanking fractions must be in [0, 1)")
    if assumed_bandwidth_hz <= 0 or assumed_t0_k <= 0:
        raise ValueError("bandwidth and T0 must be positive")
    if assumed_path_loss_exponent <= 0:
        raise ValueError("path-loss exponent must be positive")
    kt0 = 10 * math.log10(1.380649e-23 * assumed_t0_k / 1e-3)
    fa_rows = []
    for fa in assumed_fa_db:
        n0 = kt0 + fa
        range_fs = 10 ** (-fa / 20)
        range_exp = 10 ** (-fa / (10 * assumed_path_loss_exponent))
        fa_rows.append({
            "assumed_fa_db": fa,
            "noise_density_dbm_hz": round(n0, 4),
            "required_power_dbm": round(n0 + assumed_cn0_db_hz, 4),
            "power_factor_vs_thermal": round(10 ** (fa / 10), 4),
            "free_space_range_factor": round(range_fs, 6),
            "free_space_site_factor": round(range_fs ** -2, 4),
            "exponent_range_factor": round(range_exp, 6),
            "exponent_site_factor": round(range_exp ** -2, 4),
            "total_noise_in_bandwidth_dbm": round(
                n0 + 10 * math.log10(assumed_bandwidth_hz), 4),
        })
    swing_rows = [{
        "assumed_swing_db": sw,
        "power_factor": round(10 ** (sw / 10), 4),
        "free_space_range_factor": round(10 ** (-sw / 20), 6),
        "free_space_site_factor": round(10 ** (sw / 10), 4),
    } for sw in assumed_swings_db]
    blanking_rows = [{
        "assumed_blanked_fraction": f,
        "integration_loss_db": round(-10 * math.log10(1 - f), 4) if f else 0.0,
        "time_factor_to_compensate": round(1 / (1 - f), 4),
    } for f in assumed_blanking_fractions]
    return {
        "kt0_dbm_hz": round(kt0, 4),
        "fa_rows": fa_rows,
        "swing_rows": swing_rows,
        "blanking_rows": blanking_rows,
    }


def eloran_antenna_efficiency_sensitivity(
    assumed_freq_hz: float = 100_000.0,
    assumed_heights_m: tuple[float, ...] = (100.0, 200.0, 300.0),
    assumed_loss_ohms: tuple[float, ...] = (1.0, 2.0, 5.0),
    assumed_radiated_w: float = 100_000.0,
    assumed_mobile_freqs_hz: tuple[float, ...] = (900e6, 3_500e6),
    assumed_resonant_rr_ohm: float = 36.5,
) -> dict[str, object]:
    """The electrically short long-wave antenna sizes the site, not the mast.

    Exact arithmetic under assumed premises, not a measurement or an antenna
    design: short monopole over perfect ground, radiation resistance
    Rr = 40*pi^2*(h/lambda)^2 ohm with triangular current (no top loading)
    and exactly 4x that, 160*pi^2*(h/lambda)^2, with ideal top loading
    (uniform current); efficiency = Rr/(Rr + assumed loss resistance).
    Perfect ground and ideal top loading are optimistic ceilings; real losses
    (finite ground, tuning coil, insulators, corona) are compressed into the
    assumed loss resistance. Ground-system radius equal to mast height is
    assumed geometry for scale, not an engineering standard. No value states
    any real site, transmitter or network.
    """
    if assumed_freq_hz <= 0 or assumed_radiated_w <= 0:
        raise ValueError("frequency and radiated power must be positive")
    if any(h <= 0 for h in assumed_heights_m):
        raise ValueError("heights must be positive")
    if any(loss < 0 for loss in assumed_loss_ohms):
        raise ValueError("loss resistances must be non-negative")
    if any(f <= 0 for f in assumed_mobile_freqs_hz):
        raise ValueError("mobile frequencies must be positive")
    if assumed_resonant_rr_ohm <= 0:
        raise ValueError("resonant radiation resistance must be positive")
    c = 299_792_458.0
    wavelength = c / assumed_freq_hz
    rows = []
    for h in assumed_heights_m:
        for top in (False, True):
            coefficient = 160.0 if top else 40.0
            rr = coefficient * math.pi ** 2 * (h / wavelength) ** 2
            row = {
                "assumed_height_m": h,
                "height_fraction_of_wavelength": round(h / wavelength, 6),
                "ideal_top_loading": top,
                "radiation_resistance_ohm": round(rr, 4),
                "base_current_rms_a": round(math.sqrt(assumed_radiated_w / rr), 4),
                "ground_area_ha_radius_equals_height": round(
                    math.pi * h ** 2 / 10_000.0, 4),
            }
            for loss in assumed_loss_ohms:
                eff = rr / (rr + loss)
                row[f"efficiency_loss_{loss:g}_ohm"] = round(eff, 6)
                row[f"input_kw_loss_{loss:g}_ohm"] = round(
                    assumed_radiated_w / eff / 1000.0, 4)
            rows.append(row)
    mobile_rows = [{
        "assumed_freq_hz": f,
        "quarter_wavelength_cm": round(c / f / 4.0 * 100.0, 4),
        "efficiency_at_assumed_2_ohm_loss": round(
            assumed_resonant_rr_ohm / (assumed_resonant_rr_ohm + 2.0), 6),
    } for f in assumed_mobile_freqs_hz]
    return {
        "wavelength_m": round(wavelength, 4),
        "quarter_wavelength_m": round(wavelength / 4.0, 4),
        "rows": rows,
        "mobile_contrast_rows": mobile_rows,
    }


def seasonal_remeasurement_sensitivity(
    assumed_paired_sd_ns: tuple[float, ...] = (10.0, 20.0, 50.0),
    assumed_shifts_ns: tuple[float, ...] = (5.0, 10.0, 20.0),
    assumed_alpha: float = 0.05,
    assumed_power: float = 0.80,
    assumed_point_sigma_ns: float = 20.0,
    assumed_correlations: tuple[float, ...] = (0.0, 0.5, 0.8, 0.9),
    assumed_reference_shift_ns: float = 10.0,
    assumed_strata: int = 20,
    assumed_attrition_fraction: float = 0.20,
) -> dict[str, object]:
    """Seasonal re-measurement is a paired design, or it is anecdote.

    Exact normal-approximation arithmetic under assumed premises, not a
    field result: the same calibration points are measured in two seasons
    and the paired difference at each point has assumed standard deviation
    sigma_d. Detecting a mean seasonal shift delta (two-sided alpha,
    stated power) needs n = ((z(1-alpha/2) + z(power)) * sigma_d / delta)^2
    paired points, rounded up. Pairing pays through correlation rho between
    seasons at the same point: sigma_d = sigma * sqrt(2 * (1 - rho)) for
    per-season point sigma, so re-measuring different points each season
    (rho = 0) needs about twice the points per season of the paired design
    at rho = 0.5 and far more than at high rho. Testing many strata at
    alpha each manufactures false alarms, so a Bonferroni row prices the
    correction; assumed attrition inflates the points to recruit, not the
    points to analyse. A mean shift near zero does not prove stability:
    point shifts of opposite sign cancel in the mean while each point is
    wrong, so the protocol must also publish the distribution (RMS and
    percentiles) of paired differences. No value states any real Brazilian
    seasonal shift, noise or site; sigma_d and rho are premises the pilot
    must measure per stratum.
    """
    if any(sd <= 0 for sd in assumed_paired_sd_ns):
        raise ValueError("paired standard deviations must be positive")
    if any(shift <= 0 for shift in assumed_shifts_ns):
        raise ValueError("shifts must be positive")
    if not (0 < assumed_alpha < 1) or not (0 < assumed_power < 1):
        raise ValueError("alpha and power must be between 0 and 1")
    if assumed_point_sigma_ns <= 0 or assumed_reference_shift_ns <= 0:
        raise ValueError("point sigma and reference shift must be positive")
    if any(not (-1 < rho < 1) for rho in assumed_correlations):
        raise ValueError("correlations must be between -1 and 1")
    if assumed_strata < 1:
        raise ValueError("strata must be at least 1")
    if not (0 <= assumed_attrition_fraction < 1):
        raise ValueError("attrition fraction must be in [0, 1)")
    normal = statistics.NormalDist()
    z_alpha = normal.inv_cdf(1 - assumed_alpha / 2)
    z_power = normal.inv_cdf(assumed_power)
    factor = z_alpha + z_power
    c_m_per_ns = 299_792_458.0 * 1e-9
    rows = []
    for sd in assumed_paired_sd_ns:
        for shift in assumed_shifts_ns:
            n = math.ceil((factor * sd / shift) ** 2)
            rows.append({
                "assumed_paired_sd_ns": sd,
                "assumed_shift_ns": shift,
                "shift_range_equivalent_m": round(shift * c_m_per_ns, 4),
                "paired_points_required": n,
                "points_to_recruit_with_attrition": math.ceil(
                    n / (1 - assumed_attrition_fraction)),
            })
    correlation_rows = []
    for rho in assumed_correlations:
        sigma_d = assumed_point_sigma_ns * math.sqrt(2 * (1 - rho))
        correlation_rows.append({
            "assumed_correlation": rho,
            "paired_sd_ns": round(sigma_d, 4),
            "paired_points_for_reference_shift": math.ceil(
                (factor * sigma_d / assumed_reference_shift_ns) ** 2),
        })
    z_bonferroni = normal.inv_cdf(1 - assumed_alpha / (2 * assumed_strata))
    return {
        "z_alpha": round(z_alpha, 6),
        "z_power": round(z_power, 6),
        "combined_factor": round(factor, 6),
        "rows": rows,
        "correlation_rows": correlation_rows,
        "unpaired_points_per_season_reference": math.ceil(
            2 * (factor * assumed_point_sigma_ns
                 / assumed_reference_shift_ns) ** 2),
        "false_alarm_probability_any_stratum": round(
            1 - (1 - assumed_alpha) ** assumed_strata, 6),
        "bonferroni_z": round(z_bonferroni, 6),
        "bonferroni_sample_factor": round(
            ((z_bonferroni + z_power) / factor) ** 2, 6),
        "minimum_detectable_shift_ns_at_25_points_sd20": round(
            factor * 20.0 / math.sqrt(25), 4),
        "minimum_detectable_shift_ns_at_100_points_sd20": round(
            factor * 20.0 / math.sqrt(100), 4),
    }


def brazilian_pricing_uncertainty_sensitivity(
    assumed_log_sigmas: tuple[float, ...] = (0.2, 0.4, 0.6),
    assumed_sites: int = 25,
    assumed_reference_log_sigma: float = 0.4,
    assumed_correlations: tuple[float, ...] = (0.0, 0.25, 0.5, 0.8, 1.0),
    assumed_imported_shares: tuple[float, ...] = (0.3, 0.6, 0.9),
    assumed_depreciations: tuple[float, ...] = (0.2, 0.5),
    assumed_included_tax_fractions: tuple[float, ...] = (0.1, 0.25, 0.4),
    assumed_monthly_escalations: tuple[float, ...] = (0.005, 0.01),
    assumed_delay_months: tuple[int, ...] = (12, 24),
) -> dict[str, object]:
    """Brazilian pricing is an uncertainty statement, not a point quote.

    Exact arithmetic under assumed premises on a normalised median site
    cost of 1, not a Brazilian price: no value states any real quote,
    tax rate, exchange rate or escalation. A lognormal cost with assumed
    log-sigma s has mean exp(s^2/2) above its median and P80/P90 at
    exp(z*s), so budgeting the median (or a single point quote read as
    the median) underfunds by construction. Across assumed sites the
    coefficient of variation of the total only diversifies the
    independent part: with common-factor correlation rho it is
    CV_site * sqrt((1 + (N-1)*rho)/N), so shared drivers (currency,
    taxes, logistics, a single supplier) keep portfolio contingency
    high no matter how many sites are averaged. Currency exposure is
    linear in the assumed imported share, an assumed tax fraction
    included in the gross price grosses up as 1/(1-t) (not 1+t), and
    assumed monthly escalation compounds over quote-to-contract delay.
    The national study must therefore price each item as a distribution
    (median, log-sigma, P80) with imported share, tax treatment,
    quote validity and the common-factor correlation stated, and hold
    contingency at portfolio level against the correlated part.
    """
    if any(s <= 0 for s in assumed_log_sigmas):
        raise ValueError("log sigmas must be positive")
    if assumed_sites < 1 or assumed_reference_log_sigma <= 0:
        raise ValueError("sites and reference log sigma must be positive")
    if any(not (0 <= rho <= 1) for rho in assumed_correlations):
        raise ValueError("correlations must be in [0, 1]")
    if any(not (0 <= f <= 1) for f in assumed_imported_shares):
        raise ValueError("imported shares must be in [0, 1]")
    if any(d < 0 for d in assumed_depreciations):
        raise ValueError("depreciations must be non-negative")
    if any(not (0 <= t < 1) for t in assumed_included_tax_fractions):
        raise ValueError("included tax fractions must be in [0, 1)")
    if any(m < 0 for m in assumed_monthly_escalations):
        raise ValueError("monthly escalations must be non-negative")
    if any(n < 0 for n in assumed_delay_months):
        raise ValueError("delay months must be non-negative")
    normal = statistics.NormalDist()
    z80 = normal.inv_cdf(0.80)
    z90 = normal.inv_cdf(0.90)
    rows = []
    for s in assumed_log_sigmas:
        rows.append({
            "assumed_log_sigma": s,
            "mean_over_median": round(math.exp(s * s / 2), 6),
            "p80_over_median": round(math.exp(z80 * s), 6),
            "p90_over_median": round(math.exp(z90 * s), 6),
            "site_cv": round(math.sqrt(math.exp(s * s) - 1), 6),
        })
    site_cv = math.sqrt(math.exp(assumed_reference_log_sigma ** 2) - 1)
    portfolio_rows = []
    for rho in assumed_correlations:
        cv_total = site_cv * math.sqrt(
            (1 + (assumed_sites - 1) * rho) / assumed_sites)
        portfolio_rows.append({
            "assumed_correlation": rho,
            "portfolio_cv": round(cv_total, 6),
            # Normal approximation to the portfolio P80 over its mean.
            "p80_over_mean_approx": round(1 + z80 * cv_total, 6),
        })
    return {
        "z80": round(z80, 6),
        "z90": round(z90, 6),
        "rows": rows,
        "assumed_sites": assumed_sites,
        "portfolio_rows": portfolio_rows,
        "currency_rows": [
            {"assumed_imported_share": f,
             "assumed_depreciation": d,
             "total_cost_multiplier": round(1 + f * d, 6)}
            for f in assumed_imported_shares
            for d in assumed_depreciations
        ],
        "tax_gross_up_rows": [
            {"assumed_included_tax_fraction": t,
             "gross_over_net": round(1 / (1 - t), 6)}
            for t in assumed_included_tax_fractions
        ],
        "escalation_rows": [
            {"assumed_monthly_escalation": m,
             "assumed_delay_months": n,
             "cost_multiplier": round((1 + m) ** n, 6)}
            for m in assumed_monthly_escalations
            for n in assumed_delay_months
        ],
    }


def delayed_orders_scenario(
    annual_orders: float = 438_900_000.0,
    productivity_loss_fraction: float = 0.25,
    outage_days: float = 1.0,
) -> float:
    """Orders delayed if a fraction of daily delivery capacity is lost.

    The annual order figure is an input, not a prediction. The result is
    a sensitivity calculation: it shows scale, not a forecast.
    """
    if not (0 <= productivity_loss_fraction <= 1):
        raise ValueError("productivity loss must be between 0 and 1")
    return annual_orders / 365.0 * productivity_loss_fraction * outage_days

def eloran_differential_correction_age_sensitivity(
    assumed_stationary_sigmas_ns: tuple[float, ...] = (25.0, 50.0, 100.0),
    assumed_correlation_times_hours: tuple[float, ...] = (1.0, 6.0, 24.0),
    assumed_ages_minutes: tuple[float, ...] = (1.0, 5.0, 15.0, 60.0, 360.0),
    assumed_residual_budget_ns: float = 20.0,
    assumed_reference_sigma_ns: float = 50.0,
) -> dict[str, object]:
    """A differential correction ages: update cadence is an error term.

    Exact Ornstein-Uhlenbeck arithmetic under assumed premises, not a
    measurement of any Brazilian path: the time-varying part of the
    ground-propagation delay left after the static correction grid is
    modelled with assumed stationary sigma and assumed correlation
    time tau. A receiver that holds the last broadcast correction
    unchanged carries residual sigma * sqrt(2 * (1 - exp(-age/tau))),
    which passes the uncorrected sigma once age exceeds tau * ln(2):
    an old correction held at full weight is worse than none. The
    optimal decay predictor, shrinking the correction toward its mean
    by exp(-age/tau), carries sigma * sqrt(1 - exp(-2*age/tau)) and
    never exceeds the uncorrected sigma. Inverting both against an
    assumed residual budget gives the maximum correction age -- hence
    the broadcast interval plus latency the protocol must guarantee --
    as a function of premises the pilot must measure per path class,
    biome and season. No value states any real delay, correlation
    time or update rate.
    """
    if any(s <= 0 for s in assumed_stationary_sigmas_ns):
        raise ValueError("stationary sigmas must be positive")
    if any(t <= 0 for t in assumed_correlation_times_hours):
        raise ValueError("correlation times must be positive")
    if any(a < 0 for a in assumed_ages_minutes):
        raise ValueError("ages must be non-negative")
    if assumed_residual_budget_ns <= 0 or assumed_reference_sigma_ns <= 0:
        raise ValueError("budget and reference sigma must be positive")

    def hold_sigma(sigma: float, tau_h: float, age_min: float) -> float:
        x = (age_min / 60.0) / tau_h
        return sigma * math.sqrt(2.0 * (1.0 - math.exp(-x)))

    def decay_sigma(sigma: float, tau_h: float, age_min: float) -> float:
        x = (age_min / 60.0) / tau_h
        return sigma * math.sqrt(1.0 - math.exp(-2.0 * x))

    rows = []
    for tau in assumed_correlation_times_hours:
        for age in assumed_ages_minutes:
            rows.append({
                "assumed_correlation_time_hours": tau,
                "assumed_age_minutes": age,
                "hold_residual_sigma_ns": round(
                    hold_sigma(assumed_reference_sigma_ns, tau, age), 4),
                "decay_residual_sigma_ns": round(
                    decay_sigma(assumed_reference_sigma_ns, tau, age), 4),
            })
    max_age_rows = []
    budget = assumed_residual_budget_ns
    for sigma in assumed_stationary_sigmas_ns:
        for tau in assumed_correlation_times_hours:
            ratio = budget / sigma
            hold_max = (None if ratio >= math.sqrt(2.0) else
                        -tau * math.log(1.0 - ratio * ratio / 2.0) * 60.0)
            decay_max = (None if ratio >= 1.0 else
                         -0.5 * tau * math.log(1.0 - ratio * ratio) * 60.0)
            max_age_rows.append({
                "assumed_stationary_sigma_ns": sigma,
                "assumed_correlation_time_hours": tau,
                "max_age_hold_minutes": (None if hold_max is None
                                         else round(hold_max, 4)),
                "max_age_decay_minutes": (None if decay_max is None
                                          else round(decay_max, 4)),
            })
    return {
        "assumed_reference_sigma_ns": assumed_reference_sigma_ns,
        "assumed_residual_budget_ns": budget,
        "hold_worse_than_uncorrected_after_tau_fraction": round(
            math.log(2.0), 6),
        "rows": rows,
        "max_age_rows": max_age_rows,
    }

def integrity_time_to_alert_sensitivity(
    assumed_ramp_rates_m_per_s: tuple[float, ...] = (0.05, 0.1, 0.5, 1.0, 5.0),
    assumed_latencies_s: tuple[float, ...] = (6.0, 30.0, 60.0, 300.0),
    assumed_alert_limit_m: float = 30.0,
    assumed_detection_threshold_m: float = 15.0,
    assumed_speeds_m_per_s: tuple[float, ...] = (1.4, 50.0 / 3.6, 250.0 / 3.6),
    assumed_broadcast_intervals_s: tuple[float, ...] = (10.0, 60.0, 300.0),
) -> dict[str, object]:
    """Time-to-alert is an error term: detection is not protection.

    Exact linear-ramp arithmetic under assumed premises, not a claim
    about any real fault, receiver or service: a fault whose position
    error grows at an assumed constant rate crosses an assumed
    detection threshold, and only after an assumed end-to-end latency
    (monitor decision, broadcast wait, receiver application) does the
    user stop trusting the output. The error at alert is therefore
    threshold + rate * latency, and the latency that still respects
    an assumed alert limit is (limit - threshold) / rate. A periodic
    alert message adds its full interval in the worst case, not half
    of it, and during any latency a moving user travels speed *
    latency while the output is already wrong. No value states any
    real fault rate, threshold, limit or latency; the pilot must
    measure the latency chain end to end and declare which ramp
    rates the alert promise covers.
    """
    if any(r <= 0 for r in assumed_ramp_rates_m_per_s):
        raise ValueError("ramp rates must be positive")
    if any(lat < 0 for lat in assumed_latencies_s):
        raise ValueError("latencies must be non-negative")
    if assumed_alert_limit_m <= 0 or assumed_detection_threshold_m < 0:
        raise ValueError("alert limit must be positive, threshold non-negative")
    if assumed_detection_threshold_m >= assumed_alert_limit_m:
        raise ValueError("detection threshold must be below the alert limit")
    if any(v < 0 for v in assumed_speeds_m_per_s):
        raise ValueError("speeds must be non-negative")
    if any(i <= 0 for i in assumed_broadcast_intervals_s):
        raise ValueError("broadcast intervals must be positive")

    rows = []
    for rate in assumed_ramp_rates_m_per_s:
        rows.append({
            "assumed_ramp_rate_m_per_s": rate,
            "seconds_to_detection_threshold": round(
                assumed_detection_threshold_m / rate, 4),
            "max_latency_after_threshold_s": round(
                (assumed_alert_limit_m - assumed_detection_threshold_m)
                / rate, 4),
            "error_at_alert_by_latency_m": {
                str(lat): round(
                    assumed_detection_threshold_m + rate * lat, 4)
                for lat in assumed_latencies_s
            },
        })
    exposure_rows = []
    for speed in assumed_speeds_m_per_s:
        exposure_rows.append({
            "assumed_speed_m_per_s": round(speed, 4),
            "distance_travelled_during_latency_m": {
                str(lat): round(speed * lat, 4)
                for lat in assumed_latencies_s
            },
        })
    broadcast_rows = [{
        "assumed_broadcast_interval_s": interval,
        "mean_wait_s": round(interval / 2.0, 4),
        "worst_case_wait_s": interval,
    } for interval in assumed_broadcast_intervals_s]
    return {
        "assumed_alert_limit_m": assumed_alert_limit_m,
        "assumed_detection_threshold_m": assumed_detection_threshold_m,
        "rows": rows,
        "exposure_rows": exposure_rows,
        "broadcast_rows": broadcast_rows,
    }

def protection_level_sensitivity(
    assumed_sigmas_m: tuple[float, ...] = (3.0, 5.0, 10.0),
    assumed_integrity_risks: tuple[float, ...] = (1e-3, 1e-5, 1e-7, 1e-9),
    assumed_alert_limits_m: tuple[float, ...] = (10.0, 30.0),
    assumed_sigma_underestimation_factors: tuple[float, ...] = (
        1.0, 1.25, 1.5, 2.0),
    assumed_reference_risk: float = 1e-7,
) -> dict[str, object]:
    """A protection level is not an accuracy figure: PL = K * sigma.

    Exact Gaussian-tail arithmetic under assumed premises, not a
    claim about any real service: bounding the probability that the
    true error exceeds the stated bound at an assumed integrity
    risk p needs a multiplier K = Phi^-1(1 - p/2), so the bound the
    user may trust (the protection level) is K times the assumed
    one-sigma error -- about 2.7 times the familiar 95% figure at
    an assumed risk of 1e-7. Availability follows immediately: the
    service is usable only while PL stays below the assumed alert
    limit, i.e. sigma below limit / K. And the tail is fragile:
    if the true sigma is an assumed factor larger than the sigma
    used to size K, the delivered risk is 2*(1 - Phi(K/factor)),
    which grows by orders of magnitude for a modest factor. No
    value states any real sigma, risk or limit; each layer must
    declare PL, alert limit and risk together, overbound its sigma
    per stratum, and declare the service unavailable -- not merely
    less accurate -- when PL exceeds the limit.
    """
    if any(v <= 0 for v in assumed_sigmas_m):
        raise ValueError("sigmas must be positive")
    if any(not 0 < r < 1 for r in assumed_integrity_risks):
        raise ValueError("integrity risks must lie in (0, 1)")
    if any(v <= 0 for v in assumed_alert_limits_m):
        raise ValueError("alert limits must be positive")
    if any(f < 1 for f in assumed_sigma_underestimation_factors):
        raise ValueError("underestimation factors must be >= 1")
    if not 0 < assumed_reference_risk < 1:
        raise ValueError("reference risk must lie in (0, 1)")
    normal = statistics.NormalDist()
    rows = []
    for risk in assumed_integrity_risks:
        k = normal.inv_cdf(1.0 - risk / 2.0)
        rows.append({
            "assumed_integrity_risk": risk,
            "multiplier_k": round(k, 4),
            "protection_level_by_sigma_m": {
                str(sigma): round(k * sigma, 4)
                for sigma in assumed_sigmas_m
            },
            "max_sigma_by_alert_limit_m": {
                str(limit): round(limit / k, 4)
                for limit in assumed_alert_limits_m
            },
        })
    k_ref = normal.inv_cdf(1.0 - assumed_reference_risk / 2.0)
    fragility_rows = []
    for factor in assumed_sigma_underestimation_factors:
        delivered = 2.0 * (1.0 - normal.cdf(k_ref / factor))
        fragility_rows.append({
            "assumed_sigma_underestimation_factor": factor,
            "delivered_risk": delivered,
            "risk_growth_factor": round(
                delivered / assumed_reference_risk, 4),
        })
    return {
        "assumed_reference_risk": assumed_reference_risk,
        "reference_multiplier_k": round(k_ref, 4),
        "p95_multiplier": round(normal.inv_cdf(0.975), 4),
        "protection_to_p95_ratio": round(
            k_ref / normal.inv_cdf(0.975), 4),
        "rows": rows,
        "fragility_rows": fragility_rows,
    }

def continuity_risk_sensitivity(
    assumed_mtbf_hours: tuple[float, ...] = (100.0, 1_000.0, 10_000.0,
                                             100_000.0),
    assumed_operation_hours: tuple[float, ...] = (1.0, 8.0, 24.0, 168.0),
    assumed_continuity_risks: tuple[float, ...] = (1e-2, 1e-3, 1e-4),
    assumed_mttr_hours: float = 1.0,
    assumed_reference_mtbf_hours: float = 1_000.0,
    assumed_reference_operation_hours: float = 24.0,
    assumed_common_cause_fractions: tuple[float, ...] = (0.0, 0.01, 0.1),
) -> dict[str, object]:
    """Availability is not continuity: loss during the operation.

    Exact exponential arithmetic under assumed premises, not a
    claim about any real service: with failures as a Poisson
    process of assumed mean time between failures, the probability
    of losing the service at least once during an assumed
    operation of length T is 1 - exp(-T / MTBF), whatever the
    steady-state availability MTBF / (MTBF + MTTR) says. Inverting
    gives the MTBF a stated continuity risk demands,
    -T / ln(1 - p), about T / p. A second independent layer that
    must also fail inside the same window (no repair credited
    inside it) squares the single-layer loss probability, but an
    assumed common-cause fraction beta of the failure rate puts a
    floor near beta times the single-layer probability that no
    amount of identical redundancy removes. No value states any
    real MTBF, repair time or risk; each layer must declare
    continuity risk per operation length, separately from
    availability, and state what common causes the redundancy
    does and does not cover.
    """
    if any(v <= 0 for v in assumed_mtbf_hours):
        raise ValueError("MTBF values must be positive")
    if any(v <= 0 for v in assumed_operation_hours):
        raise ValueError("operation lengths must be positive")
    if any(not 0 < r < 1 for r in assumed_continuity_risks):
        raise ValueError("continuity risks must lie in (0, 1)")
    if assumed_mttr_hours < 0:
        raise ValueError("MTTR must be non-negative")
    if assumed_reference_mtbf_hours <= 0:
        raise ValueError("reference MTBF must be positive")
    if assumed_reference_operation_hours <= 0:
        raise ValueError("reference operation must be positive")
    if any(not 0 <= b <= 1 for b in assumed_common_cause_fractions):
        raise ValueError("common-cause fractions must lie in [0, 1]")
    rows = []
    for mtbf in assumed_mtbf_hours:
        rows.append({
            "assumed_mtbf_hours": mtbf,
            "availability_at_assumed_mttr": round(
                mtbf / (mtbf + assumed_mttr_hours), 6),
            "loss_probability_by_operation_hours": {
                str(t): 1.0 - math.exp(-t / mtbf)
                for t in assumed_operation_hours
            },
        })
    required_rows = []
    for t in assumed_operation_hours:
        required_rows.append({
            "assumed_operation_hours": t,
            "required_mtbf_hours_by_risk": {
                str(risk): round(-t / math.log(1.0 - risk), 1)
                for risk in assumed_continuity_risks
            },
        })
    p_single = 1.0 - math.exp(
        -assumed_reference_operation_hours
        / assumed_reference_mtbf_hours)
    dual_rows = []
    for beta in assumed_common_cause_fractions:
        dual_rows.append({
            "assumed_common_cause_fraction": beta,
            "dual_layer_loss_probability": (
                beta * p_single + (1.0 - beta) * p_single ** 2),
        })
    return {
        "assumed_mttr_hours": assumed_mttr_hours,
        "assumed_reference_mtbf_hours": assumed_reference_mtbf_hours,
        "assumed_reference_operation_hours":
            assumed_reference_operation_hours,
        "reference_single_layer_loss_probability": p_single,
        "rows": rows,
        "required_rows": required_rows,
        "dual_rows": dual_rows,
    }


def correlated_fusion_sensitivity(
    assumed_sigma1_m: float = 10.0,
    assumed_sigma2_m: float = 20.0,
    assumed_correlations: tuple[float, ...] = (0.0, 0.3, 0.5, 0.8, 0.9),
    assumed_equal_sigma_m: float = 10.0,
) -> dict[str, object]:
    """Fusing correlated layers: naive weights can make it worse.

    Exact two-estimator arithmetic under assumed premises, not a
    claim about any real layer: two unbiased position estimates
    with assumed sigmas and assumed error correlation rho (shared
    transmitter coordinates, shared correction grid, same
    reflection, same map) fuse optimally with weight
    w1 = (sigma2^2 - rho sigma1 sigma2) /
    (sigma1^2 + sigma2^2 - 2 rho sigma1 sigma2). The textbook
    inverse-variance weight assumes rho = 0; under correlation it
    both delivers a larger sigma than it claims and, past a
    computable rho, a larger sigma than the better layer alone.
    The true optimum can demand a negative weight on the worse
    layer, which subtracts the shared error on paper but also
    subtracts that layer's bias and model error, so it is a
    modelling bet, not free accuracy. No value states any real
    sigma or correlation; fusion must declare the measured
    cross-correlation per stratum and the fused sigma it
    actually delivers under it.
    """
    if assumed_sigma1_m <= 0 or assumed_sigma2_m <= 0:
        raise ValueError("sigmas must be positive")
    if assumed_equal_sigma_m <= 0:
        raise ValueError("equal sigma must be positive")
    if any(not -1 < r < 1 for r in assumed_correlations):
        raise ValueError("correlations must lie in (-1, 1)")
    s1, s2 = assumed_sigma1_m, assumed_sigma2_m
    naive_w1 = s2 ** 2 / (s1 ** 2 + s2 ** 2)
    naive_claimed_var = 1.0 / (1.0 / s1 ** 2 + 1.0 / s2 ** 2)
    rows = []
    for rho in assumed_correlations:
        denom = s1 ** 2 + s2 ** 2 - 2 * rho * s1 * s2
        optimal_w1 = (s2 ** 2 - rho * s1 * s2) / denom
        optimal_var = (1 - rho ** 2) * s1 ** 2 * s2 ** 2 / denom
        naive_actual_var = (
            naive_w1 ** 2 * s1 ** 2
            + (1 - naive_w1) ** 2 * s2 ** 2
            + 2 * naive_w1 * (1 - naive_w1) * rho * s1 * s2)
        rows.append({
            "assumed_correlation": rho,
            "optimal_weight_layer1": round(optimal_w1, 6),
            "optimal_weight_layer2": round(1 - optimal_w1, 6),
            "optimal_fused_sigma_m": round(math.sqrt(optimal_var), 6),
            "naive_actual_sigma_m": round(
                math.sqrt(naive_actual_var), 6),
        })
    # rho at which naive fusion stops beating the better layer:
    # naive_actual_var(rho) = min(sigma)^2, linear in rho.
    best_var = min(s1, s2) ** 2
    slope = 2 * naive_w1 * (1 - naive_w1) * s1 * s2
    naive_break_even_rho = (
        (best_var - naive_claimed_var) / slope if slope else None)
    equal_rows = [{
        "assumed_correlation": rho,
        "optimal_fused_sigma_m": round(
            assumed_equal_sigma_m * math.sqrt((1 + rho) / 2), 6),
    } for rho in assumed_correlations]
    return {
        "assumed_sigma1_m": s1,
        "assumed_sigma2_m": s2,
        "naive_weight_layer1": round(naive_w1, 6),
        "naive_claimed_sigma_m": round(math.sqrt(naive_claimed_var), 6),
        "naive_break_even_correlation": (
            round(naive_break_even_rho, 6)
            if naive_break_even_rho is not None else None),
        "rows": rows,
        "assumed_equal_sigma_m": assumed_equal_sigma_m,
        "equal_sigma_rows": equal_rows,
    }


def antenna_lever_arm_sensitivity(
    assumed_lever_arms_m: tuple[float, ...] = (0.3, 1.5, 5.0, 15.0),
    assumed_rotations_deg: tuple[float, ...] = (10.0, 30.0, 90.0, 180.0),
    assumed_budget_m: float = 3.0,
    assumed_baselines_m: tuple[float, ...] = (0.15, 1.0, 5.0, 20.0),
    assumed_antenna_sigmas_m: tuple[float, ...] = (0.1, 1.0),
) -> dict[str, object]:
    """Antenna lever arm: the fix is where the antenna is.

    Exact geometry under assumed premises, not a claim about any
    real device or vehicle: a receiver reports the position of
    its antenna, offset by an assumed lever arm L from the point
    the user cares about (handset in a pocket, antenna on a roof,
    reference point of a vessel). Uncorrected, that offset is a
    bias of exactly L in whatever direction the body faces.
    Rotating the body by an assumed angle moves the reported
    point on a circle: the apparent displacement is
    2 L sin(angle/2), reaching 2L on a half turn, with no radio
    error at all. Correcting with a heading known only to an
    assumed error leaves the same formula with that error in
    place of the rotation, so correction quality is heading
    quality times lever arm. The same geometry prices heading
    from two antennas: differencing two positions of assumed
    sigma over an assumed baseline B gives heading sigma
    sqrt(2) sigma / B radians, so a handset-sized baseline
    cannot supply heading at metre-class sigma. No value states
    any real lever arm, heading or sigma; each layer must
    declare its reference point, lever arm and heading source
    before its accuracy describes the user's point.
    """
    if any(l <= 0 for l in assumed_lever_arms_m):
        raise ValueError("lever arms must be positive")
    if any(not 0 < a <= 180 for a in assumed_rotations_deg):
        raise ValueError("rotations must lie in (0, 180]")
    if assumed_budget_m <= 0:
        raise ValueError("budget must be positive")
    if any(b <= 0 for b in assumed_baselines_m):
        raise ValueError("baselines must be positive")
    if any(sg <= 0 for sg in assumed_antenna_sigmas_m):
        raise ValueError("antenna sigmas must be positive")
    rows = []
    for lever in assumed_lever_arms_m:
        rows.append({
            "assumed_lever_arm_m": lever,
            "uncorrected_bias_m": lever,
            "apparent_displacement_m": {
                str(int(a)): round(
                    2 * lever * math.sin(math.radians(a) / 2), 6)
                for a in assumed_rotations_deg},
        })
    max_lever = {
        str(int(a)): round(
            assumed_budget_m
            / (2 * math.sin(math.radians(a) / 2)), 6)
        for a in assumed_rotations_deg}
    heading_rows = [{
        "assumed_baseline_m": base,
        "heading_sigma_deg": {
            str(sg): round(math.degrees(
                math.sqrt(2) * sg / base), 6)
            for sg in assumed_antenna_sigmas_m},
    } for base in assumed_baselines_m]
    return {
        "assumed_budget_m": assumed_budget_m,
        "rows": rows,
        "max_lever_arm_for_budget_m": max_lever,
        "dual_antenna_heading_rows": heading_rows,
    }


def radial_error_metric_sensitivity(
    assumed_headline_m: float = 30.0,
) -> dict[str, object]:
    """Radial error metrics: "30 m accuracy" is not a number.

    Exact Rayleigh arithmetic under stated premises, not a claim
    about any real layer: if the two horizontal error components
    are independent Gaussians with the same assumed per-axis
    sigma, the radial error is Rayleigh distributed and every
    common headline metric is a fixed multiple of that sigma --
    mean sqrt(pi/2), median (CEP50) sqrt(2 ln 2), RMS (DRMS)
    sqrt(2), P80 sqrt(-2 ln 0.2), P95 sqrt(-2 ln 0.05), 2DRMS
    2 sqrt(2). The same assumed headline therefore describes
    very different services depending on which metric it names,
    and a radius of one per-axis sigma contains only about
    39.35% of fixes, not 68%. These conversions hold only under
    the isotropic Gaussian premise: anisotropic geometry (a
    narrow sector) or heavy tails break every factor, so the
    pilot must publish empirical percentiles per stratum and
    never convert a vendor headline by table alone. No value
    states any real accuracy.
    """
    if assumed_headline_m <= 0:
        raise ValueError("headline must be positive")
    factors = {
        "per_axis_sigma": 1.0,
        "mean_radial": math.sqrt(math.pi / 2),
        "median_cep50": math.sqrt(2 * math.log(2)),
        "rms_drms": math.sqrt(2),
        "p80": math.sqrt(-2 * math.log(0.2)),
        "p95": math.sqrt(-2 * math.log(0.05)),
        "2drms": 2 * math.sqrt(2),
    }
    rows = []
    for name, factor in factors.items():
        sigma = assumed_headline_m / factor
        rows.append({
            "headline_metric": name,
            "factor_over_per_axis_sigma": round(factor, 6),
            "implied_per_axis_sigma_m": round(sigma, 6),
            "implied_median_m": round(
                sigma * factors["median_cep50"], 6),
            "implied_p80_m": round(sigma * factors["p80"], 6),
            "implied_p95_m": round(sigma * factors["p95"], 6),
        })
    containment = {
        str(r): round(1 - math.exp(-r * r / 2), 6)
        for r in (1.0, 2.0, 3.0)}
    return {
        "assumed_headline_m": assumed_headline_m,
        "rows": rows,
        "containment_probability_at_radius_over_sigma": containment,
        "p80_over_median": round(
            factors["p80"] / factors["median_cep50"], 6),
        "p95_over_p80": round(factors["p95"] / factors["p80"], 6),
    }

def conditional_accuracy_sensitivity(
    assumed_per_axis_sigma_m: float = 10.0,
    assumed_fix_probabilities: tuple[float, ...] = (
        1.0, 0.99, 0.95, 0.90, 0.85, 0.80, 0.70),
    assumed_target_radius_m: float = 30.0,
) -> dict[str, object]:
    """Conditional accuracy: percentiles over successful fixes only.

    Exact arithmetic under stated premises, not a claim about any
    real layer: radial error given a fix is Rayleigh with assumed
    per-axis sigma, and an assumed fraction p of attempts produce
    no fix at all. A percentile computed only over successful
    fixes is conditional and does not move as p falls; the
    unconditional percentile over all attempts needs the
    conditional CDF to reach q/p, so it inflates as p falls and
    does not exist at any finite radius once p <= q -- at assumed
    fix probability 0.80 there is no unconditional P80, however
    good the successful fixes look. The service figure is the
    joint probability of a fix within the assumed target radius,
    p * F(target). No value states any real fix rate or sigma.
    """
    if assumed_per_axis_sigma_m <= 0 or assumed_target_radius_m <= 0:
        raise ValueError("sigma and target radius must be positive")
    sigma = assumed_per_axis_sigma_m

    def rayleigh_quantile(q: float) -> float:
        return sigma * math.sqrt(-2 * math.log(1 - q))

    def rayleigh_cdf(r: float) -> float:
        return 1 - math.exp(-r * r / (2 * sigma * sigma))

    rows = []
    for prob in assumed_fix_probabilities:
        if not 0 < prob <= 1:
            raise ValueError("fix probability must be in (0, 1]")
        rows.append({
            "assumed_fix_probability": prob,
            "conditional_median_m": round(rayleigh_quantile(0.5), 6),
            "conditional_p80_m": round(rayleigh_quantile(0.8), 6),
            "unconditional_median_m": (
                round(rayleigh_quantile(0.5 / prob), 6)
                if prob > 0.5 else None),
            "unconditional_p80_m": (
                round(rayleigh_quantile(0.8 / prob), 6)
                if prob > 0.8 else None),
            "probability_fix_within_target": round(
                prob * rayleigh_cdf(assumed_target_radius_m), 6),
            "no_fix_hours_per_year": round((1 - prob) * 8760, 6),
        })
    return {
        "assumed_per_axis_sigma_m": sigma,
        "assumed_target_radius_m": assumed_target_radius_m,
        "rows": rows,
        "minimum_fix_probability_for_unconditional_p80_within_target":
            round(0.8 / rayleigh_cdf(assumed_target_radius_m), 6),
    }

def stratified_aggregation_sensitivity(
    assumed_rates: dict[str, dict[str, float]] | None = None,
    assumed_counts: dict[str, dict[str, int]] | None = None,
    assumed_mean_errors_m: dict[str, dict[str, float]] | None = None,
    assumed_standard_weights: dict[str, float] | None = None,
) -> dict[str, object]:
    """Stratified aggregation: pooling can reverse the winner.

    Exact arithmetic under stated premises, not a claim about any
    real layer (Simpson reversal): layer A beats layer B in every
    assumed stratum -- assumed success within target of 0.95 vs
    0.90 in the easy stratum and 0.60 vs 0.50 in the hard one --
    yet loses pooled, because its assumed sample is mostly hard
    (100 easy / 900 hard attempts) while B's is mostly easy
    (900 / 100). Pooled success is about 0.635 for A against
    about 0.860 for B, and pooled assumed mean error about 37.0 m
    against about 15.3 m, although A is better in each stratum.
    Standardising both to the same assumed 50/50 stratum weights
    restores A (about 0.775 vs 0.700); with any common mix A leads
    by 0.05--0.10. A would need an assumed easy share above about
    0.743 just to tie B's pooled figure. No value states any real
    rate, count or error.
    """
    rates = assumed_rates or {
        "layer_a": {"easy": 0.95, "hard": 0.60},
        "layer_b": {"easy": 0.90, "hard": 0.50},
    }
    counts = assumed_counts or {
        "layer_a": {"easy": 100, "hard": 900},
        "layer_b": {"easy": 900, "hard": 100},
    }
    means = assumed_mean_errors_m or {
        "layer_a": {"easy": 10.0, "hard": 40.0},
        "layer_b": {"easy": 12.0, "hard": 45.0},
    }
    weights = assumed_standard_weights or {"easy": 0.5, "hard": 0.5}
    if set(rates) != set(counts) or set(rates) != set(means):
        raise ValueError("layers must match across inputs")
    if abs(sum(weights.values()) - 1.0) > 1e-9 or any(
            w < 0 for w in weights.values()):
        raise ValueError("standard weights must sum to 1")
    layers = {}
    for layer, strata in rates.items():
        if set(strata) != set(weights):
            raise ValueError("strata must match standard weights")
        total = sum(counts[layer].values())
        if total <= 0 or any(n < 0 for n in counts[layer].values()):
            raise ValueError("counts must be non-negative, total > 0")
        if any(not 0 <= r <= 1 for r in strata.values()):
            raise ValueError("rates must be in [0, 1]")
        layers[layer] = {
            "assumed_counts": dict(counts[layer]),
            "assumed_rates": dict(strata),
            "assumed_mean_errors_m": dict(means[layer]),
            "pooled_success_rate": round(
                sum(counts[layer][k] * strata[k] for k in strata)
                / total, 6),
            "pooled_mean_error_m": round(
                sum(counts[layer][k] * means[layer][k]
                    for k in strata) / total, 6),
            "standardised_success_rate": round(
                sum(weights[k] * strata[k] for k in strata), 6),
            "standardised_mean_error_m": round(
                sum(weights[k] * means[layer][k] for k in strata), 6),
        }
    a, b = layers["layer_a"], layers["layer_b"]
    # Easy share layer A would need to tie B pooled, holding its
    # assumed stratum rates: r_hard + w*(r_easy-r_hard) = pooled_b.
    spread = rates["layer_a"]["easy"] - rates["layer_a"]["hard"]
    tie_share = ((b["pooled_success_rate"]
                  - rates["layer_a"]["hard"]) / spread
                 if spread else None)
    return {
        "assumed_standard_weights": dict(weights),
        "layers": layers,
        "a_better_in_every_stratum": all(
            rates["layer_a"][k] > rates["layer_b"][k]
            for k in weights),
        "a_worse_pooled": (
            a["pooled_success_rate"] < b["pooled_success_rate"]),
        "standardised_advantage_a": round(
            a["standardised_success_rate"]
            - b["standardised_success_rate"], 6),
        "easy_share_a_needs_to_tie_pooled_b": (
            round(tie_share, 6) if tie_share is not None else None),
    }


def winners_curse_selection_sensitivity(
    assumed_true_mean_error_m: float = 20.0,
    assumed_estimate_sigma_m: float = 3.0,
    assumed_candidate_counts: tuple[int, ...] = (1, 2, 5, 10, 20, 50, 100),
    assumed_threshold_m: float = 15.0,
) -> dict[str, object]:
    """Winner's curse: selecting the best of many noisy pilots.

    Exact normal order statistics under stated premises, not a
    claim about any real site or configuration: every assumed
    candidate has the same assumed true mean error of 20 m and an
    assumed independent estimate sigma of 3 m, so any apparent
    advantage of the selected best is selection alone. The
    expected best estimate falls to about 16.51 m among 5 assumed
    candidates, about 15.38 m among 10, about 14.40 m among 20
    and about 13.25 m among 50, while an independent replication
    of the winner is still expected at the assumed true 20 m --
    the whole apparent gain evaporates. With an assumed 15 m
    threshold that a single candidate crosses only about 4.78% of
    the time, at least one of 20 assumed candidates crosses it
    about 62.45% of the time and at least one of 50 about 91.36%.
    No value states any real error, sigma, count or threshold.
    """
    if assumed_estimate_sigma_m <= 0:
        raise ValueError("estimate sigma must be positive")
    if not assumed_candidate_counts or any(
            not isinstance(k, int) or k < 1
            for k in assumed_candidate_counts):
        raise ValueError("candidate counts must be positive integers")

    def phi_cdf(x: float) -> float:
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def expected_max_standard_normal(k: int) -> float:
        lo, hi, steps = -6.0, 8.0, 7000
        h = (hi - lo) / steps
        total = 0.0
        for i in range(steps + 1):
            x = lo + i * h
            density = (k * math.exp(-x * x / 2.0)
                       / math.sqrt(2.0 * math.pi)
                       * phi_cdf(x) ** (k - 1))
            weight = 1.0 if i in (0, steps) else (4.0 if i % 2 else 2.0)
            total += weight * x * density
        return total * h / 3.0

    z = ((assumed_threshold_m - assumed_true_mean_error_m)
         / assumed_estimate_sigma_m)
    single_crossing = phi_cdf(z)
    by_count = {}
    for k in assumed_candidate_counts:
        expected_best = (assumed_true_mean_error_m
                         - assumed_estimate_sigma_m
                         * expected_max_standard_normal(k))
        by_count[str(k)] = {
            "expected_best_estimate_m": round(expected_best, 6),
            "apparent_gain_m": round(
                assumed_true_mean_error_m - expected_best, 6),
            "expected_replication_m": assumed_true_mean_error_m,
            "prob_at_least_one_below_threshold": round(
                1.0 - (1.0 - single_crossing) ** k, 6),
        }
    return {
        "assumed_true_mean_error_m": assumed_true_mean_error_m,
        "assumed_estimate_sigma_m": assumed_estimate_sigma_m,
        "assumed_threshold_m": assumed_threshold_m,
        "single_candidate_threshold_probability": round(
            single_crossing, 6),
        "by_assumed_candidate_count": by_count,
    }


def regression_to_mean_sensitivity(
    assumed_population_mean_m: float = 20.0,
    assumed_between_site_sigma_m: float = 5.0,
    assumed_within_campaign_sigmas_m: tuple[float, ...] = (
        2.5, 5.0, 7.5, 10.0),
    assumed_flag_threshold_m: float = 30.0,
    assumed_flagged_observation_m: float = 35.0,
    assumed_true_intervention_gain_m: float = 2.0,
) -> dict[str, object]:
    """Regression to the mean: flagged worst sites improve by themselves.

    Exact normal-normal arithmetic under stated premises, not a claim
    about any real site: true site mean errors vary around an assumed
    20 m with assumed between-site sigma 5 m, and each measurement
    campaign adds independent noise with an assumed within-campaign
    sigma. A site observed at an assumed 35 m is expected on an
    independent retest at 32.0 m when the assumed within sigma is
    2.5 m, at 27.5 m when it is 5 m and at 23.0 m when it is 10 m --
    an apparent gain of 3.0 to 12.0 m with no intervention at all,
    because part of an extreme observation is campaign noise that
    does not repeat. Sites flagged at or above an assumed 30 m
    threshold average about 33.19 m observed and about 26.60 m on
    retest at assumed within sigma 5 m (about 6.60 m, about 19.9%,
    of free improvement); an assumed true intervention gain of 2 m
    would then be reported as about 8.60 m, overstating it about
    4.3-fold. The same arithmetic makes the best sites look worse on
    retest. No value states any real error, sigma or threshold.
    """
    if assumed_between_site_sigma_m <= 0:
        raise ValueError("between-site sigma must be positive")
    if not assumed_within_campaign_sigmas_m or any(
            sigma <= 0 for sigma in assumed_within_campaign_sigmas_m):
        raise ValueError("within-campaign sigmas must be positive")
    if assumed_flag_threshold_m <= assumed_population_mean_m:
        raise ValueError("flag threshold must exceed population mean")

    rows = {}
    for within in assumed_within_campaign_sigmas_m:
        between_var = assumed_between_site_sigma_m ** 2
        reliability = between_var / (between_var + within ** 2)
        total_sigma = math.sqrt(between_var + within ** 2)
        z = ((assumed_flag_threshold_m - assumed_population_mean_m)
             / total_sigma)
        tail = 0.5 * math.erfc(z / math.sqrt(2.0))
        phi = math.exp(-z * z / 2.0) / math.sqrt(2.0 * math.pi)
        mean_flagged = (assumed_population_mean_m
                        + total_sigma * phi / tail)
        mean_flagged_retest = (assumed_population_mean_m + reliability
                               * (mean_flagged
                                  - assumed_population_mean_m))
        flagged_retest = (assumed_population_mean_m + reliability
                          * (assumed_flagged_observation_m
                             - assumed_population_mean_m))
        apparent = mean_flagged - mean_flagged_retest
        rows[str(within)] = {
            "reliability": round(reliability, 6),
            "expected_retest_of_flagged_observation_m": round(
                flagged_retest, 6),
            "apparent_gain_no_intervention_m": round(
                assumed_flagged_observation_m - flagged_retest, 6),
            "fraction_flagged_at_or_above_threshold": round(tail, 6),
            "mean_observed_flagged_m": round(mean_flagged, 6),
            "mean_retest_flagged_m": round(mean_flagged_retest, 6),
            "apparent_mean_gain_no_intervention_m": round(apparent, 6),
            "apparent_mean_gain_fraction": round(
                apparent / mean_flagged, 6),
            "reported_gain_with_assumed_true_gain_m": round(
                apparent + assumed_true_intervention_gain_m, 6),
            "overstatement_factor": round(
                (apparent + assumed_true_intervention_gain_m)
                / assumed_true_intervention_gain_m, 6)
            if assumed_true_intervention_gain_m > 0 else None,
        }
    return {
        "assumed_population_mean_m": assumed_population_mean_m,
        "assumed_between_site_sigma_m": assumed_between_site_sigma_m,
        "assumed_flag_threshold_m": assumed_flag_threshold_m,
        "assumed_flagged_observation_m": assumed_flagged_observation_m,
        "assumed_true_intervention_gain_m":
            assumed_true_intervention_gain_m,
        "by_assumed_within_campaign_sigma_m": rows,
    }

def alert_base_rate_sensitivity(
    assumed_sensitivity: float = 0.99,
    assumed_false_alarm_rates: tuple[float, ...] = (1e-3, 1e-4, 1e-5),
    assumed_fault_prevalences: tuple[float, ...] = (
        1e-3, 1e-4, 1e-5, 1e-6),
    assumed_epochs_per_day: float = 86_400.0,
) -> dict[str, object]:
    """Alert base rate: a good detector still cries wolf when faults are rare.

    Exact Bayes arithmetic under stated premises, not a claim about
    any real fault rate or detector: an integrity monitor catches an
    assumed 99% of faulty epochs (sensitivity) and false-alarms on an
    assumed share of healthy epochs. The share of alerts that are
    true (positive predictive value) is sensitivity * prevalence /
    (sensitivity * prevalence + false_alarm_rate * (1 - prevalence)),
    so it collapses as faults get rarer even though the detector did
    not change: at assumed false-alarm rate 0.1% per epoch, alerts
    are about 49.8% true when assumed fault prevalence is 0.1% of
    epochs, about 9.0% true at prevalence 0.01%, about 0.98% true
    at 0.001% and about 0.099% true at 0.0001% -- roughly 1,010
    false alerts per true one. At an assumed one epoch per second
    that false-alarm rate is also about 86.4 false alerts per
    receiver-day. Holding even half of alerts true requires the
    false-alarm rate to sit at or below about the fault prevalence
    itself, and nine true alerts in ten require it about nine times
    lower. No value states any real prevalence, sensitivity or
    false-alarm rate.
    """
    if not (0 < assumed_sensitivity <= 1):
        raise ValueError("sensitivity must be in (0, 1]")
    if not assumed_false_alarm_rates or any(
            not (0 < rate < 1) for rate in assumed_false_alarm_rates):
        raise ValueError("false-alarm rates must be in (0, 1)")
    if not assumed_fault_prevalences or any(
            not (0 < p < 1) for p in assumed_fault_prevalences):
        raise ValueError("fault prevalences must be in (0, 1)")
    if assumed_epochs_per_day <= 0:
        raise ValueError("epochs per day must be positive")

    rows = {}
    for far in assumed_false_alarm_rates:
        by_prevalence = {}
        for prevalence in assumed_fault_prevalences:
            true_rate = assumed_sensitivity * prevalence
            false_rate = far * (1.0 - prevalence)
            by_prevalence[str(prevalence)] = {
                "positive_predictive_value": round(
                    true_rate / (true_rate + false_rate), 6),
                "true_alerts_per_million_epochs": round(
                    true_rate * 1e6, 6),
                "false_alerts_per_million_epochs": round(
                    false_rate * 1e6, 6),
                "false_alerts_per_true_alert": round(
                    false_rate / true_rate, 6),
            }
        rows[str(far)] = {
            "false_alerts_per_receiver_day": round(
                far * assumed_epochs_per_day, 6),
            "by_assumed_fault_prevalence": by_prevalence,
        }
    max_far = {}
    for prevalence in assumed_fault_prevalences:
        max_far[str(prevalence)] = {
            "for_half_of_alerts_true": round(
                assumed_sensitivity * prevalence
                / (1.0 - prevalence), 9),
            "for_nine_of_ten_alerts_true": round(
                assumed_sensitivity * prevalence
                / (9.0 * (1.0 - prevalence)), 9),
        }
    return {
        "assumed_sensitivity": assumed_sensitivity,
        "assumed_epochs_per_day": assumed_epochs_per_day,
        "by_assumed_false_alarm_rate": rows,
        "max_false_alarm_rate_by_assumed_prevalence": max_far,
    }


def sequential_peeking_sensitivity(
    assumed_alpha: float = 0.05,
    assumed_looks: tuple[int, ...] = (1, 2, 5, 10, 20, 50),
    assumed_power: float = 0.80,
) -> dict[str, object]:
    """Sequential peeking: stopping a pilot when it first passes.

    Exact arithmetic under stated premises, not a claim about any
    real pilot: each interim look tests at assumed alpha, and the
    independent-looks row prices the chance of at least one false
    pass as 1 - (1 - alpha)^k. Real cumulative looks are correlated,
    so their true inflation sits between alpha and that row -- above
    alpha either way, which is the point. The Bonferroni column
    prices holding the family-wise rate at alpha by testing each
    look at alpha/k, as a sample-size factor at assumed power for a
    two-sided normal test. No value states any real pilot result.
    """
    if not 0 < assumed_alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    if not 0 < assumed_power < 1:
        raise ValueError("power must be in (0, 1)")
    normal = statistics.NormalDist()
    z_alpha = normal.inv_cdf(1 - assumed_alpha / 2)
    z_power = normal.inv_cdf(assumed_power)
    rows = {}
    for looks in assumed_looks:
        if looks < 1:
            raise ValueError("looks must be at least 1")
        per_look_alpha = assumed_alpha / looks
        z_bonferroni = normal.inv_cdf(1 - per_look_alpha / 2)
        rows[str(looks)] = {
            "false_pass_probability_independent_looks": round(
                1 - (1 - assumed_alpha) ** looks, 6),
            "bonferroni_per_look_alpha": round(per_look_alpha, 6),
            "bonferroni_z": round(z_bonferroni, 6),
            "bonferroni_sample_factor": round(
                ((z_bonferroni + z_power) / (z_alpha + z_power)) ** 2, 6),
        }
    return {
        "assumed_alpha": assumed_alpha,
        "assumed_power": assumed_power,
        "by_assumed_looks": rows,
    }


def empirical_percentile_uncertainty_sensitivity(
    assumed_percentiles: tuple[float, ...] = (0.80, 0.95, 0.99),
    assumed_sample_sizes: tuple[int, ...] = (20, 50, 100, 300, 1000),
    assumed_confidence: float = 0.95,
) -> dict[str, object]:
    """Empirical percentile uncertainty: a percentile is a count.

    Exact binomial arithmetic under stated premises, not a claim
    about any real pilot: for a true percentile p and n independent
    assumed samples, the number of samples above the true
    percentile is binomial with mean n(1-p), so the chance that no
    sample exceeds it -- the sample maximum sitting below the true
    percentile -- is p^n, and the relative standard deviation of
    the exceedance count is sqrt(p / (n(1-p))). The smallest n for
    which the sample maximum bounds the true percentile at assumed
    confidence is ceil(ln(1-confidence) / ln(p)). No value states
    any real error distribution or pilot size.
    """
    if not 0 < assumed_confidence < 1:
        raise ValueError("confidence must be in (0, 1)")
    rows = {}
    for p in assumed_percentiles:
        if not 0 < p < 1:
            raise ValueError("percentile must be in (0, 1)")
        by_n = {}
        for n in assumed_sample_sizes:
            if n < 1:
                raise ValueError("sample size must be at least 1")
            by_n[str(n)] = {
                "probability_no_sample_above_true_percentile": round(p ** n, 6),
                "expected_samples_above": round(n * (1 - p), 4),
                "relative_sd_of_exceedance_count": round(
                    math.sqrt(p / (n * (1 - p))), 6),
            }
        rows[str(p)] = {
            "min_sample_for_maximum_to_bound_at_confidence": math.ceil(
                math.log(1 - assumed_confidence) / math.log(p)),
            "by_assumed_sample_size": by_n,
        }
    return {
        "assumed_confidence": assumed_confidence,
        "by_assumed_percentile": rows,
    }


def outlier_trimming_sensitivity(
    assumed_sigma_m: float = 10.0,
    assumed_trim_fractions: tuple[float, ...] = (0.0, 0.01, 0.05, 0.10, 0.20),
    assumed_reported_percentiles: tuple[float, ...] = (0.80, 0.95),
) -> dict[str, object]:
    """Outlier trimming before percentiles: deleting the tail deletes it.

    Exact arithmetic under stated premises, not a claim about any
    real pilot: radial error is Rayleigh with assumed per-axis sigma.
    Removing the largest assumed fraction f of errors before
    computing a percentile makes the reported percentile q of the
    trimmed sample equal the true percentile q(1-f) of the untrimmed
    distribution, and the removed tail carries a share
    f(1 - ln f) of the mean squared error -- far more than its share
    of samples. No value states any real error distribution or any
    real exclusion rate.
    """
    if assumed_sigma_m <= 0:
        raise ValueError("sigma must be positive")
    def quantile(probability: float) -> float:
        return assumed_sigma_m * math.sqrt(-2 * math.log(1 - probability))
    rows = {}
    for f in assumed_trim_fractions:
        if not 0 <= f < 1:
            raise ValueError("trim fraction must be in [0, 1)")
        if f == 0:
            gate = None
            trimmed_mean = assumed_sigma_m * math.sqrt(math.pi / 2)
            ms_share = 0.0
        else:
            gate = quantile(1 - f)
            trimmed_mean = (
                assumed_sigma_m * math.sqrt(math.pi / 2)
                * math.erf(gate / (assumed_sigma_m * math.sqrt(2)))
                - gate * math.exp(-gate ** 2 / (2 * assumed_sigma_m ** 2))
            ) / (1 - f)
            ms_share = f * (1 - math.log(f))
        reported = {}
        for q in assumed_reported_percentiles:
            if not 0 < q < 1:
                raise ValueError("percentile must be in (0, 1)")
            reported[str(q)] = {
                "true_percentile_it_equals": round(q * (1 - f), 6),
                "reported_value_m": round(quantile(q * (1 - f)), 6),
                "untrimmed_value_m": round(quantile(q), 6),
            }
        rows[str(f)] = {
            "trim_gate_m": None if gate is None else round(gate, 6),
            "trimmed_mean_m": round(trimmed_mean, 6),
            "mean_square_share_removed": round(ms_share, 6),
            "by_reported_percentile": reported,
        }
    return {"assumed_sigma_m": assumed_sigma_m, "by_assumed_trim_fraction": rows}


def uncertainty_calibration_sensitivity(
    assumed_reported_sigma_m: float = 10.0,
    assumed_sigma_ratios: tuple[float, ...] = (0.8, 1.0, 1.1, 1.25, 1.5, 2.0),
    assumed_nominal_coverages: tuple[float, ...] = (0.80, 0.95, 0.99),
) -> dict[str, object]:
    """Uncertainty calibration: a nominal circle is only as honest as sigma.

    Exact arithmetic under stated premises, not a claim about any
    real receiver: radial error is Rayleigh. A reported radius for
    nominal coverage q is sigma_reported*sqrt(-2 ln(1-q)). If the
    true per-axis sigma is k times the reported one, the same
    circle actually contains the true position with probability
    1-(1-q)**(1/k**2) -- coverage collapses faster than intuition
    because the exponent is squared. Restoring nominal coverage
    requires multiplying the reported radius by k itself. No value
    states any real reported or true sigma.
    """
    if assumed_reported_sigma_m <= 0:
        raise ValueError("reported sigma must be positive")
    rows = {}
    for k in assumed_sigma_ratios:
        if k <= 0:
            raise ValueError("sigma ratio must be positive")
        by_coverage = {}
        for q in assumed_nominal_coverages:
            if not 0 < q < 1:
                raise ValueError("nominal coverage must be in (0, 1)")
            radius = assumed_reported_sigma_m * math.sqrt(-2 * math.log(1 - q))
            by_coverage[str(q)] = {
                "reported_radius_m": round(radius, 6),
                "actual_coverage": round(1 - (1 - q) ** (1 / k ** 2), 6),
                "radius_needed_for_nominal_m": round(radius * k, 6),
            }
        rows[str(k)] = {
            "assumed_true_sigma_m": round(assumed_reported_sigma_m * k, 6),
            "by_nominal_coverage": by_coverage,
        }
    # Independent samples to estimate a coverage near an assumed
    # 95% within an assumed margin at assumed 95% confidence
    # (normal approximation): n = 1.96^2 p(1-p)/margin^2.
    verification = {
        str(margin): math.ceil(1.96 ** 2 * 0.95 * 0.05 / margin ** 2)
        for margin in (0.02, 0.01)
    }
    return {
        "assumed_reported_sigma_m": assumed_reported_sigma_m,
        "by_assumed_sigma_ratio_true_over_reported": rows,
        "independent_samples_to_verify_95pct_coverage": verification,
    }

def anisotropic_ellipse_sensitivity(
    assumed_radial_rms_m: float = math.sqrt(2) * 10.0,
    assumed_axis_ratios: tuple[float, ...] = (1.0, 0.7, 0.5, 0.25, 0.1),
) -> dict[str, object]:
    """Anisotropic ellipse: the same radial RMS hides a weak axis.

    Deterministic numerical integration under stated premises, not
    a claim about any real layer: horizontal error is a zero-mean
    2D Gaussian with major/minor axis sigmas, held at a fixed
    assumed radial RMS (sqrt(sigma_major^2 + sigma_minor^2)) while
    the assumed axis ratio sigma_minor/sigma_major varies. The
    95% ellipse semi-axes are sigma*sqrt(-2 ln 0.05) per axis.
    Coverage of a circle of radius R is the angular average of
    1-exp(-R^2/(2 sigma(theta)^2)), integrated by the trapezoid
    rule; the circular radius containing 95% is found by
    bisection on that coverage. As the ellipse elongates at fixed
    radial RMS the circular 95% radius shrinks -- most directions
    improve -- while the major-axis semi-axis grows: a circle
    reports the average direction and hides the weak one. No
    value states any real geometry or accuracy.
    """
    if assumed_radial_rms_m <= 0:
        raise ValueError("radial RMS must be positive")
    k95 = math.sqrt(-2 * math.log(0.05))

    def circle_coverage(radius, sigma_major, sigma_minor, steps=720):
        total = 0.0
        for i in range(steps):
            theta = 2 * math.pi * (i + 0.5) / steps
            inv_var = (math.cos(theta) ** 2 / sigma_major ** 2
                       + math.sin(theta) ** 2 / sigma_minor ** 2)
            total += 1 - math.exp(-radius ** 2 * inv_var / 2)
        return total / steps

    rows = {}
    for ratio in assumed_axis_ratios:
        if not 0 < ratio <= 1:
            raise ValueError("axis ratio must be in (0, 1]")
        sigma_major = assumed_radial_rms_m / math.sqrt(1 + ratio ** 2)
        sigma_minor = ratio * sigma_major
        lo, hi = 0.0, 10 * sigma_major
        for _ in range(50):
            mid = (lo + hi) / 2
            if circle_coverage(mid, sigma_major, sigma_minor) < 0.95:
                lo = mid
            else:
                hi = mid
        rows[str(ratio)] = {
            "sigma_major_m": round(sigma_major, 6),
            "sigma_minor_m": round(sigma_minor, 6),
            "ellipse95_semi_major_m": round(k95 * sigma_major, 6),
            "ellipse95_semi_minor_m": round(k95 * sigma_minor, 6),
            "circle_radius_containing_95pct_m": round((lo + hi) / 2, 6),
            # P(|major-axis component| exceeds the isotropic
            # nominal 95% radius k95*RMS/sqrt(2)): two-sided tail.
            "prob_major_component_beyond_isotropic_radius": round(
                math.erfc(k95 * assumed_radial_rms_m
                          / (2 * sigma_major)), 6),
        }
    return {
        "assumed_radial_rms_m": round(assumed_radial_rms_m, 6),
        "isotropic_nominal_95pct_radius_m": round(
            k95 * assumed_radial_rms_m / math.sqrt(2), 6),
        "by_assumed_axis_ratio_minor_over_major": rows,
    }


def systematic_bias_sensitivity(
    assumed_sigma_m: float = 10.0,
    assumed_biases_m: tuple[float, ...] = (0.0, 5.0, 10.0, 15.0, 20.0, 30.0),
    assumed_average_count: int = 100,
) -> dict[str, object]:
    """Systematic bias: averaging shrinks noise, never the offset.

    Deterministic numerical integration under stated premises, not
    a claim about any real layer: horizontal error is a Gaussian
    with assumed per-axis sigma plus a fixed assumed bias vector
    of magnitude b (a map, coordinate, propagation or calibration
    offset that repeats identically at a place). The radial error
    then follows a Rice distribution; its CDF is integrated by
    Simpson quadrature over one axis and the radius containing
    95% is found by bisection. The nominal zero-mean 95% circle
    keeps its radius while its true coverage collapses, and the
    RMS of the mean of N independent fixes at the same place is
    sqrt(b^2 + 2 sigma^2 / N): it converges to b, not to zero,
    so a long dwell or a dense average cannot wash out a bias --
    only measuring and correcting it can. No value states any
    real bias, sigma or accuracy.
    """
    if assumed_sigma_m <= 0:
        raise ValueError("sigma must be positive")
    if assumed_average_count < 1:
        raise ValueError("average count must be at least 1")
    sigma = assumed_sigma_m
    nominal95 = sigma * math.sqrt(-2 * math.log(0.05))

    def rice_cdf(radius, bias, steps=800):
        if radius <= 0:
            return 0.0
        h = 2 * radius / steps
        total = 0.0
        for i in range(steps + 1):
            x = -radius + i * h
            y = math.sqrt(max(radius ** 2 - x ** 2, 0.0))
            phi = (math.exp(-((x - bias) / sigma) ** 2 / 2)
                   / (sigma * math.sqrt(2 * math.pi)))
            inside_y = math.erf(y / (sigma * math.sqrt(2)))
            weight = 1 if i in (0, steps) else (4 if i % 2 else 2)
            total += weight * phi * inside_y
        return total * h / 3

    rows = {}
    for bias in assumed_biases_m:
        if bias < 0:
            raise ValueError("bias magnitude must be non-negative")
        lo, hi = 0.0, bias + 10 * sigma
        for _ in range(45):
            mid = (lo + hi) / 2
            if rice_cdf(mid, bias) < 0.95:
                lo = mid
            else:
                hi = mid
        rows[str(bias)] = {
            "radial_rms_m": round(math.hypot(bias, sigma * math.sqrt(2)), 6),
            "bias_share_of_mean_square_error": round(
                bias ** 2 / (bias ** 2 + 2 * sigma ** 2), 6),
            "true_coverage_of_nominal95_circle": round(
                rice_cdf(nominal95, bias), 6),
            "radius_containing_95pct_m": round((lo + hi) / 2, 6),
            "rms_of_mean_of_assumed_count_m": round(math.sqrt(
                bias ** 2 + 2 * sigma ** 2 / assumed_average_count), 6),
        }
    return {
        "assumed_sigma_per_axis_m": sigma,
        "assumed_average_count": assumed_average_count,
        "nominal_zero_mean_95pct_radius_m": round(nominal95, 6),
        "by_assumed_bias_m": rows,
    }


def device_variance_components_sensitivity(
    assumed_within_device_sigma_m: float = 10.0,
    assumed_between_device_sigma_m: float = 8.0,
    assumed_allocations: tuple[tuple[int, int], ...] = (
        (1, 1000), (10, 100), (50, 20), (100, 10), (1000, 1)),
) -> dict[str, object]:
    """Between-device variance: many fixes on few handsets prove little.

    Exact variance-component arithmetic under stated premises, not
    a claim about any real device: per-axis error splits into an
    assumed within-device sigma (fix-to-fix noise on one handset)
    and an assumed between-device sigma (each handset's own
    persistent offset -- antenna, chipset, firmware, calibration).
    A single fix on a random device then has sigma
    sqrt(sigma_w^2 + sigma_b^2), and the standard error of the
    grand mean over D devices with n fixes each is
    sqrt(sigma_b^2 / D + sigma_w^2 / (D n)): extra fixes on the
    same handsets shrink only the second term, so at fixed total
    fixes the allocation across devices, not the fix count,
    decides what a pilot can claim about the device population.
    The intraclass correlation sigma_b^2 / (sigma_b^2 + sigma_w^2)
    gives the design effect 1 + (n - 1) * ICC by which clustered
    fixes overstate the effective sample. No value states any
    real device, sigma or accuracy.
    """
    if assumed_within_device_sigma_m <= 0:
        raise ValueError("within-device sigma must be positive")
    if assumed_between_device_sigma_m < 0:
        raise ValueError("between-device sigma must be non-negative")
    sw = assumed_within_device_sigma_m
    sb = assumed_between_device_sigma_m
    icc = sb ** 2 / (sb ** 2 + sw ** 2)
    rows = {}
    for devices, fixes_each in assumed_allocations:
        if devices < 1 or fixes_each < 1:
            raise ValueError("devices and fixes each must be at least 1")
        total = devices * fixes_each
        design_effect = 1 + (fixes_each - 1) * icc
        rows[f"{devices}x{fixes_each}"] = {
            "devices": devices,
            "fixes_per_device": fixes_each,
            "total_fixes": total,
            "standard_error_of_grand_mean_per_axis_m": round(math.sqrt(
                sb ** 2 / devices + sw ** 2 / total), 6),
            "naive_standard_error_if_fixes_independent_m": round(
                math.hypot(sw, sb) / math.sqrt(total), 6),
            "design_effect": round(design_effect, 6),
            "effective_independent_fixes": round(total / design_effect, 6),
        }
    return {
        "assumed_within_device_sigma_per_axis_m": sw,
        "assumed_between_device_sigma_per_axis_m": sb,
        "population_single_fix_sigma_per_axis_m": round(math.hypot(sw, sb), 6),
        "intraclass_correlation": round(icc, 6),
        "by_assumed_allocation": rows,
    }


def confidence_vs_prediction_interval_sensitivity(
    assumed_sigma_m: float = 10.0,
    assumed_sample_sizes: tuple[int, ...] = (10, 25, 100, 1000, 10000),
    assumed_z: float = 1.959964,
) -> dict[str, object]:
    """Confidence interval for the mean is not the next user's error.

    Exact normal arithmetic under stated premises, not a claim about
    any real system: per-axis errors are assumed independent normal
    with assumed sigma. The assumed 95% confidence interval for the
    mean error has half-width z*sigma/sqrt(n) and shrinks without
    bound as a pilot logs more fixes, but the prediction interval
    for the next single fix has half-width
    z*sigma*sqrt(1 + 1/n), which never falls below z*sigma: more
    pilot data locates the average ever more precisely while the
    spread the next user actually experiences stays put. Quoting
    the confidence half-width as if it bounded an individual fix
    therefore covers only a small fraction of fixes, falling
    towards zero as n grows. No value states any real sigma,
    accuracy or pilot.
    """
    if assumed_sigma_m <= 0:
        raise ValueError("sigma must be positive")
    if assumed_z <= 0:
        raise ValueError("z must be positive")
    rows = {}
    for n in assumed_sample_sizes:
        if n < 1:
            raise ValueError("sample sizes must be at least 1")
        ci = assumed_z * assumed_sigma_m / math.sqrt(n)
        pi = assumed_z * assumed_sigma_m * math.sqrt(1 + 1 / n)
        # Fraction of individual fixes inside +/- ci: the assumed
        # normal CDF at ci/sigma, via erf.
        coverage = math.erf(ci / assumed_sigma_m / math.sqrt(2))
        rows[f"n_{n}"] = {
            "assumed_sample_size": n,
            "confidence_half_width_for_mean_m": round(ci, 6),
            "prediction_half_width_for_next_fix_m": round(pi, 6),
            "prediction_to_confidence_ratio": round(pi / ci, 6),
            "individual_fix_coverage_of_confidence_interval": round(coverage, 6),
        }
    return {
        "assumed_sigma_per_axis_m": assumed_sigma_m,
        "assumed_z": assumed_z,
        "prediction_half_width_floor_m": round(assumed_z * assumed_sigma_m, 6),
        "by_assumed_sample_size": rows,
    }


def equivalence_testing_sensitivity(
    assumed_sigma_m: float = 10.0,
    assumed_margin_m: float = 5.0,
    assumed_fixes_per_layer: tuple[int, ...] = (10, 25, 50, 100, 400),
    assumed_z90: float = 1.644854,
    assumed_z95: float = 1.959964,
) -> dict[str, object]:
    """'No significant difference' is not equivalence between layers.

    Exact normal arithmetic under stated premises, not a claim about
    any real layer or pilot: two layers are compared on per-axis
    mean error, each fix assumed independent normal with assumed
    sigma, n assumed fixes per layer, so the difference of means
    has standard error sqrt(2)*sigma/sqrt(n). Equivalence within an
    assumed margin is declared by the two-one-sided-tests rule --
    the assumed 90% confidence interval for the difference must lie
    wholly inside +/-margin -- which is impossible, even at an
    observed difference of exactly zero, while the interval
    half-width z90*SE exceeds the margin. Meanwhile the ordinary
    two-sided significance test fails to reject far more often:
    when the true difference equals the whole margin, a small pilot
    still reports 'no significant difference' most of the time.
    Absence of significance therefore certifies nothing; only a
    pre-registered margin with the interval inside it does. No
    value states any real sigma, margin or pilot.
    """
    if assumed_sigma_m <= 0:
        raise ValueError("sigma must be positive")
    if assumed_margin_m <= 0:
        raise ValueError("margin must be positive")
    if assumed_z90 <= 0 or assumed_z95 <= 0:
        raise ValueError("z values must be positive")

    def phi(x: float) -> float:
        return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    rows = {}
    for n in assumed_fixes_per_layer:
        if n < 1:
            raise ValueError("fixes per layer must be at least 1")
        se = math.sqrt(2) * assumed_sigma_m / math.sqrt(n)
        half_width = assumed_z90 * se
        slack = assumed_margin_m - half_width
        # Power to declare equivalence when the true difference is
        # zero: the observed difference must land within +/-slack.
        power = math.erf(slack / (se * math.sqrt(2))) if slack > 0 else 0.0
        # Probability the ordinary test is non-significant when the
        # true difference equals the full assumed margin.
        nonsig = phi(assumed_z95 - assumed_margin_m / se) - phi(
            -assumed_z95 - assumed_margin_m / se
        )
        rows[f"n_{n}_per_layer"] = {
            "assumed_fixes_per_layer": n,
            "standard_error_of_difference_m": round(se, 6),
            "equivalence_interval_half_width_m": round(half_width, 6),
            "equivalence_possible_at_zero_observed_difference": slack > 0,
            "power_to_declare_equivalence_at_true_zero": round(power, 6),
            "nonsignificant_probability_at_true_difference_equals_margin":
                round(nonsig, 6),
        }
    # Smallest n at which equivalence is arithmetically possible,
    # and n for assumed 80% power at true zero (slack/SE must reach
    # the assumed 90th-percentile multiplier 1.281552).
    min_possible = math.floor(
        (assumed_z90 * math.sqrt(2) * assumed_sigma_m / assumed_margin_m) ** 2
    ) + 1
    se_for_80 = assumed_margin_m / (assumed_z90 + 1.281552)
    n_for_80 = math.ceil(2 * assumed_sigma_m**2 / se_for_80**2)
    return {
        "assumed_sigma_per_axis_m": assumed_sigma_m,
        "assumed_equivalence_margin_m": assumed_margin_m,
        "minimum_fixes_per_layer_for_equivalence_to_be_possible": min_possible,
        "fixes_per_layer_for_80_percent_equivalence_power_at_true_zero": n_for_80,
        "by_assumed_fixes_per_layer": rows,
    }


def fleet_maximum_error_sensitivity(
    assumed_sigma_m: float = 10.0,
    assumed_limit_m: float = 50.0,
    assumed_fix_counts: tuple[int, ...] = (
        100, 1_000, 10_000, 100_000, 1_000_000, 10_000_000),
) -> dict[str, object]:
    """A per-fix percentile does not bound the fleet's worst fix.

    Exact Rayleigh/order-statistic arithmetic under stated
    premises, not a claim about any real layer or user count:
    radial errors are assumed independent Rayleigh with assumed
    per-axis sigma, so one fix exceeds an assumed limit L with
    probability exp(-L^2/(2*sigma^2)), N assumed fixes expect
    N times that many exceedances, at least one occurs with
    probability 1-(1-p)^N, and the median of the maximum of N
    fixes is sigma*sqrt(-2*ln(1-0.5^(1/N))). A layer can meet a
    per-fix P80 or even P99.9 target while its worst user of the
    day is far beyond the limit, simply because the fleet draws
    from the tail millions of times. Correlated/common-mode
    errors break the independence premise and can make
    exceedances arrive together; they do not rescue the claim.
    No value states any real sigma, limit or fix count.
    """
    if assumed_sigma_m <= 0:
        raise ValueError("sigma must be positive")
    if assumed_limit_m <= 0:
        raise ValueError("limit must be positive")
    p_exceed = math.exp(
        -assumed_limit_m**2 / (2 * assumed_sigma_m**2))
    rows = {}
    for n in assumed_fix_counts:
        if n < 1:
            raise ValueError("fix counts must be at least 1")
        median_max = assumed_sigma_m * math.sqrt(
            -2 * math.log(1 - 0.5 ** (1 / n)))
        rows[f"n_{n}_fixes"] = {
            "assumed_fixes": n,
            "median_of_maximum_radial_error_m": round(median_max, 6),
            "expected_fixes_beyond_limit": round(n * p_exceed, 6),
            "probability_at_least_one_beyond_limit": round(
                1 - (1 - p_exceed) ** n, 6),
        }
    # Sigma at which an assumed 1,000,000 fixes keep the median
    # maximum at the limit, and at which the chance of any fix
    # beyond the limit falls to an assumed 1%.
    n_ref = 1_000_000
    median_factor = math.sqrt(-2 * math.log(1 - 0.5 ** (1 / n_ref)))
    p_for_one_percent = 1 - 0.99 ** (1 / n_ref)
    return {
        "assumed_sigma_per_axis_m": assumed_sigma_m,
        "assumed_limit_m": assumed_limit_m,
        "per_fix_p80_m": round(
            assumed_sigma_m * math.sqrt(-2 * math.log(0.2)), 6),
        "per_fix_p99_9_m": round(
            assumed_sigma_m * math.sqrt(-2 * math.log(0.001)), 6),
        "per_fix_probability_beyond_limit": p_exceed,
        "sigma_for_median_maximum_at_limit_at_1m_fixes_m": round(
            assumed_limit_m / median_factor, 6),
        "sigma_for_1_percent_any_exceedance_at_1m_fixes_m": round(
            assumed_limit_m
            / math.sqrt(-2 * math.log(p_for_one_percent)), 6),
        "by_assumed_fix_count": rows,
    }


def coverage_weighting_sensitivity(
    assumed_dense_area_share: float = 0.10,
    assumed_dense_population_share: float = 0.80,
    assumed_dense_coverage: float = 0.99,
    assumed_sparse_coverage_values: tuple[float, ...] = (
        0.0, 0.25, 0.50, 0.75, 0.90, 1.0),
    assumed_target_coverage: float = 0.95,
) -> dict[str, object]:
    """Population-weighted coverage is not area-weighted coverage.

    Exact two-zone arithmetic under stated premises, not a claim
    about any real settlement pattern: an assumed dense zone holds
    an assumed share of the area and a different assumed share of
    the population, each zone has an assumed covered fraction, and
    the two headline coverages weight the same two fractions by
    population and by area. A service concentrated where people
    are can report high population coverage while most of the
    territory -- roads, farms, rivers, borders, disaster areas
    with few residents -- is uncovered, and the reverse weighting
    hides uncovered people. Inverting the arithmetic shows how
    much sparse-zone coverage each reading of an assumed target
    actually demands. No value states any real area, population
    share, coverage or target.
    """
    for name, value in (
            ("dense area share", assumed_dense_area_share),
            ("dense population share", assumed_dense_population_share)):
        if not 0.0 < value < 1.0:
            raise ValueError(f"{name} must lie strictly between 0 and 1")
    if not 0.0 <= assumed_dense_coverage <= 1.0:
        raise ValueError("dense coverage must lie between 0 and 1")
    if not 0.0 < assumed_target_coverage <= 1.0:
        raise ValueError("target coverage must lie in (0, 1]")
    rows = {}
    for sparse in assumed_sparse_coverage_values:
        if not 0.0 <= sparse <= 1.0:
            raise ValueError("sparse coverage must lie between 0 and 1")
        population = (assumed_dense_population_share
                      * assumed_dense_coverage
                      + (1 - assumed_dense_population_share) * sparse)
        area = (assumed_dense_area_share * assumed_dense_coverage
                + (1 - assumed_dense_area_share) * sparse)
        rows[f"sparse_{sparse:.2f}"] = {
            "assumed_sparse_coverage": sparse,
            "population_weighted_coverage": round(population, 6),
            "area_weighted_coverage": round(area, 6),
            "gap_percentage_points": round(
                (population - area) * 100, 6),
            "uncovered_per_million_assumed_people": round(
                (1 - population) * 1_000_000, 6),
        }
    sparse_for_population = (
        (assumed_target_coverage
         - assumed_dense_population_share * assumed_dense_coverage)
        / (1 - assumed_dense_population_share))
    sparse_for_area = (
        (assumed_target_coverage
         - assumed_dense_area_share * assumed_dense_coverage)
        / (1 - assumed_dense_area_share))
    return {
        "assumed_dense_area_share": assumed_dense_area_share,
        "assumed_dense_population_share": assumed_dense_population_share,
        "assumed_dense_coverage": assumed_dense_coverage,
        "assumed_target_coverage": assumed_target_coverage,
        "sparse_coverage_needed_for_population_target": round(
            sparse_for_population, 6),
        "sparse_coverage_needed_for_area_target": round(
            sparse_for_area, 6),
        "by_assumed_sparse_coverage": rows,
    }

def coverage_diminishing_returns_sensitivity(
    assumed_site_footprint_fractions: tuple[float, ...] = (
        0.05, 0.10, 0.20),
    assumed_target_coverages: tuple[float, ...] = (
        0.50, 0.80, 0.90, 0.95, 0.99, 0.999),
) -> dict[str, object]:
    """The last coverage point costs far more sites than the first.

    Exact arithmetic under stated premises, not a claim about any
    real network: each assumed site covers an assumed fraction f
    of the territory, sited without coordination with the coverage
    already present, so each site removes fraction f of the
    still-uncovered remainder and coverage after n sites is
    1 - (1 - f)**n. Site count is therefore logarithmic in the
    uncovered remainder: halving what is uncovered always costs
    the same number of sites, so going from an assumed 90% to 99%
    covered costs as many sites as going from nothing to 90%, and
    the marginal sites per extra percentage point grow as
    1 / (1 - coverage). Planned siting that deliberately targets
    uncovered territory does better than this uncoordinated bound,
    which is exactly why the siting rule belongs beside any
    coverage-versus-cost claim. No value states any real footprint,
    site count, coverage or cost.
    """
    for coverage in assumed_target_coverages:
        if not 0.0 < coverage < 1.0:
            raise ValueError(
                "target coverage must lie strictly between 0 and 1")
    rows = {}
    for fraction in assumed_site_footprint_fractions:
        if not 0.0 < fraction < 1.0:
            raise ValueError(
                "site footprint fraction must lie strictly "
                "between 0 and 1")
        by_coverage = {}
        for coverage in assumed_target_coverages:
            sites = (math.log(1 - coverage)
                     / math.log(1 - fraction))
            marginal = (1.0 / ((1 - coverage)
                               * (-math.log(1 - fraction))) / 100)
            by_coverage[f"coverage_{coverage:.3f}"] = {
                "assumed_target_coverage": coverage,
                "assumed_sites_needed": round(sites, 6),
                "marginal_assumed_sites_per_percentage_point":
                    round(marginal, 6),
                "overlap_share_of_new_site_footprint": coverage,
            }
        rows[f"footprint_{fraction:.2f}"] = by_coverage
    return {
        "by_assumed_site_footprint_fraction": rows,
        "sites_90_to_99_over_sites_0_to_90": 1.0,
    }


def signal_coverage_vs_fix_coverage_sensitivity(
    assumed_mean_transmitters_in_range: tuple[float, ...] = (
        2.0, 3.0, 5.0, 8.0),
    assumed_minimum_counts: tuple[int, ...] = (1, 3, 4, 5),
    assumed_target_probabilities: tuple[float, ...] = (
        0.95, 0.99),
) -> dict[str, object]:
    """Signal coverage is not position-fix coverage.

    Exact Poisson arithmetic under stated premises, not a claim
    about any real network: the count of transmitters in range at
    a point is assumed Poisson with assumed mean lambda, so the
    probability of at least k in range is the Poisson upper tail.
    One signal in range is communication coverage; a position fix
    needs several transmitters at once, so the same assumed mean
    that puts at least one transmitter in range almost everywhere
    can leave a fix unavailable in a large share of places, and
    reaching an assumed fix probability needs a far higher mean
    density than the same probability for one signal. Planned
    siting and measured geometry do better or worse than this
    random-placement bound, which is exactly why the minimum
    count and the density belong beside any coverage claim. No
    value states any real density, coverage or requirement.
    """
    for count in assumed_minimum_counts:
        if count < 1:
            raise ValueError("minimum count must be at least 1")
    for target in assumed_target_probabilities:
        if not 0.0 < target < 1.0:
            raise ValueError(
                "target probability must lie strictly "
                "between 0 and 1")

    def at_least(mean: float, count: int) -> float:
        return 1.0 - sum(
            math.exp(-mean) * mean ** i / math.factorial(i)
            for i in range(count))

    rows = {}
    for mean in assumed_mean_transmitters_in_range:
        if mean <= 0.0:
            raise ValueError("assumed mean must be positive")
        rows[f"mean_{mean:.1f}"] = {
            f"at_least_{count}": round(at_least(mean, count), 6)
            for count in assumed_minimum_counts
        }
    needed = {}
    for count in assumed_minimum_counts:
        by_target = {}
        for target in assumed_target_probabilities:
            low, high = 0.0, 100.0
            for _ in range(80):
                middle = (low + high) / 2
                if at_least(middle, count) < target:
                    low = middle
                else:
                    high = middle
            by_target[f"target_{target:.2f}"] = round(
                (low + high) / 2, 6)
        needed[f"at_least_{count}"] = by_target
    return {
        "by_assumed_mean_transmitters_in_range": rows,
        "assumed_mean_needed_by_minimum_count": needed,
        "mean_ratio_at_least_4_over_at_least_1_at_0.95": round(
            needed["at_least_4"]["target_0.95"]
            / needed["at_least_1"]["target_0.95"], 6)
        if 1 in assumed_minimum_counts
        and 4 in assumed_minimum_counts
        and 0.95 in assumed_target_probabilities else None,
    }

def series_chain_availability_sensitivity(
    assumed_per_link_availabilities: tuple[float, ...] = (
        0.99, 0.999, 0.9999),
    assumed_link_counts: tuple[int, ...] = (1, 3, 5, 8, 10),
    assumed_end_to_end_targets: tuple[float, ...] = (0.99, 0.999),
    assumed_weak_link_availability: float = 0.99,
    assumed_strong_link_availability: float = 0.9999,
    assumed_strong_link_count: int = 4,
) -> dict[str, object]:
    """End-to-end availability is a product, not a headline link.

    Exact arithmetic under stated premises, not a claim about any
    real service: a delivered position needs every link in series
    at once -- transmitters up, time synchronisation, assistance
    or backhaul, site power, receiver software -- so under an
    assumed independence premise the end-to-end availability is
    the product of the per-link availabilities. Five assumed
    links at an assumed 99.9% each deliver about 99.50% end to
    end, not 99.9%, and five at an assumed 99% deliver about
    95.10%. Meeting an assumed end-to-end target with equal links
    forces each link far above the target, and one weak link caps
    the whole chain near its own value however strong the rest
    are; duplicating the weak link in parallel, not polishing the
    strong ones, is what lifts the chain. Correlated failures make
    the product optimistic, which is why the chain inventory and
    the per-link budget belong beside any availability claim. No
    value states any real link, chain or requirement.
    """
    for availability in assumed_per_link_availabilities:
        if not 0.0 < availability < 1.0:
            raise ValueError(
                "per-link availability must lie strictly "
                "between 0 and 1")
    for target in assumed_end_to_end_targets:
        if not 0.0 < target < 1.0:
            raise ValueError(
                "end-to-end target must lie strictly "
                "between 0 and 1")
    for count in assumed_link_counts:
        if count < 1:
            raise ValueError("link count must be at least 1")
    if not 0.0 < assumed_weak_link_availability < 1.0:
        raise ValueError("weak-link availability out of range")
    if not 0.0 < assumed_strong_link_availability < 1.0:
        raise ValueError("strong-link availability out of range")
    if assumed_strong_link_count < 1:
        raise ValueError("strong-link count must be at least 1")

    rows = {}
    for availability in assumed_per_link_availabilities:
        rows[f"per_link_{availability:.4f}"] = {
            f"links_{count}": {
                "end_to_end": round(availability ** count, 6),
                "downtime_hours_per_year": round(
                    (1.0 - availability ** count) * 8_760.0, 2),
            }
            for count in assumed_link_counts
        }
    required = {}
    for target in assumed_end_to_end_targets:
        required[f"target_{target:.3f}"] = {
            f"links_{count}": {
                "required_per_link": round(
                    target ** (1.0 / count), 6),
                "downtime_hours_per_link_year": round(
                    (1.0 - target ** (1.0 / count)) * 8_760.0, 3),
            }
            for count in assumed_link_counts
            if count > 1
        }
    strong = assumed_strong_link_availability ** (
        assumed_strong_link_count)
    weak_chain = strong * assumed_weak_link_availability
    duplicated_weak = 1.0 - (
        1.0 - assumed_weak_link_availability) ** 2
    return {
        "by_assumed_per_link_availability": rows,
        "required_per_link_by_assumed_target": required,
        "weak_link_chain": {
            "end_to_end": round(weak_chain, 6),
            "downtime_hours_per_year": round(
                (1.0 - weak_chain) * 8_760.0, 2),
            "cap_if_strong_links_were_perfect": round(
                assumed_weak_link_availability, 6),
            "end_to_end_with_weak_link_duplicated": round(
                strong * duplicated_weak, 6),
            "downtime_hours_per_year_duplicated": round(
                (1.0 - strong * duplicated_weak) * 8_760.0, 2),
        },
    }


def common_cause_redundancy_sensitivity(
    assumed_per_link_unavailabilities: tuple[float, ...] = (
        0.01, 0.001),
    assumed_common_cause_fractions: tuple[float, ...] = (
        0.0, 0.01, 0.05, 0.1, 0.25, 0.5),
    assumed_redundant_counts: tuple[int, ...] = (2, 3),
    assumed_target_unavailabilities: tuple[float, ...] = (
        0.001, 0.0001),
) -> dict[str, object]:
    """Parallel redundancy is capped by what fails together.

    Exact arithmetic under stated premises, not a claim about any
    real service: duplicating a link only squares its
    unavailability if the copies fail independently. Under an
    assumed common-cause fraction beta of each link's failures
    -- shared site power, shared backhaul, shared software,
    shared flood or interference -- the beta-factor model gives
    system unavailability beta*q + (1-beta)*q**n for n assumed
    copies each with assumed unavailability q. Two assumed 99%
    links read 99.99% only at beta zero; at an assumed beta of
    0.1 they read about 99.891%, and a third copy then gains
    under an hour a year, because the common-cause floor, not
    the copy count, is the service. Diversity that lowers beta
    therefore outranks another identical copy. No value states
    any real link, fraction or requirement.
    """
    for q in assumed_per_link_unavailabilities:
        if not 0.0 < q < 1.0:
            raise ValueError(
                "per-link unavailability must lie strictly "
                "between 0 and 1")
    for beta in assumed_common_cause_fractions:
        if not 0.0 <= beta <= 1.0:
            raise ValueError(
                "common-cause fraction must lie between 0 and 1")
    for count in assumed_redundant_counts:
        if count < 2:
            raise ValueError("redundant count must be at least 2")
    for target in assumed_target_unavailabilities:
        if not 0.0 < target < 1.0:
            raise ValueError(
                "target unavailability must lie strictly "
                "between 0 and 1")

    rows = {}
    for q in assumed_per_link_unavailabilities:
        rows[f"per_link_unavailability_{q:.3f}"] = {
            f"beta_{beta:.2f}": {
                f"copies_{count}": {
                    "availability": round(
                        1.0 - (beta * q
                               + (1.0 - beta) * q ** count), 6),
                    "downtime_hours_per_year": round(
                        (beta * q
                         + (1.0 - beta) * q ** count) * 8_760.0, 3),
                }
                for count in assumed_redundant_counts
            }
            for beta in assumed_common_cause_fractions
        }
    # Largest beta that still meets an assumed target with two
    # assumed copies; negative means even beta zero misses it.
    max_beta = {}
    for q in assumed_per_link_unavailabilities:
        max_beta[f"per_link_unavailability_{q:.3f}"] = {
            f"target_unavailability_{target:.4f}": round(
                (target - q ** 2) / (q - q ** 2), 6)
            for target in assumed_target_unavailabilities
        }
    return {
        "by_assumed_unavailability_and_beta": rows,
        "max_common_cause_fraction_two_copies": max_beta,
    }


def failover_gap_sensitivity(
    assumed_primary_mtbf_hours: tuple[float, ...] = (
        100.0, 1_000.0, 10_000.0),
    assumed_switchover_gaps_seconds: tuple[float, ...] = (
        1.0, 10.0, 60.0, 600.0, 3_600.0),
    assumed_target_unavailabilities: tuple[float, ...] = (
        0.001, 0.0001),
    assumed_dormant_mtbf_hours: tuple[float, ...] = (
        1_000.0, 10_000.0),
    assumed_proof_test_intervals_hours: tuple[float, ...] = (
        24.0, 168.0, 720.0, 8_760.0),
) -> dict[str, object]:
    """Redundancy is not instant, and an untested standby may be dead.

    Exact arithmetic under stated premises, not a claim about any
    real service. Two gaps hide inside every parallel-redundancy
    figure. First, switchover takes time: with an assumed primary
    MTBF the expected failures a year are 8760/MTBF, and each one
    costs the assumed detection-plus-switchover gap even when the
    standby works perfectly, so gap downtime alone is
    gap/(MTBF*3600) of the year. An assumed 1,000 h MTBF fails
    about 8.76 times a year; an assumed one-hour gap then spends
    about 8.76 h/year -- the whole assumed 99.9% budget -- before
    any repair, common cause or standby failure is counted.
    Second, a standby that only runs on demand can fail silently
    between proof tests: under an assumed dormant failure rate
    lambda and proof-test interval T, the average probability it
    is already dead when demanded is exactly
    1 - (1-exp(-lambda*T))/(lambda*T), about lambda*T/2. An
    assumed dormant MTBF of 10,000 h proof-tested only yearly is
    dead on demand about a third of the time; tested monthly,
    about 3.5%; weekly, under 1%. No value states any real MTBF,
    gap, interval or requirement.
    """
    for mtbf in assumed_primary_mtbf_hours:
        if mtbf <= 0.0:
            raise ValueError("primary MTBF must be positive")
    for gap in assumed_switchover_gaps_seconds:
        if gap < 0.0:
            raise ValueError("switchover gap must not be negative")
    for target in assumed_target_unavailabilities:
        if not 0.0 < target < 1.0:
            raise ValueError(
                "target unavailability must lie strictly "
                "between 0 and 1")
    for mtbf in assumed_dormant_mtbf_hours:
        if mtbf <= 0.0:
            raise ValueError("dormant MTBF must be positive")
    for interval in assumed_proof_test_intervals_hours:
        if interval <= 0.0:
            raise ValueError("proof-test interval must be positive")

    gap_rows = {}
    for mtbf in assumed_primary_mtbf_hours:
        failures_per_year = 8_760.0 / mtbf
        gap_rows[f"primary_mtbf_{mtbf:.0f}h"] = {
            "expected_failures_per_year": round(failures_per_year, 4),
            "gap_downtime_hours_per_year": {
                f"gap_{gap:.0f}s": round(
                    failures_per_year * gap / 3_600.0, 4)
                for gap in assumed_switchover_gaps_seconds
            },
            # Largest gap whose downtime alone still fits an
            # assumed target; any other downtime shrinks it.
            "max_gap_seconds_for_target": {
                f"target_unavailability_{target:.4f}": round(
                    target * mtbf * 3_600.0, 2)
                for target in assumed_target_unavailabilities
            },
        }
    dormant_rows = {}
    for mtbf in assumed_dormant_mtbf_hours:
        dormant_rows[f"dormant_mtbf_{mtbf:.0f}h"] = {}
        for interval in assumed_proof_test_intervals_hours:
            x = interval / mtbf
            pfd = 1.0 - (1.0 - math.exp(-x)) / x
            dormant_rows[f"dormant_mtbf_{mtbf:.0f}h"][
                f"proof_test_{interval:.0f}h"] = {
                "probability_dead_on_demand": round(pfd, 6),
            }
    return {
        "switchover_gap_by_assumed_primary_mtbf": gap_rows,
        "standby_dead_on_demand_by_assumed_proof_test": dormant_rows,
    }

def spare_stockout_sensitivity(
    assumed_fleet_failures_per_year: tuple[float, ...] = (
        2.0, 10.0, 50.0),
    assumed_lead_times_days: tuple[float, ...] = (
        7.0, 30.0, 90.0, 180.0),
    assumed_spares_on_shelf: tuple[int, ...] = (0, 1, 2, 3, 5),
    assumed_stockout_target: float = 0.01,
) -> dict[str, object]:
    """Repair time is capped by the shelf, not only by the crew.

    Exact Poisson arithmetic under stated premises, not a claim
    about any real fleet, part or supplier. Failures needing a
    part arrive at an assumed fleet rate; during an assumed
    replenishment lead time the expected demand is
    mu = rate * lead_days / 365, and with s spares on the shelf
    a stockout -- a failure with no part to fit -- has exact
    probability P(N > s) for N Poisson(mu). At an assumed
    10 failures a year and an assumed 90-day lead time
    (mu about 2.47), even 3 assumed spares still stock out
    about 23.5% of replenishment cycles and 7 are needed for
    an assumed 1% target; at an assumed 50 a year and 90 days
    (mu about 12.33), 5 spares stock out about 98.3% of cycles
    and 21 are needed for 1%. Halving the lead time roughly
    halves mu, so lead time and shelf stock are substitutes
    that must be priced together. No value states any real
    failure rate, lead time, stock level or requirement.
    """
    for rate in assumed_fleet_failures_per_year:
        if rate <= 0.0:
            raise ValueError("fleet failure rate must be positive")
    for lead in assumed_lead_times_days:
        if lead <= 0.0:
            raise ValueError("lead time must be positive")
    for spares in assumed_spares_on_shelf:
        if spares < 0:
            raise ValueError("spares must not be negative")
    if not 0.0 < assumed_stockout_target < 1.0:
        raise ValueError(
            "stockout target must lie strictly between 0 and 1")

    def stockout(mu: float, spares: int) -> float:
        return 1.0 - sum(
            math.exp(-mu) * mu ** k / math.factorial(k)
            for k in range(spares + 1))

    rows = {}
    for rate in assumed_fleet_failures_per_year:
        rows[f"failures_{rate:.0f}_per_year"] = {}
        for lead in assumed_lead_times_days:
            mu = rate * lead / 365.0
            needed = 0
            while stockout(mu, needed) > assumed_stockout_target:
                needed += 1
            rows[f"failures_{rate:.0f}_per_year"][
                f"lead_{lead:.0f}d"] = {
                "expected_demand_in_lead_time": round(mu, 4),
                "stockout_probability_by_spares": {
                    f"spares_{spares}": round(
                        stockout(mu, spares), 6)
                    for spares in assumed_spares_on_shelf
                },
                "spares_needed_for_target": needed,
            }
    return {
        "stockout_by_assumed_rate_lead_time_and_spares": rows,
    }

def repair_crew_queue_sensitivity(
    assumed_fleet_failures_per_year: tuple[float, ...] = (
        10.0, 50.0, 100.0, 200.0),
    assumed_mean_repair_days: tuple[float, ...] = (1.0, 3.0, 7.0),
    assumed_crews: tuple[int, ...] = (1, 2, 3, 5),
) -> dict[str, object]:
    """Mean crew capacity equal to demand is not a repair service.

    Exact M/M/c (Erlang C) arithmetic under stated premises,
    not a claim about any real fleet, crew or region. Failures
    needing a crew arrive as an assumed Poisson stream at rate
    lambda per day; each of c assumed crews repairs in an
    assumed mean of d days (rate mu = 1/d per crew), so the
    offered load is a = lambda/mu and utilisation is
    rho = a/c. The exact probability that a failure must wait
    for a free crew is the Erlang C formula, and the mean
    queue wait before repair even starts is
    Pw / (c*mu - lambda) days, which diverges as rho
    approaches 1 and has no steady state at rho >= 1. At an
    assumed 50 failures a year with an assumed 7-day mean
    repair, one assumed crew runs at rho about 0.959 and the
    mean wait is about 163 days -- the queue, not the repair,
    is the outage -- while 2 assumed crews wait about
    2.09 days and 3 about 0.28 days. At an assumed
    100 a year and 7 days, 2 assumed crews again sit at rho
    about 0.959 with about 80 days mean wait, and 5 assumed
    crews bring it to about 0.12 days. Correlated failures
    (storm, flood, shared power) break the Poisson premise
    and make waits worse, so this is a floor, not a promise.
    No value states any real failure rate, repair time, crew
    count or requirement.
    """
    for rate in assumed_fleet_failures_per_year:
        if rate <= 0.0:
            raise ValueError("fleet failure rate must be positive")
    for days in assumed_mean_repair_days:
        if days <= 0.0:
            raise ValueError("mean repair days must be positive")
    for crews in assumed_crews:
        if crews < 1:
            raise ValueError("crews must be at least 1")

    def erlang_c(crews: int, load: float) -> float:
        rho = load / crews
        if rho >= 1.0:
            return 1.0
        head = sum(
            load ** k / math.factorial(k) for k in range(crews))
        tail = (load ** crews / math.factorial(crews)
                / (1.0 - rho))
        return tail / (head + tail)

    rows = {}
    for rate in assumed_fleet_failures_per_year:
        rows[f"failures_{rate:.0f}_per_year"] = {}
        for days in assumed_mean_repair_days:
            lam = rate / 365.0
            mu = 1.0 / days
            load = lam / mu
            by_crews = {}
            for crews in assumed_crews:
                rho = load / crews
                pw = erlang_c(crews, load)
                by_crews[f"crews_{crews}"] = {
                    "utilisation": round(rho, 6),
                    "probability_of_waiting": round(pw, 6),
                    "mean_queue_wait_days": (
                        None if rho >= 1.0 else round(
                            pw / (crews * mu - lam), 6)),
                }
            rows[f"failures_{rate:.0f}_per_year"][
                f"repair_{days:.0f}d"] = {
                "offered_load_erlangs": round(load, 6),
                "by_crews": by_crews,
            }
    return {"queue_by_assumed_rate_repair_and_crews": rows}


def depot_travel_time_sensitivity(
    assumed_service_areas_km2: tuple[float, ...] = (
        100_000.0, 1_000_000.0),
    assumed_depot_counts: tuple[int, ...] = (1, 4, 9, 25, 100),
    assumed_road_circuity: float = 1.3,
    assumed_effective_speed_kmh: float = 50.0,
    assumed_mean_travel_targets_h: tuple[float, ...] = (
        1.0, 2.0, 4.0),
) -> dict[str, object]:
    """Travel distance is charged before repair can start.

    Exact square-cell geometry under stated premises, not a
    claim about any real region, road or depot. Each of k
    assumed depots serves an assumed square cell of side
    L = sqrt(A/k) km from its centre, and a failed site is
    uniformly placed in the cell, so the exact mean distance
    to the depot is L*(sqrt(2)+ln(1+sqrt(2)))/6, about
    0.3826*L, and the worst case (a corner) is L/sqrt(2),
    about 0.7071*L. Road distance is the straight distance
    times an assumed circuity factor, and travel time divides
    by an assumed effective speed. At an assumed
    1,000,000 km2 with assumed circuity 1.3 and assumed
    50 km/h, one assumed depot means about 382.6 km mean
    (707.1 km worst) and about 9.95 h mean travel (18.38 h
    worst) before repair starts; 9 assumed depots still mean
    about 3.32 h, and 25 about 1.99 h. Inverting the mean,
    that assumed area needs at least 7 assumed depots for an
    assumed 4 h mean travel target, 25 for 2 h and 99 for
    1 h: halving mean travel takes four times the depots,
    because distance falls only with sqrt(k). Real sites
    cluster, depots are rarely centred and roads, rivers and
    season break the uniform premise, so this is a floor, not
    a promise. No value states any real area, depot count,
    speed or requirement.
    """
    for area in assumed_service_areas_km2:
        if area <= 0.0:
            raise ValueError("service area must be positive")
    for depots in assumed_depot_counts:
        if depots < 1:
            raise ValueError("depot count must be at least 1")
    if assumed_road_circuity < 1.0:
        raise ValueError("road circuity must be at least 1")
    if assumed_effective_speed_kmh <= 0.0:
        raise ValueError("effective speed must be positive")
    for target in assumed_mean_travel_targets_h:
        if target <= 0.0:
            raise ValueError("travel target must be positive")

    mean_factor = (math.sqrt(2.0)
                   + math.log(1.0 + math.sqrt(2.0))) / 6.0
    rows = {}
    for area in assumed_service_areas_km2:
        by_depots = {}
        for depots in assumed_depot_counts:
            side = math.sqrt(area / depots)
            mean_km = mean_factor * side
            worst_km = side / math.sqrt(2.0)
            by_depots[f"depots_{depots}"] = {
                "cell_side_km": round(side, 6),
                "mean_distance_km": round(mean_km, 6),
                "worst_distance_km": round(worst_km, 6),
                "mean_travel_h": round(
                    mean_km * assumed_road_circuity
                    / assumed_effective_speed_kmh, 6),
                "worst_travel_h": round(
                    worst_km * assumed_road_circuity
                    / assumed_effective_speed_kmh, 6),
            }
        needed = {}
        for target in assumed_mean_travel_targets_h:
            exact = area * (mean_factor * assumed_road_circuity
                            / (assumed_effective_speed_kmh
                               * target)) ** 2
            needed[f"mean_travel_{target:.0f}h"] = math.ceil(exact)
        rows[f"area_{area:.0f}_km2"] = {
            "by_depots": by_depots,
            "depots_needed_for_mean_travel_target": needed,
        }
    return {"travel_by_assumed_area_and_depots": rows}



def first_time_fix_sensitivity(
    assumed_first_time_fix_rates: tuple[float, ...] = (
        0.95, 0.85, 0.70, 0.50),
    assumed_base_utilisations: tuple[float, ...] = (0.60, 0.80),
    assumed_mean_travel_per_visit_h: float = 4.0,
    assumed_effective_utilisation_target: float = 0.80,
) -> dict[str, object]:
    """A repair not fixed first time is charged again in full.

    Exact geometric arithmetic under stated premises, not a
    claim about any real crew, site or fault. Each assumed
    visit independently resolves the fault with assumed
    probability p and costs the same assumed mean work and
    travel as the first, so expected visits are 1/p, the
    chance of at least a second visit is 1-p and of at
    least a third is (1-p)^2, and crew utilisation sized
    for one visit per fault, rho0, becomes rho0/p. At an
    assumed p of 0.70, expected visits are about 1.43
    (about 42.9% extra work, 30% of faults revisited, 9%
    visited at least three times) and assumed mean travel
    of 4 h per visit becomes about 5.71 h per fault; an
    assumed base utilisation of 0.80 becomes about 1.14,
    above 1, so the repair queue has no steady state at
    all, while assumed p of 0.85 already lifts it to about
    0.94. Keeping effective utilisation at or below an
    assumed 0.80 target needs p at least rho0/0.80, which
    at assumed rho0 of 0.80 means a perfect first-time fix.
    Real repeat visits are not independent -- the faults
    that survive a first visit are the hard ones, and a
    missing spare or wrong diagnosis repeats -- so this is
    a floor, not a promise. No value states any real fix
    rate, utilisation, travel time or requirement.
    """
    for rate in assumed_first_time_fix_rates:
        if not 0.0 < rate <= 1.0:
            raise ValueError("first-time fix rate must be in (0, 1]")
    for utilisation in assumed_base_utilisations:
        if not 0.0 < utilisation < 1.0:
            raise ValueError("base utilisation must be in (0, 1)")
    if assumed_mean_travel_per_visit_h <= 0.0:
        raise ValueError("mean travel per visit must be positive")
    if not 0.0 < assumed_effective_utilisation_target < 1.0:
        raise ValueError("utilisation target must be in (0, 1)")

    rows = {}
    for rate in assumed_first_time_fix_rates:
        by_utilisation = {}
        for utilisation in assumed_base_utilisations:
            effective = utilisation / rate
            by_utilisation[f"base_utilisation_{utilisation:.2f}"] = {
                "effective_utilisation": round(effective, 6),
                "queue_has_steady_state": effective < 1.0,
                "min_first_time_fix_for_target": round(
                    utilisation
                    / assumed_effective_utilisation_target, 6),
            }
        rows[f"first_time_fix_{rate:.2f}"] = {
            "expected_visits_per_fault": round(1.0 / rate, 6),
            "extra_work_fraction": round(1.0 / rate - 1.0, 6),
            "probability_at_least_second_visit": round(
                1.0 - rate, 6),
            "probability_at_least_third_visit": round(
                (1.0 - rate) ** 2, 6),
            "expected_travel_h_per_fault": round(
                assumed_mean_travel_per_visit_h / rate, 6),
            "by_base_utilisation": by_utilisation,
        }
    return {"revisits_by_assumed_first_time_fix_rate": rows}

def repair_time_variability_sensitivity(
    assumed_service_cv: tuple[float, ...] = (0.0, 0.5, 1.0, 2.0, 3.0),
    assumed_utilisations: tuple[float, ...] = (0.50, 0.80),
    assumed_mean_repair_days: float = 7.0,
    assumed_mean_wait_target_days: float = 7.0,
) -> dict[str, object]:
    """Same mean repair time, longer queue: variability is charged.

    Exact M/G/1 Pollaczek-Khinchine arithmetic under stated
    premises, not a claim about any real crew, site or fault.
    One assumed crew, assumed Poisson arrivals and assumed
    independent repair times with assumed mean E[S] and
    coefficient of variation Cs = sd/mean give mean queue
    wait Wq = rho/(1-rho) * (1+Cs^2)/2 * E[S], so at fixed
    mean and utilisation the wait scales with (1+Cs^2)/2:
    0.5 for deterministic repair, 1 for exponential
    (Cs = 1, the usual hidden premise) and 2.5 / 5 at
    assumed Cs of 2 / 3. At assumed mean repair of 7 days
    and assumed utilisation of 0.80, mean wait is about
    14 / 28 / 70 / 140 days at assumed Cs of 0 / 1 / 2 / 3
    -- the mean repair never changed. Holding mean wait at
    or below an assumed 7-day target caps utilisation at
    about 0.67 deterministic, 0.50 exponential and only
    about 0.29 / 0.17 at assumed Cs of 2 / 3. Correlated
    arrivals and repairs (storms, shared spares, one hard
    fault class) break the premises and worsen the wait,
    so this is a floor, not a promise. No value states any
    real repair time, variability, utilisation or
    requirement.
    """
    for cv in assumed_service_cv:
        if cv < 0.0:
            raise ValueError("service CV must be non-negative")
    for utilisation in assumed_utilisations:
        if not 0.0 < utilisation < 1.0:
            raise ValueError("utilisation must be in (0, 1)")
    if assumed_mean_repair_days <= 0.0:
        raise ValueError("mean repair must be positive")
    if assumed_mean_wait_target_days <= 0.0:
        raise ValueError("mean wait target must be positive")
    rows = {}
    for cv in assumed_service_cv:
        factor = (1.0 + cv ** 2) / 2.0
        by_utilisation = {}
        for utilisation in assumed_utilisations:
            wait = (utilisation / (1.0 - utilisation)
                    * factor * assumed_mean_repair_days)
            by_utilisation[f"utilisation_{utilisation:.2f}"] = {
                "mean_queue_wait_days": round(wait, 6),
                "mean_time_in_system_days": round(
                    wait + assumed_mean_repair_days, 6),
            }
        bound = (assumed_mean_wait_target_days
                 / (factor * assumed_mean_repair_days))
        rows[f"service_cv_{cv:.1f}"] = {
            "variability_factor_vs_exponential": round(factor, 6),
            "by_utilisation": by_utilisation,
            "max_utilisation_for_wait_target": round(
                bound / (1.0 + bound), 6),
        }
    return {"queue_wait_by_assumed_service_cv": rows}


def inspection_detection_delay_sensitivity(
    assumed_inspection_intervals_days: tuple[float, ...] = (
        1.0, 7.0, 30.0, 90.0),
    assumed_detection_probabilities: tuple[float, ...] = (
        1.0, 0.9, 0.5),
    assumed_mtbf_days: float = 365.0,
    assumed_mean_repair_days: float = 7.0,
    assumed_mean_detection_target_days: float = 1.0,
) -> dict[str, object]:
    """A latent fault waits for the next inspection, not repair.

    Exact arithmetic under stated premises, not a claim about
    any real site, monitor or fault. An assumed fault occurs
    uniformly inside an assumed inspection interval of T days
    and each assumed inspection detects it independently with
    assumed probability q, so mean detection delay is
    T * (1/q - 1/2): T/2 with perfect detection, plus one
    whole extra interval per missed inspection. At assumed
    monthly inspection (T = 30 days) mean detection delay is
    15.00 days with q = 1, about 18.33 days at assumed
    q = 0.9 and 45.00 days at assumed q = 0.5 -- detection
    alone exceeds an assumed 7-day mean repair. With assumed
    MTBF of 365 days and that assumed repair, availability
    MTBF / (MTBF + delay + repair) is about 97.99% at assumed
    daily inspection with q = 1, about 94.32% monthly and
    about 87.53% monthly at assumed q = 0.5; assumed
    quarterly inspection at q = 0.5 gives 135.00 days mean
    delay and about 71.99%. Holding mean detection delay at
    or below an assumed 1-day target caps the interval at
    2.00 days with q = 1, about 1.64 days at assumed q = 0.9
    and about 0.67 day at assumed q = 0.5, so continuous
    monitoring is the only way to make detection small.
    Faults clustered just after an inspection, inspections
    skipped in bad weather and detection probability that
    depends on fault class break the premises and worsen the
    delay, so this is a floor, not a promise. No value states
    any real interval, detection probability, MTBF, repair
    time or requirement.
    """
    for interval in assumed_inspection_intervals_days:
        if interval <= 0.0:
            raise ValueError("inspection interval must be positive")
    for probability in assumed_detection_probabilities:
        if not 0.0 < probability <= 1.0:
            raise ValueError("detection probability must be in (0, 1]")
    if assumed_mtbf_days <= 0.0:
        raise ValueError("MTBF must be positive")
    if assumed_mean_repair_days < 0.0:
        raise ValueError("mean repair must be non-negative")
    if assumed_mean_detection_target_days <= 0.0:
        raise ValueError("detection target must be positive")
    rows = {}
    for probability in assumed_detection_probabilities:
        factor = 1.0 / probability - 0.5
        by_interval = {}
        for interval in assumed_inspection_intervals_days:
            delay = interval * factor
            by_interval[f"interval_{interval:g}_days"] = {
                "mean_detection_delay_days": round(delay, 6),
                "availability": round(
                    assumed_mtbf_days / (assumed_mtbf_days + delay
                                         + assumed_mean_repair_days), 6),
            }
        rows[f"detection_probability_{probability:.2f}"] = {
            "expected_missed_inspections": round(
                (1.0 - probability) / probability, 6),
            "by_interval": by_interval,
            "max_interval_for_detection_target_days": round(
                assumed_mean_detection_target_days / factor, 6),
        }
    return {"detection_delay_by_assumed_probability": rows}

def preventive_replacement_sensitivity(
    assumed_weibull_shapes: tuple[float, ...] = (0.5, 1.0, 2.0, 3.0),
    assumed_replacement_ages_days: tuple[float, ...] = (
        90.0, 180.0, 365.0),
    assumed_weibull_scale_days: float = 365.0,
    assumed_planned_downtime_days: float = 1.0,
    assumed_unplanned_repair_days: float = 7.0,
) -> dict[str, object]:
    """Preventive replacement only pays under wear-out.

    Deterministic numerical integration (Simpson) under stated
    premises, not a claim about any real component. Lifetime is
    assumed Weibull with scale 365 days and shape beta; a part
    is replaced at assumed age T or on failure, whichever comes
    first, with assumed planned downtime of 1 day and assumed
    unplanned repair of 7 days. Expected uptime per cycle is
    the integral of survival to T. At assumed beta = 1
    (memoryless), replacement every assumed 90 days leaves
    failures at about 0.97/year against about 0.98/year with
    no preventive replacement, while adding about 3.48 planned
    replacements/year and cutting availability from about
    98.12% to about 97.18%; at assumed beta = 0.5 it is worse
    still. At assumed beta = 3 (strong wear-out), replacement
    at assumed 180 days cuts failures from about 1.10/year to
    about 0.23/year and raises availability from about 97.90%
    to about 99.05%, but assumed 90 days is already too often
    (about 98.80%). Scale is held fixed, so mean life differs
    by shape and each shape is compared only with its own
    no-preventive baseline. Real hazard may mix infant
    mortality, random faults and wear-out by component, and
    replacement can introduce installation faults, so this is
    a screening rule, not a maintenance promise. No value
    states any real lifetime, shape, interval or requirement.
    """
    for shape in assumed_weibull_shapes:
        if shape <= 0.0:
            raise ValueError("Weibull shape must be positive")
    for age in assumed_replacement_ages_days:
        if age <= 0.0:
            raise ValueError("replacement age must be positive")
    if assumed_weibull_scale_days <= 0.0:
        raise ValueError("Weibull scale must be positive")
    if assumed_planned_downtime_days < 0.0:
        raise ValueError("planned downtime must be non-negative")
    if assumed_unplanned_repair_days < 0.0:
        raise ValueError("unplanned repair must be non-negative")
    rows = {}
    for shape in assumed_weibull_shapes:
        def survival(t: float, shape: float = shape) -> float:
            return math.exp(-(t / assumed_weibull_scale_days) ** shape)
        mean_life = assumed_weibull_scale_days * math.gamma(
            1.0 + 1.0 / shape)
        by_age = {}
        for age in assumed_replacement_ages_days:
            steps = 4000
            step = age / steps
            total = 0.0
            for index in range(steps + 1):
                weight = 1.0 if index in (0, steps) else (
                    4.0 if index % 2 else 2.0)
                total += weight * survival(index * step)
            uptime = total * step / 3.0
            failure_probability = 1.0 - survival(age)
            downtime = (failure_probability
                        * assumed_unplanned_repair_days
                        + (1.0 - failure_probability)
                        * assumed_planned_downtime_days)
            cycle = uptime + downtime
            by_age[f"age_{age:g}_days"] = {
                "failure_probability_before_age": round(
                    failure_probability, 6),
                "availability": round(uptime / cycle, 6),
                "failures_per_year": round(
                    365.0 * failure_probability / cycle, 6),
                "planned_replacements_per_year": round(
                    365.0 * (1.0 - failure_probability) / cycle, 6),
                "downtime_days_per_year": round(
                    365.0 * downtime / cycle, 6),
            }
        rows[f"weibull_shape_{shape:g}"] = {
            "mean_life_days": round(mean_life, 6),
            "no_preventive_availability": round(
                mean_life / (mean_life
                             + assumed_unplanned_repair_days), 6),
            "no_preventive_failures_per_year": round(
                365.0 / (mean_life
                         + assumed_unplanned_repair_days), 6),
            "by_replacement_age": by_age,
        }
    return {"preventive_replacement_by_assumed_shape": rows}


def spare_pooling_sensitivity(
    assumed_site_counts: tuple[int, ...] = (1, 4, 9, 25),
    assumed_demand_correlations: tuple[float, ...] = (
        0.0, 0.2, 0.5, 1.0),
    assumed_mean_lead_time_demand_per_site: float = 4.0,
    assumed_service_z: float = 1.644854,
) -> dict[str, object]:
    """Spare pooling saves only what correlation allows.

    Exact square-root arithmetic under stated premises, not a
    claim about any real stock. Lead-time demand per site is
    assumed Poisson-like with assumed mean 4 units, so its
    standard deviation is 2, and safety stock is the assumed
    normal-approximation z of about 1.645 (about 95% cycle
    service) times that deviation: about 3.29 units per site
    held separately. Pooling n sites with assumed pairwise
    demand correlation rho gives pooled safety stock of
    z * 2 * sqrt(n * (1 + (n - 1) * rho)), a ratio of
    sqrt((1 + (n - 1) * rho) / n) against separate stock. At
    assumed rho = 0, pooling assumed 9 sites cuts safety
    stock from about 29.61 to about 9.87 units (about 66.7%
    less) and assumed 25 sites by about 80.0%; at assumed
    rho = 0.5 the assumed 9-site saving falls to about
    25.5%, and at assumed rho = 1 (every site needs the part
    at once, as in a common-cause event) it is exactly zero.
    Pooling also lengthens the trip from stock to site: if
    the pooled lead time is an assumed m times the local one,
    the independent-demand ratio becomes sqrt(m / n), so
    assumed 9 sites with assumed m = 4 keep only about a
    33.3% saving and break even at m = 9. Units are
    continuous; integer rounding, repair pipelines, obsolescence
    and transport cost are excluded. No value states any real
    demand, correlation, service level or requirement.
    """
    for count in assumed_site_counts:
        if count < 1:
            raise ValueError("site count must be at least 1")
    for correlation in assumed_demand_correlations:
        if not 0.0 <= correlation <= 1.0:
            raise ValueError("correlation must be within [0, 1]")
    if assumed_mean_lead_time_demand_per_site <= 0.0:
        raise ValueError("mean lead-time demand must be positive")
    if assumed_service_z <= 0.0:
        raise ValueError("service z must be positive")
    deviation = math.sqrt(assumed_mean_lead_time_demand_per_site)
    rows = {}
    for count in assumed_site_counts:
        separate = count * assumed_service_z * deviation
        by_correlation = {}
        for correlation in assumed_demand_correlations:
            pooled = (assumed_service_z * deviation
                      * math.sqrt(count
                                  * (1.0 + (count - 1)
                                     * correlation)))
            by_correlation[f"correlation_{correlation:g}"] = {
                "pooled_safety_stock_units": round(pooled, 6),
                "ratio_vs_separate": round(pooled / separate, 6),
                "saving_fraction": round(1.0 - pooled / separate, 6),
            }
        rows[f"sites_{count}"] = {
            "separate_safety_stock_units": round(separate, 6),
            "by_assumed_correlation": by_correlation,
            "lead_time_multiplier_break_even": count,
            "ratio_if_lead_time_x4_independent": round(
                math.sqrt(4.0 / count), 6),
        }
    return {"spare_pooling_by_assumed_site_count": rows}


def spare_obsolescence_sensitivity(
    assumed_horizons_years: tuple[float, ...] = (5.0, 10.0, 20.0, 30.0),
    assumed_demand_per_year: float = 1.0,
    assumed_stock_units: int = 10,
    assumed_sufficiency_target: float = 0.95,
    assumed_storage_years: tuple[float, ...] = (0.0, 3.0, 7.0, 14.0),
    assumed_mean_shelf_life_years: float = 7.0,
    assumed_same_age_spares: int = 3,
) -> dict[str, object]:
    """A lifetime buy sized for mean demand runs out about half
    the time, and a spare on the shelf is ageing too.

    Exact Poisson and exponential arithmetic under stated
    premises, not a claim about any real part. Demand for one
    part is assumed Poisson at an assumed 1 unit per year, so
    over an assumed horizon H the mean demand is H units and a
    final (lifetime) buy of s units, with no replenishment
    after production ends, suffices with probability
    P(N <= s). Stocking the mean is a coin flip: an assumed
    10 units over an assumed 10 years suffice only about
    58.3% of the time (about 41.7% run out), and an assumed
    20 over an assumed 20 years about 55.9%. Reaching an
    assumed 95% sufficiency takes about 15 units for the
    assumed 10 years, 28 for 20 and 39 for 30 -- the buffer
    above the mean grows in units even as it shrinks as a
    share. A fixed assumed stock of 10 units that looks ample
    for an assumed 5 years (about 98.6% sufficient) is nearly
    certain to run out over an assumed 20 years (about 98.9%
    run-out). Separately, a stored spare is assumed to stay
    usable with exponential survival of assumed mean shelf
    life 7 years (batteries, capacitors, seals and firmware
    compatibility all age on the shelf): one spare stored an
    assumed 7 years still works with probability about
    36.8%, and an assumed 14 years about 13.5%; even an
    assumed 3 same-age spares, assumed independent, give at
    least one usable only about 74.7% at 7 years and about
    35.4% at 14. Shared storage conditions correlate that
    ageing, so independence is a floor on the risk, not a
    promise. No value states any real demand, horizon, shelf
    life or requirement.
    """
    if assumed_demand_per_year <= 0.0:
        raise ValueError("demand per year must be positive")
    if assumed_stock_units < 0:
        raise ValueError("stock units must be non-negative")
    if not 0.0 < assumed_sufficiency_target < 1.0:
        raise ValueError("sufficiency target must be within (0, 1)")
    if assumed_mean_shelf_life_years <= 0.0:
        raise ValueError("mean shelf life must be positive")
    if assumed_same_age_spares < 1:
        raise ValueError("same-age spares must be at least 1")

    def poisson_cdf(units: int, mean: float) -> float:
        return sum(math.exp(-mean) * mean ** k / math.factorial(k)
                   for k in range(units + 1))

    horizons = {}
    for horizon in assumed_horizons_years:
        if horizon <= 0.0:
            raise ValueError("horizon must be positive")
        mean = assumed_demand_per_year * horizon
        target_stock = 0
        while poisson_cdf(target_stock, mean) < assumed_sufficiency_target:
            target_stock += 1
        horizons[f"horizon_{horizon:g}_years"] = {
            "mean_demand_units": round(mean, 6),
            "sufficiency_at_assumed_stock": round(
                poisson_cdf(assumed_stock_units, mean), 6),
            "runout_at_assumed_stock": round(
                1.0 - poisson_cdf(assumed_stock_units, mean), 6),
            "stock_for_assumed_target_units": target_stock,
            "sufficiency_at_target_stock": round(
                poisson_cdf(target_stock, mean), 6),
        }
    shelf = {}
    for years in assumed_storage_years:
        if years < 0.0:
            raise ValueError("storage years must be non-negative")
        usable = math.exp(-years / assumed_mean_shelf_life_years)
        shelf[f"stored_{years:g}_years"] = {
            "one_spare_usable_probability": round(usable, 6),
            "at_least_one_usable_probability": round(
                1.0 - (1.0 - usable) ** assumed_same_age_spares, 6),
        }
    return {
        "spare_obsolescence_by_assumed_horizon": horizons,
        "spare_shelf_ageing_by_assumed_storage": shelf,
    }

def integer_spare_stock_sensitivity(
    assumed_mean_lead_demand_per_site: tuple[float, ...] = (
        0.2, 1.0, 4.0),
    assumed_site_counts: tuple[int, ...] = (1, 9, 25),
    assumed_z: float = 1.645,
) -> dict[str, object]:
    """Spares come in whole units: rounding moves the service.

    Exact Poisson arithmetic under stated premises, not a claim
    about any real part, site or supplier. Lead-time demand at
    one site is assumed Poisson with assumed mean mu, and the
    usual continuous stock formula mu + z*sqrt(mu) with assumed
    z of 1.645 (nominally about 95% under a normal premise)
    rarely lands on a whole unit, but shelves hold whole units.
    At assumed mu of 0.2 the continuous stock is about 0.94
    units: rounding up to 1 delivers about 98.2% Poisson
    service, rounding down to 0 only about 81.9% -- one unit
    is a 16-point service swing, and there is no stock level
    that delivers the nominal 95%. At assumed mu of 1 and 4
    the ceiling (3 and 8 units) delivers about 98.1% and
    97.9%, the floor about 92.0% and 94.9%. Budgeting the
    continuous figure therefore underfunds every separate
    site: assumed 25 sites at assumed mu of 1 need 75 whole
    units against about 66.1 continuous (about 13.4% more),
    while pooling those assumed 25 sites (assumed independent
    demand) needs 34 whole units against about 33.2
    continuous (about 2.3% more) at about 96.6% service --
    granularity is paid per shelf, so it is paid 25 times
    separately and once pooled. It is not monotonic either:
    pooling assumed 9 sites at assumed mu of 0.2 lands at
    about 4.01 continuous units, so the ceiling of 5 costs
    about 24.8% over the continuous figure. Correlated demand
    breaks the pooled premise as before. No value states any
    real demand, service level, stock or requirement.
    """
    if assumed_z <= 0.0:
        raise ValueError("z must be positive")
    for count in assumed_site_counts:
        if count < 1:
            raise ValueError("site count must be at least 1")

    def poisson_cdf(units: int, mean: float) -> float:
        return sum(math.exp(-mean) * mean ** k / math.factorial(k)
                   for k in range(units + 1))

    def stock_block(mean: float) -> dict[str, object]:
        continuous = mean + assumed_z * math.sqrt(mean)
        ceiling = math.ceil(continuous)
        floor = math.floor(continuous)
        return {
            "continuous_stock_units": round(continuous, 6),
            "ceiling_stock_units": ceiling,
            "service_at_ceiling": round(
                poisson_cdf(ceiling, mean), 6),
            "floor_stock_units": floor,
            "service_at_floor": round(
                poisson_cdf(floor, mean), 6),
            "ceiling_overhead_fraction": round(
                ceiling / continuous - 1.0, 6),
        }

    rows = {}
    for mu in assumed_mean_lead_demand_per_site:
        if mu <= 0.0:
            raise ValueError("mean lead demand must be positive")
        per_site = stock_block(mu)
        by_count = {}
        for count in assumed_site_counts:
            pooled = stock_block(mu * count)
            separate_total = count * int(per_site[
                "ceiling_stock_units"])
            by_count[f"sites_{count}"] = {
                "separate_ceiling_total_units": separate_total,
                "separate_continuous_total_units": round(
                    count * float(per_site[
                        "continuous_stock_units"]), 6),
                "pooled": pooled,
                "pooled_vs_separate_ceiling_ratio": round(
                    int(pooled["ceiling_stock_units"])
                    / separate_total, 6),
            }
        rows[f"mean_lead_demand_{mu:g}"] = {
            "per_site": per_site,
            "by_assumed_site_count": by_count,
        }
    return {"integer_stock_by_assumed_mean_demand": rows}


def lead_time_variability_sensitivity(
    assumed_mean_lead_demands: tuple[float, ...] = (1.0, 4.0, 12.0),
    assumed_lead_time_cvs: tuple[float, ...] = (0.0, 0.25, 0.5, 1.0),
    assumed_z: float = 1.645,
    assumed_service_target: float = 0.95,
) -> dict[str, object]:
    """A variable lead time, not demand, can own the variance.

    Exact compound-Poisson arithmetic under stated premises, not
    a claim about any real part, site or supplier. Demand during
    replenishment is assumed Poisson at a fixed rate over a lead
    time assumed gamma-distributed with assumed coefficient of
    variation CV, so demand in the lead time is negative-binomial
    with assumed mean mu and variance mu + mu^2 * CV^2: the first
    term is demand randomness, the second is lead-time randomness
    and it grows with mu squared. The lead-time term passes the
    demand term once mu exceeds 1 / CV^2 -- assumed mu above 16
    at assumed CV of 0.25, above 4 at 0.5 and above 1 at 1.0.
    At assumed mu of 12 the lead-time share of variance is about
    42.9% at assumed CV of 0.25, 75.0% at 0.5 and 92.3% at 1.0,
    and safety stock (assumed z of 1.645) must grow by factors of
    about 1.32, 2.00 and 3.61 over the fixed-lead-time figure.
    Stock sized for a fixed lead time (18 units at assumed mu of
    12) then delivers only about 91.3%, 83.8% and 78.2% service
    against the assumed 95% target, and the exact negative-
    binomial stock for that target is 20, 25 and 37 units --
    more than even the variance-corrected normal formula gives
    at high CV (about 32.5 continuous, ceiling 33, delivering
    only about 93.4%), because the skewed tail is not normal.
    At assumed mu of 4 and assumed CV of 1.0 the fixed-lead-time
    stock of 8 delivers about 86.6% and 13 units are needed.
    Quoting a mean lead time without its spread therefore
    under-stocks exactly the high-demand parts. No value states
    any real demand, lead time, stock or requirement.
    """
    if assumed_z <= 0.0:
        raise ValueError("z must be positive")
    if not 0.0 < assumed_service_target < 1.0:
        raise ValueError(
            "service target must lie strictly between 0 and 1")

    def service(units: int, mean: float, cv: float) -> float:
        if cv == 0.0:
            return sum(math.exp(-mean) * mean ** k
                       / math.factorial(k)
                       for k in range(units + 1))
        shape = 1.0 / cv ** 2
        p = shape / (shape + mean)
        return sum(math.exp(
            math.lgamma(k + shape) - math.lgamma(shape)
            - math.lgamma(k + 1) + shape * math.log(p)
            + k * math.log(1.0 - p))
            for k in range(units + 1))

    rows = {}
    for mu in assumed_mean_lead_demands:
        if mu <= 0.0:
            raise ValueError("mean lead demand must be positive")
        fixed_stock = math.ceil(mu + assumed_z * math.sqrt(mu))
        by_cv = {}
        for cv in assumed_lead_time_cvs:
            if cv < 0.0:
                raise ValueError("lead-time CV must not be negative")
            variance = mu + mu ** 2 * cv ** 2
            continuous = mu + assumed_z * math.sqrt(variance)
            needed = 0
            while service(needed, mu, cv) < assumed_service_target:
                needed += 1
            by_cv[f"lead_cv_{cv:g}"] = {
                "demand_variance": round(variance, 6),
                "lead_time_variance_share": round(
                    mu ** 2 * cv ** 2 / variance, 6),
                "safety_stock_factor_vs_fixed_lead": round(
                    math.sqrt(variance / mu), 6),
                "continuous_stock_units": round(continuous, 6),
                "service_at_fixed_lead_stock": round(
                    service(fixed_stock, mu, cv), 6),
                "service_at_continuous_ceiling": round(
                    service(math.ceil(continuous), mu, cv), 6),
                "exact_stock_for_target": needed,
                "service_at_exact_stock": round(
                    service(needed, mu, cv), 6),
            }
        rows[f"mean_lead_demand_{mu:g}"] = {
            "fixed_lead_stock_units": fixed_stock,
            "variance_crossover_mean_demand": {
                f"lead_cv_{cv:g}": (
                    round(1.0 / cv ** 2, 6) if cv > 0.0 else None)
                for cv in assumed_lead_time_cvs
            },
            "by_assumed_lead_time_cv": by_cv,
        }
    return {"lead_time_variability_by_assumed_demand": rows}

def rotable_repair_pipeline_sensitivity(
    assumed_failure_rates_per_year: tuple[float, ...] = (10.0, 50.0),
    assumed_turnaround_days: tuple[float, ...] = (7.0, 30.0, 90.0, 180.0),
    assumed_reference_turnaround_days: float = 30.0,
    assumed_service_target: float = 0.95,
) -> dict[str, object]:
    """A repairable spare is stocked against its repair pipeline.

    Exact Poisson arithmetic under stated premises (Palm's
    theorem), not a claim about any real part, site or repair
    shop. Failures are assumed Poisson at an assumed fleet rate
    and each failed unit returns after an assumed mean repair
    turnaround, with repair capacity assumed ample, so the
    number of units in the repair pipeline is Poisson with
    assumed mean mu = rate * turnaround / 365 -- and, unlike
    consumable replenishment, only the mean turnaround enters:
    its spread does not, until finite repair capacity adds a
    queue. Doubling turnaround therefore costs exactly what
    doubling the failure rate costs. At an assumed 50 failures
    a year, assumed turnaround of 30/90/180 days puts an
    assumed mean of about 4.11/12.33/24.66 units in the
    pipeline and needs 8/18/33 spares for the assumed 95%
    no-backorder target (9/21/37 for 99%); halving assumed
    turnaround from 90 to 45 days frees 8 of those 18 spares.
    Stock frozen at the 8 units sized for assumed 30 days
    delivers no-backorder service of only about 56.2% if
    turnaround slips to an assumed 60 days and about 13.5% at
    an assumed 90 days, with about 1.24 and 4.47 expected
    backorders -- sites waiting empty -- against about 0.04
    at the design point; that stock holds the assumed 95%
    target only up to an assumed mean turnaround of about
    34.3 days. The shelf is therefore bought with turnaround,
    and a repair contract without a turnaround budget silently
    spends it. No value states any real failure rate,
    turnaround, stock or requirement.
    """
    if not 0.0 < assumed_service_target < 1.0:
        raise ValueError(
            "service target must lie strictly between 0 and 1")
    if assumed_reference_turnaround_days <= 0.0:
        raise ValueError("reference turnaround must be positive")

    def pmf(k: int, mean: float) -> float:
        return math.exp(-mean + k * math.log(mean)
                        - math.lgamma(k + 1))

    def service(units: int, mean: float) -> float:
        return sum(pmf(k, mean) for k in range(units + 1))

    def expected_backorders(units: int, mean: float) -> float:
        return sum((k - units) * pmf(k, mean)
                   for k in range(units + 1, 400))

    def stock_for(mean: float, target: float) -> int:
        units = 0
        while service(units, mean) < target:
            units += 1
        return units

    rows = {}
    for rate in assumed_failure_rates_per_year:
        if rate <= 0.0:
            raise ValueError("failure rate must be positive")
        reference_mean = (rate * assumed_reference_turnaround_days
                          / 365.0)
        reference_stock = stock_for(reference_mean,
                                    assumed_service_target)
        # Largest mean pipeline the reference stock still serves
        # at target, by bisection; converted back to days.
        low, high = 0.0, reference_mean * 4.0 + 10.0
        for _ in range(80):
            mid = (low + high) / 2.0
            if service(reference_stock, mid) >= assumed_service_target:
                low = mid
            else:
                high = mid
        by_turnaround = {}
        for days in assumed_turnaround_days:
            if days <= 0.0:
                raise ValueError("turnaround must be positive")
            mean = rate * days / 365.0
            stock = stock_for(mean, assumed_service_target)
            by_turnaround[f"turnaround_days_{days:g}"] = {
                "mean_units_in_pipeline": round(mean, 6),
                "stock_for_target": stock,
                "stock_for_99_percent": stock_for(mean, 0.99),
                "service_at_stock": round(service(stock, mean), 6),
                "fill_rate_at_stock": round(
                    service(stock - 1, mean) if stock > 0 else 0.0, 6),
                "expected_backorders_at_stock": round(
                    expected_backorders(stock, mean), 6),
                "service_at_reference_stock": round(
                    service(reference_stock, mean), 6),
                "expected_backorders_at_reference_stock": round(
                    expected_backorders(reference_stock, mean), 6),
            }
        rows[f"failures_per_year_{rate:g}"] = {
            "reference_stock_units": reference_stock,
            "max_turnaround_days_for_reference_stock": round(
                low * 365.0 / rate, 6),
            "by_assumed_turnaround": by_turnaround,
        }
    return {"rotable_pipeline_by_assumed_failure_rate": rows}

def repair_condemnation_sensitivity(
    assumed_failure_rate_per_year: float = 50.0,
    assumed_condemnation_fractions: tuple[float, ...] = (
        0.0, 0.05, 0.10, 0.20, 0.40),
    assumed_repair_turnaround_days: float = 30.0,
    assumed_new_unit_lead_days: float = 180.0,
    assumed_reference_condemnation_fraction: float = 0.05,
    assumed_new_to_repair_cost_ratio: float = 10.0,
    assumed_horizon_years: float = 20.0,
    assumed_service_target: float = 0.95,
) -> dict[str, object]:
    """A condemned unit leaves the repairable loop for good.

    Exact Poisson arithmetic under stated premises, not a claim
    about any real part or repair shop. Failures are assumed
    Poisson at an assumed fleet rate; an assumed fraction p of
    failed units is condemned (beyond repair) and must be
    replaced by a new unit after an assumed procurement lead,
    while the rest return after an assumed mean repair
    turnaround. Thinning a Poisson stream keeps both streams
    Poisson, so units absent from the shelf are Poisson with
    assumed mean mu = rate/365 * ((1-p)*repair_days
    + p*new_days): condemnation swaps the short repair loop
    for the long procurement loop. At an assumed 50 failures a
    year, assumed 30-day repair and assumed 180-day new-unit
    lead, p of 0/0.05/0.10/0.20/0.40 puts about
    4.11/5.14/6.16/8.22/12.33 units in the pipeline and needs
    8/9/10/13/18 spares for the assumed 95% no-backorder
    target. Condemnation is also a permanent purchase stream:
    assumed new units per year are rate*p -- 2.5/5/10/20 at
    those p, or 50/100/200/400 over an assumed 20-year horizon
    -- and a unit survives on average 1/p failure cycles
    (20/10/5/2.5). At an assumed new-to-repair cost ratio of
    10, annual cost in repair-cost units rises from 50 at
    p = 0 to about 72.5/95/140/230, so the purchase stream,
    not the repair bill, owns the budget once p grows. Stock
    frozen at the 9 units sized for assumed p of 0.05 delivers
    only about 90.4% no-backorder service at assumed p of 0.10,
    about 68.9% at 0.20 and about 21.5% at 0.40, with about
    0.80 and 3.60 expected backorders at 0.20/0.40 against
    about 0.06 at design; it holds the assumed 95% target only
    up to assumed p of about 0.064. Without a funded purchase
    stream the pool itself drains: losing an assumed 8 spare
    units takes on average about 3.2/1.6/0.8 years at assumed
    p of 0.05/0.10/0.20. No value states any real condemnation
    rate, lead time, cost or requirement.
    """
    if assumed_failure_rate_per_year <= 0.0:
        raise ValueError("failure rate must be positive")
    if assumed_repair_turnaround_days <= 0.0:
        raise ValueError("repair turnaround must be positive")
    if assumed_new_unit_lead_days <= 0.0:
        raise ValueError("new-unit lead must be positive")
    if not 0.0 <= assumed_reference_condemnation_fraction < 1.0:
        raise ValueError(
            "reference condemnation fraction must lie in [0, 1)")
    if assumed_new_to_repair_cost_ratio <= 0.0:
        raise ValueError("cost ratio must be positive")
    if assumed_horizon_years <= 0.0:
        raise ValueError("horizon must be positive")
    if not 0.0 < assumed_service_target < 1.0:
        raise ValueError(
            "service target must lie strictly between 0 and 1")

    def pmf(k: int, mean: float) -> float:
        return math.exp(-mean + k * math.log(mean)
                        - math.lgamma(k + 1))

    def service(units: int, mean: float) -> float:
        return sum(pmf(k, mean) for k in range(units + 1))

    def expected_backorders(units: int, mean: float) -> float:
        return sum((k - units) * pmf(k, mean)
                   for k in range(units + 1, 400))

    def stock_for(mean: float, target: float) -> int:
        units = 0
        while service(units, mean) < target:
            units += 1
        return units

    def mean_pipeline(fraction: float) -> float:
        return (assumed_failure_rate_per_year / 365.0
                * ((1.0 - fraction)
                   * assumed_repair_turnaround_days
                   + fraction * assumed_new_unit_lead_days))

    reference_stock = stock_for(
        mean_pipeline(assumed_reference_condemnation_fraction),
        assumed_service_target)
    # Largest mean pipeline the reference stock still serves at
    # target, by bisection; converted back to a fraction.
    low, high = 0.0, mean_pipeline(1.0) * 2.0 + 10.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if service(reference_stock, mid) >= assumed_service_target:
            low = mid
        else:
            high = mid
    span = (assumed_new_unit_lead_days
            - assumed_repair_turnaround_days)
    max_fraction = (
        (low * 365.0 / assumed_failure_rate_per_year
         - assumed_repair_turnaround_days) / span
        if span > 0.0 else None)

    rows = {}
    for fraction in assumed_condemnation_fractions:
        if not 0.0 <= fraction < 1.0:
            raise ValueError(
                "condemnation fraction must lie in [0, 1)")
        mean = mean_pipeline(fraction)
        stock = stock_for(mean, assumed_service_target)
        new_per_year = assumed_failure_rate_per_year * fraction
        rows[f"condemnation_fraction_{fraction:g}"] = {
            "mean_units_in_pipeline": round(mean, 6),
            "stock_for_target": stock,
            "stock_for_99_percent": stock_for(mean, 0.99),
            "service_at_reference_stock": round(
                service(reference_stock, mean), 6),
            "expected_backorders_at_reference_stock": round(
                expected_backorders(reference_stock, mean), 6),
            "new_units_per_year": round(new_per_year, 6),
            "new_units_over_horizon": round(
                new_per_year * assumed_horizon_years, 6),
            "mean_failure_cycles_per_unit": (
                round(1.0 / fraction, 6) if fraction > 0.0
                else None),
            "annual_cost_in_repair_units": round(
                assumed_failure_rate_per_year
                * ((1.0 - fraction)
                   + fraction
                   * assumed_new_to_repair_cost_ratio), 6),
            "years_to_drain_8_spares_without_purchases": (
                round(8.0 / new_per_year, 6)
                if new_per_year > 0.0 else None),
        }
    return {
        "repair_condemnation": {
            "reference_stock_units": reference_stock,
            "max_condemnation_fraction_for_reference_stock": (
                round(max_fraction, 6)
                if max_fraction is not None else None),
            "by_assumed_condemnation_fraction": rows,
        }
    }

def no_fault_found_sensitivity(
    assumed_true_failure_rate_per_year: float = 50.0,
    assumed_no_fault_found_fractions: tuple[float, ...] = (
        0.0, 0.10, 0.20, 0.30, 0.50, 0.70),
    assumed_repair_turnaround_days: float = 30.0,
    assumed_no_fault_found_turnaround_days: float = 10.0,
    assumed_bench_days_per_removal: float = 2.0,
    assumed_service_target: float = 0.95,
) -> dict[str, object]:
    """A removal that tests healthy still spends shelf and bench.

    Exact Poisson arithmetic under stated premises, not a claim
    about any real part, bench or fleet. True failures are
    assumed Poisson at an assumed fleet rate; an assumed
    fraction f of all removals is no-fault-found (NFF): the
    unit is pulled, a spare is fitted, the bench finds nothing
    and the unit returns after an assumed shorter turnaround.
    Removals per year are therefore rate/(1-f), of which
    rate*f/(1-f) are NFF, and units off the shelf are Poisson
    with assumed mean mu = (rate*repair_days
    + rate*f/(1-f)*nff_days)/365. At an assumed 50 true
    failures a year, assumed 30-day repair and assumed 10-day
    NFF return, f of 0/0.10/0.20/0.30/0.50/0.70 means about
    50/55.6/62.5/71.4/100/166.7 removals a year (0/5.6/12.5/
    21.4/50/116.7 of them NFF), mean pipeline about 4.11/4.26/
    4.45/4.70/5.48/7.31 and stock for the assumed 95%
    no-backorder target of 8/8/8/9/10/12: fast bench clearing
    softens the shelf, so stock frozen at the 8 units sized
    for f = 0 still delivers about 96.2% at assumed f of 0.20
    and holds the target up to assumed f of about 0.30, but
    only about 89.6% at 0.50 and about 68.8% at 0.70, with
    about 0.20 and 0.77 expected backorders against about
    0.04 at design. If NFF units instead queue the full
    assumed repair turnaround, the same f of 0.50 needs 13
    spares, not 10. The bench bill is not softened at all:
    at an assumed 2 bench-days per removal, load rises from
    100 bench-days a year at f = 0 to 125 at assumed f of
    0.20, 200 at 0.50 and about 333 at 0.70, spent mostly
    proving healthy units healthy; and removals masquerade as
    failures, so apparent MTBF is understated by the factor
    (1-f) -- halved at assumed f of 0.50 -- corrupting every
    rate estimated from removal logs. No value states any
    real NFF rate, turnaround, bench load or requirement.
    """
    if assumed_true_failure_rate_per_year <= 0.0:
        raise ValueError("true failure rate must be positive")
    if assumed_repair_turnaround_days <= 0.0:
        raise ValueError("repair turnaround must be positive")
    if assumed_no_fault_found_turnaround_days <= 0.0:
        raise ValueError("no-fault-found turnaround must be positive")
    if assumed_bench_days_per_removal <= 0.0:
        raise ValueError("bench days per removal must be positive")
    if not 0.0 < assumed_service_target < 1.0:
        raise ValueError(
            "service target must lie strictly between 0 and 1")

    def pmf(k: int, mean: float) -> float:
        return math.exp(-mean + k * math.log(mean)
                        - math.lgamma(k + 1))

    def service(units: int, mean: float) -> float:
        return sum(pmf(k, mean) for k in range(units + 1))

    def expected_backorders(units: int, mean: float) -> float:
        return sum((k - units) * pmf(k, mean)
                   for k in range(units + 1, 400))

    def stock_for(mean: float, target: float) -> int:
        units = 0
        while service(units, mean) < target:
            units += 1
        return units

    def mean_pipeline(fraction: float, nff_days: float) -> float:
        nff_rate = (assumed_true_failure_rate_per_year * fraction
                    / (1.0 - fraction))
        return (assumed_true_failure_rate_per_year
                * assumed_repair_turnaround_days
                + nff_rate * nff_days) / 365.0

    reference_stock = stock_for(
        mean_pipeline(0.0, assumed_no_fault_found_turnaround_days),
        assumed_service_target)
    # Largest mean pipeline the reference stock still serves at
    # target, by bisection; converted back to an NFF fraction.
    low, high = 0.0, mean_pipeline(
        0.99, assumed_no_fault_found_turnaround_days) + 10.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if service(reference_stock, mid) >= assumed_service_target:
            low = mid
        else:
            high = mid
    nff_rate_at_limit = (
        (low * 365.0 - assumed_true_failure_rate_per_year
         * assumed_repair_turnaround_days)
        / assumed_no_fault_found_turnaround_days)
    max_fraction = (
        nff_rate_at_limit
        / (assumed_true_failure_rate_per_year + nff_rate_at_limit)
        if nff_rate_at_limit > 0.0 else 0.0)

    rows = {}
    for fraction in assumed_no_fault_found_fractions:
        if not 0.0 <= fraction < 1.0:
            raise ValueError(
                "no-fault-found fraction must lie in [0, 1)")
        removals = (assumed_true_failure_rate_per_year
                    / (1.0 - fraction))
        mean = mean_pipeline(
            fraction, assumed_no_fault_found_turnaround_days)
        mean_full_queue = mean_pipeline(
            fraction, assumed_repair_turnaround_days)
        rows[f"no_fault_found_fraction_{fraction:g}"] = {
            "removals_per_year": round(removals, 6),
            "no_fault_found_removals_per_year": round(
                removals - assumed_true_failure_rate_per_year, 6),
            "mean_units_in_pipeline": round(mean, 6),
            "stock_for_target": stock_for(
                mean, assumed_service_target),
            "stock_if_nff_queues_full_repair_turnaround":
                stock_for(mean_full_queue, assumed_service_target),
            "service_at_reference_stock": round(
                service(reference_stock, mean), 6),
            "expected_backorders_at_reference_stock": round(
                expected_backorders(reference_stock, mean), 6),
            "bench_days_per_year": round(
                removals * assumed_bench_days_per_removal, 6),
            "apparent_mtbf_factor": round(1.0 - fraction, 6),
        }
    return {
        "no_fault_found": {
            "reference_stock_units": reference_stock,
            "max_no_fault_found_fraction_for_reference_stock":
                round(max_fraction, 6),
            "by_assumed_no_fault_found_fraction": rows,
        }
    }


def phantom_inventory_sensitivity(
    assumed_failure_rate_per_year: float = 50.0,
    assumed_repair_turnaround_days: float = 30.0,
    assumed_recorded_stock_units: int = 8,
    assumed_phantom_fractions: tuple[float, ...] = (
        0.0, 0.05, 0.10, 0.20, 0.30, 0.50),
    assumed_service_target: float = 0.95,
) -> dict[str, object]:
    """Recorded stock is not shelf stock: phantom units serve nobody.

    Exact binomial/Poisson arithmetic under stated premises, not
    a claim about any real store, record system or fleet. Demand
    off the shelf is assumed Poisson with assumed mean mu = rate
    x turnaround/365 (about 4.11 at an assumed 50 failures a
    year and assumed 30-day turnaround), and each of an assumed
    8 recorded units is independently actually present and
    usable with assumed probability 1-q, so usable stock is
    binomial and delivered service is its expectation over the
    Poisson service curve. Perfect records (q = 0) deliver
    about 97.5% no-backorder service with about 0.04 expected
    backorders; assumed q of 0.05/0.10/0.20/0.30/0.50 leaves
    expected usable stock of 7.6/7.2/6.4/5.6/4.0 units, at
    least one phantom unit with probability about 33.7%/57.0%/
    83.2%/94.2%/99.6%, and delivered service of about 96.0%/
    93.9%/88.2%/80.2%/58.1% with about 0.07/0.11/0.22/0.41/
    1.03 expected backorders. The assumed 95% target therefore
    survives only up to assumed q of about 0.075 on the recorded
    8 units: one phantom unit in thirteen already spends the
    whole margin the eighth unit bought. Buying recorded units
    back to the target takes 8/9/10/12/17 recorded units at
    assumed q of 0.05/0.10/0.20/0.30/0.50 -- at q of 0.50 more
    than double the shelf is bought to stand still, and the
    phantom half still falsifies every downstream rate, audit
    and reorder point computed from the record. Counting is the
    cheaper instrument but a weak one at small scale: checking
    all 8 recorded units detects at least one phantom with
    probability only about 33.7% at assumed q of 0.05 and
    57.0% at 0.10, so a clean count of a small shelf is weak
    evidence of clean records; assumed counts of 20/50 recorded
    units detect about 64.2%/92.3% at q of 0.05. No value
    states any real phantom rate, stock level or requirement.
    """
    if assumed_failure_rate_per_year <= 0.0:
        raise ValueError("failure rate must be positive")
    if assumed_repair_turnaround_days <= 0.0:
        raise ValueError("repair turnaround must be positive")
    if assumed_recorded_stock_units < 0:
        raise ValueError("recorded stock must not be negative")
    if not 0.0 < assumed_service_target < 1.0:
        raise ValueError(
            "service target must lie strictly between 0 and 1")
    mean = (assumed_failure_rate_per_year
            * assumed_repair_turnaround_days / 365.0)

    def pmf(k: int) -> float:
        return math.exp(-mean + k * math.log(mean)
                        - math.lgamma(k + 1))

    def service(units: int) -> float:
        return sum(pmf(k) for k in range(units + 1))

    def expected_backorders(units: int) -> float:
        return sum((k - units) * pmf(k)
                   for k in range(units + 1, 400))

    def delivered(recorded: int, phantom: float) -> tuple[float, float]:
        total_service = 0.0
        total_backorders = 0.0
        for usable in range(recorded + 1):
            weight = (math.comb(recorded, usable)
                      * (1.0 - phantom) ** usable
                      * phantom ** (recorded - usable))
            total_service += weight * service(usable)
            total_backorders += weight * expected_backorders(usable)
        return total_service, total_backorders

    # Largest phantom fraction the recorded stock still serves
    # at target, by bisection (delivered service falls in q).
    if delivered(assumed_recorded_stock_units, 0.0)[0] \
            < assumed_service_target:
        max_phantom = 0.0
    else:
        low, high = 0.0, 1.0
        for _ in range(80):
            mid = (low + high) / 2.0
            if delivered(assumed_recorded_stock_units, mid)[0] \
                    >= assumed_service_target:
                low = mid
            else:
                high = mid
        max_phantom = low

    rows = {}
    for phantom in assumed_phantom_fractions:
        if not 0.0 <= phantom < 1.0:
            raise ValueError("phantom fraction must lie in [0, 1)")
        delivered_service, delivered_backorders = delivered(
            assumed_recorded_stock_units, phantom)
        recorded_needed = 0
        while delivered(recorded_needed, phantom)[0] \
                < assumed_service_target:
            recorded_needed += 1
        rows[f"phantom_fraction_{phantom:g}"] = {
            "expected_usable_units": round(
                assumed_recorded_stock_units * (1.0 - phantom), 6),
            "probability_at_least_one_phantom": round(
                1.0 - (1.0 - phantom)
                ** assumed_recorded_stock_units, 6),
            "delivered_service": round(delivered_service, 6),
            "expected_backorders": round(delivered_backorders, 6),
            "recorded_units_for_target": recorded_needed,
            "detection_probability_counting_20_recorded": round(
                1.0 - (1.0 - phantom) ** 20, 6),
            "detection_probability_counting_50_recorded": round(
                1.0 - (1.0 - phantom) ** 50, 6),
        }
    return {
        "phantom_inventory": {
            "mean_units_in_pipeline": round(mean, 6),
            "max_phantom_fraction_for_recorded_stock": round(
                max_phantom, 6),
            "by_assumed_phantom_fraction": rows,
        }
    }


def cannibalization_sensitivity(
    assumed_repair_turnaround_days: float = 30.0,
    assumed_transfer_days: float = 1.0,
    assumed_priority_weights: tuple[float, ...] = (
        1.0, 2.0, 5.0, 10.0, 20.0),
    assumed_fleet_sites: int = 20,
    assumed_failure_rate_per_site_year: float = 0.5,
    assumed_cannibalization_events_per_year: float = 2.5,
) -> dict[str, object]:
    """Cannibalization reallocates downtime; it creates none.

    Exact arithmetic under stated premises, not a claim about
    any real fleet. A failed critical site waits an assumed
    30-day repair, or takes a working unit from an assumed
    donor site and returns in an assumed 1 transfer day while
    the donor stays down the full assumed 30 days until the
    repaired unit comes back. Unweighted site-days lost rise
    from 30 to 31: the transfer day is paid twice, once by
    each site, so at equal priority cannibalization is about
    3.3% worse than waiting. It pays only as priority
    weighting: break-even needs the critical site to be worth
    about 1.034 donors at an assumed 1-day transfer (about
    1.304 at 7 days, 1.875 at 14), and weighted downtime
    falls by about 46.7%/76.7%/86.7%/91.7% at assumed weights
    of 2/5/10/20 -- a gain bought entirely by moving the hole,
    not closing it. The hole is exposed meanwhile: with an
    assumed 20 sites failing an assumed 0.5 times a site-year,
    at least one of the other 19 fails during the assumed
    30-day donor hole with probability about 54.2% (about
    32.3% at 0.25, 79.0% at 1.0), inviting a second donor and
    a chain. At an assumed 2.5 cannibalizations a year the
    fleet carries a mean of about 0.205 donor holes, is
    running at least one site short about 18.6% of the time
    and books 75 donor site-days a year that critical-site
    availability never shows. No value states any real
    failure rate, priority or requirement.
    """
    if assumed_repair_turnaround_days <= 0.0:
        raise ValueError("repair turnaround must be positive")
    if not 0.0 <= assumed_transfer_days \
            < assumed_repair_turnaround_days:
        raise ValueError(
            "transfer must be shorter than repair turnaround")
    if assumed_fleet_sites < 2:
        raise ValueError("fleet needs at least two sites")
    if assumed_failure_rate_per_site_year < 0.0:
        raise ValueError("failure rate must not be negative")
    if assumed_cannibalization_events_per_year < 0.0:
        raise ValueError("event rate must not be negative")
    repair = assumed_repair_turnaround_days
    transfer = assumed_transfer_days
    rows = {}
    for weight in assumed_priority_weights:
        if weight <= 0.0:
            raise ValueError("priority weight must be positive")
        waiting = weight * repair
        cannibalized = weight * transfer + repair
        rows[f"priority_weight_{weight:g}"] = {
            "weighted_site_days_waiting": round(waiting, 6),
            "weighted_site_days_cannibalized": round(
                cannibalized, 6),
            "weighted_reduction_fraction": round(
                (waiting - cannibalized) / waiting, 6),
        }
    mean_other = ((assumed_fleet_sites - 1)
                  * assumed_failure_rate_per_site_year
                  * repair / 365.0)
    mean_holes = (assumed_cannibalization_events_per_year
                  * repair / 365.0)
    return {
        "cannibalization": {
            "unweighted_site_days_waiting": round(repair, 6),
            "unweighted_site_days_cannibalized": round(
                transfer + repair, 6),
            "breakeven_priority_weight": round(
                repair / (repair - transfer), 6),
            "by_assumed_priority_weight": rows,
            "expected_other_failures_during_donor_hole": round(
                mean_other, 6),
            "probability_another_failure_during_hole": round(
                1.0 - math.exp(-mean_other), 6),
            "mean_donor_holes": round(mean_holes, 6),
            "probability_at_least_one_donor_hole": round(
                1.0 - math.exp(-mean_holes), 6),
            "donor_site_days_per_year": round(
                assumed_cannibalization_events_per_year * repair,
                6),
        }
    }


def maintenance_induced_failure_sensitivity(
    assumed_original_failures_per_year: float = 50.0,
    assumed_downtime_days_per_failure: float = 3.0,
    assumed_induced_probabilities: tuple[float, ...] = (
        0.0, 0.01, 0.02, 0.05, 0.10, 0.20),
    assumed_verification_days_per_intervention: float = 0.25,
    assumed_verification_catch_fraction: float = 0.90,
) -> dict[str, object]:
    """Every repair can also be the next failure's cause.

    Exact geometric arithmetic under stated premises, not a
    claim about any real crew or fleet. Each intervention is
    assumed to induce a further failure with probability p,
    independently, and that failure's repair can induce
    another, so total events multiply by 1/(1-p): at an
    assumed 50 original failures a year and an assumed 3
    downtime days each, p of 0.02/0.05/0.10/0.20 assumed
    turns 150 site-days into about 153.1/157.9/166.7/187.5
    -- the equipment is then blamed for an apparent failure
    rate inflated by the same factor and an apparent MTBF
    shortened by the fraction p. Scale makes even a small p
    a certainty somewhere: at least one induced failure
    among the assumed 50 originals has probability about
    63.6% at p 0.02 assumed and about 92.3% at 0.05, so
    "it never happens here" is not evidence p is zero.
    Independent verification is not free either: adding an
    assumed 0.25 day to every intervention and optimistically
    catching an assumed 90% of induced failures inside that
    window only pays above p of about 8.5% assumed (about
    3.6% if verification costs an assumed 0.1 day, about
    27.0% at an assumed 1 day) -- below that, verifying
    everything costs more downtime than the induced failures
    it prevents, and verification belongs on the interventions
    whose p or consequence is highest. Halving p from 0.10
    to 0.05 assumed saves about 8.77 site-days a year in
    this arithmetic, from 0.20 to 0.10 about 20.83. No value
    states any real induced-failure rate or requirement.
    """
    if assumed_original_failures_per_year <= 0.0:
        raise ValueError("original failures must be positive")
    if assumed_downtime_days_per_failure <= 0.0:
        raise ValueError("downtime per failure must be positive")
    if assumed_verification_days_per_intervention < 0.0:
        raise ValueError("verification time must not be negative")
    if not 0.0 <= assumed_verification_catch_fraction <= 1.0:
        raise ValueError("catch fraction must lie in [0, 1]")
    failures = assumed_original_failures_per_year
    downtime = assumed_downtime_days_per_failure
    verify = assumed_verification_days_per_intervention
    catch = assumed_verification_catch_fraction
    rows = {}
    for p in assumed_induced_probabilities:
        if not 0.0 <= p < 1.0:
            raise ValueError(
                "induced probability must lie in [0, 1)")
        multiplier = 1.0 / (1.0 - p)
        rows[f"induced_probability_{p:g}"] = {
            "event_multiplier": round(multiplier, 6),
            "total_events_per_year": round(
                failures * multiplier, 6),
            "site_days_per_year": round(
                failures * multiplier * downtime, 6),
            "extra_site_days_per_year": round(
                failures * downtime * (multiplier - 1.0), 6),
            "probability_at_least_one_induced": round(
                1.0 - (1.0 - p) ** failures, 6),
            "site_days_with_verification": round(
                failures * (downtime + verify)
                / (1.0 - p * (1.0 - catch)), 6),
        }
    # Verification pays when (D+v)/(1-p(1-c)) < D/(1-p), i.e.
    # p > v / ((D+v) - D(1-c)); the denominator is positive
    # whenever verification catches anything or costs time.
    denominator = (downtime + verify) - downtime * (1.0 - catch)
    breakeven = (verify / denominator
                 if denominator > 0.0 else float("inf"))
    return {
        "maintenance_induced_failure": {
            "baseline_site_days_per_year": round(
                failures * downtime, 6),
            "by_assumed_induced_probability": rows,
            "verification_breakeven_induced_probability": round(
                breakeven, 6),
            "site_days_saved_halving_p_0.10_to_0.05": round(
                failures * downtime
                * (1.0 / 0.90 - 1.0 / 0.95), 6),
            "site_days_saved_halving_p_0.20_to_0.10": round(
                failures * downtime
                * (1.0 / 0.80 - 1.0 / 0.90), 6),
        }
    }


def deferred_maintenance_backlog_sensitivity(
    assumed_jobs_arriving_per_year: float = 50.0,
    assumed_initial_backlog_jobs: float = 10.0,
    assumed_capacities_jobs_per_year: tuple[float, ...] = (
        40.0, 45.0, 48.0, 50.0, 55.0, 60.0),
    assumed_surge_capacity_jobs_per_year: float = 65.0,
    assumed_cost_growth_per_year_deferred: float = 0.20,
) -> dict[str, object]:
    """Deferred maintenance is a queue, not a savings account.

    Exact fluid arithmetic under stated premises, not a claim
    about any real fleet or budget. Jobs arrive at an assumed
    rate and crews complete an assumed capacity, so the backlog
    moves by arrivals minus capacity every year: from an
    assumed initial backlog of 10 jobs and an assumed 50 jobs
    arriving a year, an assumed capacity of 45 a year -- only
    10% short -- leaves 15/25/35 jobs after 1/3/5 assumed
    years, and by Little's law a job joining then waits about
    35/45 of a year, about 284 days, before work even starts.
    Capacity exactly equal to arrivals never clears anything:
    the assumed 10-job backlog and its about 73-day wait are
    permanent. Clearing takes capacity above arrivals, for as
    long as the surplus lasts: an assumed 55 a year clears the
    assumed backlog in 2 years, an assumed 60 in 1, and
    clearing it in an assumed 1/2/5 years needs an assumed
    60/55/52 jobs a year -- the catch-up bill is arrivals plus
    backlog over the chosen horizon, never arrivals alone.
    Waiting for a later surge does not freeze the bill: if the
    backlog first grows for an assumed 5 years at an assumed
    capacity of 45, an assumed surge capacity of 65 then needs
    about 2.33 years just to return to zero, during which the
    oldest jobs have waited years. And deferral can raise the
    job itself: at an assumed cost growth of 20% per year
    deferred, a job done 1/2/3/5 assumed years late costs
    about 1.20/1.44/1.73/2.49 times the on-time job, so the
    backlog compounds in money as well as in count. No value
    states any real backlog, capacity or cost growth.
    """
    if assumed_jobs_arriving_per_year <= 0.0:
        raise ValueError("arriving jobs must be positive")
    if assumed_initial_backlog_jobs < 0.0:
        raise ValueError("initial backlog must not be negative")
    if assumed_surge_capacity_jobs_per_year <= 0.0:
        raise ValueError("surge capacity must be positive")
    if assumed_cost_growth_per_year_deferred < 0.0:
        raise ValueError("cost growth must not be negative")
    arrivals = assumed_jobs_arriving_per_year
    initial = assumed_initial_backlog_jobs
    surge = assumed_surge_capacity_jobs_per_year
    growth = assumed_cost_growth_per_year_deferred
    rows = {}
    for capacity in assumed_capacities_jobs_per_year:
        if capacity <= 0.0:
            raise ValueError("capacity must be positive")
        net = arrivals - capacity
        backlog = {
            years: max(0.0, initial + net * years)
            for years in (1, 3, 5)
        }
        rows[f"capacity_{capacity:g}_per_year"] = {
            "net_backlog_change_per_year": round(net, 6),
            "backlog_after_1_year": round(backlog[1], 6),
            "backlog_after_3_years": round(backlog[3], 6),
            "backlog_after_5_years": round(backlog[5], 6),
            "wait_days_joining_after_5_years": round(
                backlog[5] / capacity * 365.0, 6),
            "years_to_clear_initial_backlog": (
                round(initial / (capacity - arrivals), 6)
                if capacity > arrivals else None),
            "surge_years_to_clear_after_5_years": (
                round(backlog[5] / (surge - arrivals), 6)
                if surge > arrivals else None),
        }
    return {
        "deferred_maintenance_backlog": {
            "by_assumed_capacity": rows,
            "capacity_to_clear_initial_in_1_year": round(
                arrivals + initial / 1.0, 6),
            "capacity_to_clear_initial_in_2_years": round(
                arrivals + initial / 2.0, 6),
            "capacity_to_clear_initial_in_5_years": round(
                arrivals + initial / 5.0, 6),
            "cost_multiplier_by_years_deferred": {
                f"deferred_{years}_years": round(
                    (1.0 + growth) ** years, 6)
                for years in (1, 2, 3, 5)
            },
        }
    }

def crew_turnover_training_sensitivity(
    assumed_crew_headcount: float = 20.0,
    assumed_annual_turnover_rates: tuple[float, ...] = (
        0.05, 0.10, 0.20, 0.30),
    assumed_vacancy_years_per_departure: float = 0.25,
    assumed_training_years_to_full_productivity: float = 1.0,
    assumed_trainee_productivity_fraction: float = 0.50,
    assumed_mentor_fraction_during_training: float = 0.10,
) -> dict[str, object]:
    """Headcount is not capacity while replacements ramp up.

    Exact steady-state arithmetic under stated premises, not a
    claim about any real crew. Each departure costs, in
    full-time-equivalent years, the assumed vacancy (0.25 year
    at zero), the assumed training year at an assumed 50%
    productivity (0.50 lost) and an assumed 10% mentor load
    over that year (0.10 lost): 0.85 FTE-years per departure
    before the replacement is whole. On an assumed crew of 20,
    assumed annual turnover of 5/10/20/30% therefore removes
    about 0.85/1.70/3.40/5.10 effective FTE -- about
    4.25/8.5/17.0/25.5% of nominal capacity -- so delivering
    20 effective FTE needs an assumed headcount of about
    20.89/21.86/24.10/26.85, and a roster funded at exactly
    20 heads is silently a 16.6-effective crew at 20% assumed
    turnover. Turnover also rewrites experience, not just
    count: the steady-state share with under two years in post
    is about 9.75/19/36/51%, median tenure falls from about
    13.5 to about 1.94 assumed years, and a randomly paired
    two-person crew is both-under-two-years about
    0.95/3.61/12.96/26.01% of the time. Keeping the capacity
    loss at or below an assumed 5% caps turnover at about
    5.88% a year under these premises (about 11.76% for an
    assumed 10% loss); shortening training or vacancy moves
    that ceiling, hiring faster alone does not, because every
    replacement re-pays the ramp. No value states any real
    turnover, vacancy, training time or productivity.
    """
    if assumed_crew_headcount <= 0.0:
        raise ValueError("crew headcount must be positive")
    if assumed_vacancy_years_per_departure < 0.0:
        raise ValueError("vacancy must not be negative")
    if assumed_training_years_to_full_productivity < 0.0:
        raise ValueError("training time must not be negative")
    if not 0.0 <= assumed_trainee_productivity_fraction <= 1.0:
        raise ValueError("trainee productivity must be in [0, 1]")
    if not 0.0 <= assumed_mentor_fraction_during_training <= 1.0:
        raise ValueError("mentor fraction must be in [0, 1]")
    headcount = assumed_crew_headcount
    training = assumed_training_years_to_full_productivity
    loss_per_departure = (
        assumed_vacancy_years_per_departure
        + (1.0 - assumed_trainee_productivity_fraction) * training
        + assumed_mentor_fraction_during_training * training)
    rows = {}
    for rate in assumed_annual_turnover_rates:
        if not 0.0 < rate < 1.0:
            raise ValueError("turnover rate must be in (0, 1)")
        departures = headcount * rate
        loss_fte = departures * loss_per_departure
        loss_fraction = loss_fte / headcount
        under_two = 1.0 - (1.0 - rate) ** 2
        rows[f"turnover_{rate:g}_per_year"] = {
            "departures_per_year": round(departures, 6),
            "effective_fte_lost": round(loss_fte, 6),
            "capacity_loss_fraction": round(loss_fraction, 6),
            "effective_fte_from_nominal_headcount": round(
                headcount - loss_fte, 6),
            "headcount_for_full_effective_crew": round(
                headcount / (1.0 - loss_fraction), 6),
            "trainees_in_pipeline": round(departures * training, 6),
            "share_under_two_years": round(under_two, 6),
            "median_tenure_years": round(
                math.log(0.5) / math.log(1.0 - rate), 6),
            "pair_both_under_two_years_probability": round(
                under_two ** 2, 6),
        }
    return {
        "crew_turnover_training": {
            "fte_years_lost_per_departure": round(
                loss_per_departure, 6),
            "by_assumed_turnover_rate": rows,
            "turnover_ceiling_for_5_percent_capacity_loss": round(
                0.05 / loss_per_departure, 6)
            if loss_per_departure > 0.0 else None,
            "turnover_ceiling_for_10_percent_capacity_loss": round(
                0.10 / loss_per_departure, 6)
            if loss_per_departure > 0.0 else None,
        }
    }


def shift_coverage_sensitivity(
    assumed_hours_per_post_year: float = 8760.0,
    assumed_nominal_hours_per_worker_year: float = 2080.0,
    assumed_unavailable_fractions: tuple[float, ...] = (
        0.0, 0.10, 0.20, 0.30),
    assumed_roster_sizes: tuple[int, ...] = (4, 5, 6),
    assumed_office_hours_per_week: float = 40.0,
) -> dict[str, object]:
    """One continuously staffed post is not one person, or four.

    Exact arithmetic under stated premises, not a claim about
    any real roster, contract or labour rule. An assumed post
    staffed around the clock needs an assumed 8,760 hours a
    year; an assumed worker contracted for an assumed
    40 hours a week over an assumed 52 weeks offers an
    assumed 2,080 nominal hours, so even with zero assumed
    unavailability one post needs about 4.21 workers. With
    an assumed unavailable fraction (leave, holidays,
    training, sickness and every other absence folded into
    one assumed number) of 10/20/30%, the requirement rises
    to about 4.68/5.26/6.02 workers per post. A roster of
    four assumed heads therefore covers only about
    95.0/85.5/76.0/66.5% of the post at assumed
    unavailability of 0/10/20/30%, leaving about
    440/1,272/2,104/2,936 uncovered hours a year; five
    assumed heads still leave about 440 uncovered hours at
    20% assumed unavailability. Inverted, a roster of five
    assumed heads tolerates at most about 15.77% assumed
    unavailability before the post goes uncovered, six about
    29.81%, and four tolerates none at all -- it is short
    even if nobody is ever absent. The hours are also not
    office hours: against an assumed 40-hour office week,
    about 76.19% of a continuous post (about 6,674 assumed
    hours a year) falls outside it, so a plan staffed only
    in office hours is a plan for about 23.81% of the year.
    No value states any real working time, leave, roster or
    coverage.
    """
    if assumed_hours_per_post_year <= 0.0:
        raise ValueError("post hours must be positive")
    if assumed_nominal_hours_per_worker_year <= 0.0:
        raise ValueError("nominal hours must be positive")
    if not 0.0 < assumed_office_hours_per_week < 168.0:
        raise ValueError("office hours must be in (0, 168)")
    post = assumed_hours_per_post_year
    nominal = assumed_nominal_hours_per_worker_year
    rows = {}
    for fraction in assumed_unavailable_fractions:
        if not 0.0 <= fraction < 1.0:
            raise ValueError("unavailable fraction must be in [0, 1)")
        available = nominal * (1.0 - fraction)
        row = {
            "available_hours_per_worker_year": round(available, 6),
            "workers_required_per_post": round(post / available, 6),
        }
        for roster in assumed_roster_sizes:
            if roster <= 0:
                raise ValueError("roster size must be positive")
            covered = roster * available
            row[f"roster_{roster}_coverage_fraction"] = round(
                covered / post, 6)
            row[f"roster_{roster}_uncovered_hours_year"] = round(
                max(0.0, post - covered), 6)
        rows[f"unavailable_{fraction:g}"] = row
    ceilings = {}
    for roster in assumed_roster_sizes:
        if roster <= 0:
            raise ValueError("roster size must be positive")
        ceilings[f"roster_{roster}"] = round(
            1.0 - post / (roster * nominal), 6)
    outside = 1.0 - assumed_office_hours_per_week / 168.0
    return {
        "shift_coverage": {
            "by_assumed_unavailable_fraction": rows,
            "max_unavailable_fraction_by_roster": ceilings,
            "share_of_post_outside_assumed_office_week": round(
                outside, 6),
            "hours_outside_assumed_office_week_year": round(
                post * outside, 6),
        }
    }


def oncall_escalation_sensitivity(
    assumed_ack_probabilities: tuple[float, ...] = (0.7, 0.8, 0.9),
    assumed_chain_lengths: tuple[int, ...] = (1, 2, 3, 4),
    assumed_ack_window_minutes: float = 15.0,
    assumed_incidents_per_year: float = 50.0,
    assumed_common_unavailable_fractions: tuple[float, ...] = (
        0.0, 0.01, 0.05, 0.10),
) -> dict[str, object]:
    """An on-call name is not an acknowledgement.

    Exact arithmetic under stated premises, not a claim about
    any real roster or person. If each assumed responder
    acknowledges within an assumed window with assumed
    probability p, independently, a sequential chain of k
    assumed responders leaves nobody acknowledging with
    probability (1-p)^k: at assumed p of 0.8 that is about
    20/4/0.8/0.16% for k of 1/2/3/4, and at assumed p of
    0.7 even four assumed responders leave about 0.81%.
    Against an assumed 50 incidents a year, one assumed
    responder at assumed p of 0.8 means about 10 incidents
    a year nobody acknowledges, three mean about 0.4.
    Reaching an assumed no-acknowledgement probability of
    0.1% needs an assumed chain of 6/5/3 responders at
    assumed p of 0.7/0.8/0.9. Depth is bought with time:
    with an assumed 15-minute window per step, the worst
    case before the chain is exhausted is 15/30/45/60
    assumed minutes for k of 1/2/3/4, so a deadline shorter
    than k windows cannot use the whole chain. Independence
    is the fragile premise: if an assumed common fraction c
    of incidents makes every responder unavailable at once
    (same night, same dead coverage, same event), the
    no-acknowledgement probability is c + (1-c)(1-p)^k and
    never falls below c -- at assumed p of 0.8 and assumed
    c of 5%, lengthening the chain from two to six assumed
    responders moves it only from about 8.8% to about
    5.01%, against 0.0064% under independence. No value
    states any real acknowledgement rate or roster.
    """
    if assumed_ack_window_minutes <= 0.0:
        raise ValueError("ack window must be positive")
    if assumed_incidents_per_year < 0.0:
        raise ValueError("incidents per year must be non-negative")
    for length in assumed_chain_lengths:
        if length <= 0:
            raise ValueError("chain length must be positive")
    rows = {}
    for probability in assumed_ack_probabilities:
        if not 0.0 < probability < 1.0:
            raise ValueError("ack probability must be in (0, 1)")
        miss = 1.0 - probability
        row = {}
        for length in assumed_chain_lengths:
            no_ack = miss ** length
            row[f"chain_{length}"] = {
                "no_acknowledgement_probability": round(no_ack, 6),
                "expected_unacknowledged_incidents_year": round(
                    assumed_incidents_per_year * no_ack, 6),
                "expected_attempts": round(
                    sum(miss ** i for i in range(length)), 6),
                "worst_case_minutes_to_exhaust_chain": round(
                    length * assumed_ack_window_minutes, 6),
            }
        for target in (0.001, 0.0001):
            needed = 1
            while miss ** needed > target:
                needed += 1
            row[f"chain_for_no_ack_at_most_{target:g}"] = needed
        rows[f"ack_{probability:g}"] = row
    common = {}
    for fraction in assumed_common_unavailable_fractions:
        if not 0.0 <= fraction < 1.0:
            raise ValueError(
                "common unavailable fraction must be in [0, 1)")
        entry = {}
        for length in assumed_chain_lengths:
            entry[f"chain_{length}_no_ack_at_ack_0.8"] = round(
                fraction + (1.0 - fraction) * 0.2 ** length, 6)
        common[f"common_{fraction:g}"] = entry
    return {
        "oncall_escalation": {
            "by_assumed_ack_probability": rows,
            "common_unavailability_floor_at_ack_0.8": common,
        }
    }


def simultaneous_incident_sensitivity(
    assumed_incident_rates_per_day: tuple[float, ...] = (0.5, 1.0, 2.0),
    assumed_handling_hours: float = 4.0,
    assumed_responder_counts: tuple[int, ...] = (1, 2, 3, 4),
    assumed_surge_multipliers: tuple[float, ...] = (5.0, 10.0, 20.0),
) -> dict[str, object]:
    """Low average occupancy is not a free responder.

    Exact Erlang B (loss-system) arithmetic under stated
    premises, not a claim about any real incident rate or
    roster. Assumed incidents arrive as a Poisson stream at
    an assumed rate per day and each occupies one assumed
    responder for an assumed mean handling time, so the
    offered load is a = rate x handling_hours / 24 erlangs
    and an incident that finds every assumed responder busy
    is blocked (it waits unhandled; there is no queue in
    this model, unlike the repair-crew queue). At an
    assumed 1 incident a day and assumed 4-hour handling,
    a is about 0.167 -- one assumed responder looks only
    about 16.7% busy on average -- yet about 14.3% of
    arriving incidents find that sole responder busy
    (about 52 blocked a year), because arrivals sample
    busy moments, not the average. Two assumed responders
    still block about 1.18% (about 4.3 a year); three block
    about 0.065%. Doubling assumed handling time to 8 hours
    is exactly doubling the assumed rate in this arithmetic
    (a about 0.333, one responder blocks 25%). Surge is
    where the roster breaks: an assumed 5/10/20 times rate
    multiplier (storm, flood, shared failure) takes a to
    about 0.83/1.67/3.33, two assumed responders block
    about 15.9/34.2/56.2% and even four block about
    0.88/6.24/24.3%; holding blocking at or below an
    assumed 1% needs 3 assumed responders at the base rate
    and 4/6/9 under those assumed surges, and at or below
    an assumed 0.1% needs 3 and 6/8/11. Correlated arrivals
    break the Poisson premise and make blocking worse, so
    these are floors. No value states any real incident
    rate, handling time or roster.
    """
    if assumed_handling_hours <= 0.0:
        raise ValueError("handling hours must be positive")
    for count in assumed_responder_counts:
        if count <= 0:
            raise ValueError("responder count must be positive")

    def erlang_b(responders: int, load: float) -> float:
        blocking = 1.0
        for k in range(1, responders + 1):
            blocking = load * blocking / (k + load * blocking)
        return blocking

    def row(rate_per_day: float) -> dict[str, object]:
        load = rate_per_day * assumed_handling_hours / 24.0
        entry: dict[str, object] = {
            "offered_load_erlangs": round(load, 6),
        }
        for count in assumed_responder_counts:
            blocking = erlang_b(count, load)
            entry[f"responders_{count}"] = {
                "blocking_probability": round(blocking, 6),
                "blocked_incidents_per_year": round(
                    rate_per_day * 365.0 * blocking, 6),
                "blocked_incidents_per_day": round(
                    rate_per_day * blocking, 6),
            }
        for target in (0.01, 0.001):
            needed = 1
            while erlang_b(needed, load) > target:
                needed += 1
            entry[f"responders_for_blocking_at_most_{target:g}"] = needed
        return entry

    rows = {}
    for rate in assumed_incident_rates_per_day:
        if rate < 0.0:
            raise ValueError("incident rate must be non-negative")
        rows[f"rate_{rate:g}_per_day"] = row(rate)
    surge = {}
    for multiplier in assumed_surge_multipliers:
        if multiplier <= 0.0:
            raise ValueError("surge multiplier must be positive")
        surge[f"surge_x{multiplier:g}_on_rate_1"] = row(multiplier * 1.0)
    return {
        "simultaneous_incidents": {
            "by_assumed_rate_per_day": rows,
            "surge_on_assumed_rate_1_per_day": surge,
        }
    }


def incident_priority_sensitivity(
    assumed_total_rates_per_day: tuple[float, ...] = (2.0, 4.0, 5.0),
    assumed_mean_handling_hours: float = 4.0,
    assumed_high_priority_fractions: tuple[float, ...] = (
        0.1, 0.25, 0.5),
) -> dict[str, object]:
    """Labelling everything urgent destroys the priority.

    Exact nonpreemptive-priority M/G/1 arithmetic (Cobham)
    under stated premises, not a claim about any real
    incident rate, handling time or triage rule. One assumed
    responder handles assumed incidents arriving as a
    Poisson stream; handling is exponential with an assumed
    mean, so the residual-service term is
    W0 = 0.5 x rate x E[handling^2]. High-priority assumed
    incidents jump the queue but cannot interrupt the job in
    progress; low-priority assumed incidents wait behind
    both. Mean queue waits are W_high = W0/(1-rho_high) and
    W_low = W0/((1-rho_high)(1-rho_total)), against
    W_fcfs = W0/(1-rho_total) with no priority at all. At an
    assumed 4 incidents a day and assumed 4-hour handling
    (utilization about 0.667), first-come-first-served waits
    about 8 hours in queue; with an assumed 10% labelled
    high, high waits about 2.86 hours and low about 8.57
    hours, but with an assumed 50% labelled high, high
    waits about 4 hours and low about 12 hours -- priority
    inflation taxes the urgent and starves the rest. Even a
    vanishingly rare high class cannot wait less than the
    residual floor W0, about 2.67 hours here, because the
    job in progress is never interrupted; only preemption
    (with its own restart cost) breaks that floor. At an
    assumed 5 a day (utilization about 0.833) the same
    assumed 10%/50% high shares give high waits of about
    3.64/5.71 hours and low waits of about 21.8/34.3 hours
    against about 20 hours first-come-first-served. The
    low-class penalty factor over first-come-first-served is
    exactly 1/(1-rho_high), and the utilization-weighted
    mean wait is conserved: priority only moves waiting
    between classes, it never deletes it. Correlated
    arrivals and heavier-tailed handling raise W0, so these
    are floors. No value states any real rate, handling
    time or priority share.
    """
    if assumed_mean_handling_hours <= 0.0:
        raise ValueError("handling hours must be positive")
    for fraction in assumed_high_priority_fractions:
        if not 0.0 < fraction < 1.0:
            raise ValueError("high fraction must lie in (0, 1)")
    mean_days = assumed_mean_handling_hours / 24.0
    second_moment_days2 = 2.0 * mean_days ** 2  # exponential
    rows = {}
    for rate in assumed_total_rates_per_day:
        if rate <= 0.0:
            raise ValueError("incident rate must be positive")
        rho = rate * mean_days
        if rho >= 1.0:
            raise ValueError("utilization must stay below 1")
        w0_hours = 0.5 * rate * second_moment_days2 * 24.0
        entry: dict[str, object] = {
            "utilization": round(rho, 6),
            "residual_floor_hours": round(w0_hours, 6),
            "fcfs_queue_wait_hours": round(w0_hours / (1.0 - rho), 6),
        }
        for fraction in assumed_high_priority_fractions:
            rho_high = rho * fraction
            w_high = w0_hours / (1.0 - rho_high)
            w_low = w0_hours / ((1.0 - rho_high) * (1.0 - rho))
            entry[f"high_fraction_{fraction:g}"] = {
                "high_queue_wait_hours": round(w_high, 6),
                "low_queue_wait_hours": round(w_low, 6),
                "low_penalty_factor_over_fcfs": round(
                    1.0 / (1.0 - rho_high), 6),
                "utilization_weighted_wait_hours": round(
                    rho_high * w_high
                    + (rho - rho_high) * w_low, 6),
            }
        rows[f"rate_{rate:g}_per_day"] = entry
    return {"incident_priority": {"by_assumed_total_rate_per_day": rows}}


def preemption_restart_cost_sensitivity(
    assumed_high_rates_per_day: tuple[float, ...] = (
        0.4, 2.0, 2.5, 6.0, 12.0),
    assumed_low_work_hours: float = 4.0,
    assumed_high_handling_hours: float = 4.0,
    assumed_checkpoint_interval_hours: float = 1.0,
) -> dict[str, object]:
    """Preemption breaks the residual floor, restart bills it back.

    Exact Poisson-interruption arithmetic under stated
    premises, not a claim about any real incident rate or
    handling time. An assumed low-priority job needs an
    assumed amount of work; assumed high-priority incidents
    arrive as a Poisson stream while it is being worked and
    preempt it at once, each occupying the responder for an
    assumed mean handling time. If the low job resumes where
    it stopped, expected completion is
    S + rate x S x H. If it restarts from zero after every
    preemption, it needs one uninterrupted window of length
    S and expected completion is
    (exp(rate x S) - 1) x (1/rate + H): the exponential is
    the wasted partial work. Checkpointing every assumed
    interval bounds the loss to one segment (checkpoint
    overhead assumed zero here, so it must be declared in
    any real plan). At assumed high rates of 0.4/2.0/2.5 a
    day -- the 10%/50% high shares of the assumed 4/day and
    50% of the assumed 5/day in the priority section -- an
    assumed 4-hour low job completes in about
    4.27/5.33/5.67 hours with resume, about 4.41/6.33/7.03
    hours with restart, and about 4.30/5.56/5.97 hours with
    assumed hourly checkpoints; the chance of at least one
    preemption inside the first attempt is about
    6.4/28.3/34.1%. The bill explodes once rate x S passes
    one: at assumed 6 high a day (rate x S = 1) restart
    takes about 13.75 hours against 8.00 with resume, and
    at assumed 12 a day about 38.3 hours against 12.0 --
    the low job is not slow, it is repeatedly erased.
    Preemption is therefore only bought with resumable
    state: notes, checkpoints and partial results that
    survive interruption, or the urgent class is paid for
    by deleting the rest. No value states any real rate,
    handling time or checkpoint cost.
    """
    if assumed_low_work_hours <= 0.0:
        raise ValueError("low work hours must be positive")
    if assumed_high_handling_hours <= 0.0:
        raise ValueError("high handling hours must be positive")
    if not 0.0 < assumed_checkpoint_interval_hours \
            <= assumed_low_work_hours:
        raise ValueError(
            "checkpoint interval must lie in (0, low work]")
    import math
    work = assumed_low_work_hours
    handling = assumed_high_handling_hours
    rows = {}
    for rate_day in assumed_high_rates_per_day:
        if rate_day <= 0.0:
            raise ValueError("high rate must be positive")
        rate = rate_day / 24.0  # per hour, while low is worked
        resume = work + rate * work * handling
        restart = (math.exp(rate * work) - 1.0) * (
            1.0 / rate + handling)
        remaining = work
        checkpointed = 0.0
        while remaining > 1e-12:
            segment = min(
                assumed_checkpoint_interval_hours, remaining)
            checkpointed += (math.exp(rate * segment) - 1.0) * (
                1.0 / rate + handling)
            remaining -= segment
        rows[f"high_rate_{rate_day:g}_per_day"] = {
            "rate_times_work": round(rate * work, 6),
            "prob_preempted_in_first_attempt": round(
                1.0 - math.exp(-rate * work), 6),
            "resume_completion_hours": round(resume, 6),
            "restart_completion_hours": round(restart, 6),
            "checkpointed_completion_hours": round(
                checkpointed, 6),
            "restart_waste_over_resume_hours": round(
                restart - resume, 6),
        }
    return {"preemption_restart_cost": {
        "by_assumed_high_rate_per_day": rows}}


def shift_handover_sensitivity(
    assumed_incident_durations_hours: tuple[float, ...] = (
        2.0, 4.0, 8.0, 12.0, 24.0, 48.0),
    assumed_shift_length_hours: float = 12.0,
    assumed_shift_lengths_hours: tuple[float, ...] = (
        8.0, 12.0, 24.0),
    assumed_rebrief_hours_per_handover: float = 0.5,
    assumed_drop_probability_per_handover: float = 0.10,
    assumed_structured_drop_probability: float = 0.02,
) -> dict[str, object]:
    """A long incident is re-explained, and each retelling can drop a fact.

    Exact boundary-crossing arithmetic under stated
    premises, not a claim about any real shift length,
    incident duration or handover quality. An assumed
    incident of duration D starts at a uniform phase inside
    an assumed shift of length L, so the expected number of
    shift boundaries it crosses is exactly D/L and the
    chance of crossing at least one is min(1, D/L): every
    assumed incident lasting a full assumed shift or more
    is handed over with certainty. Each assumed handover
    adds an assumed serial re-brief time, so expected
    overhead is h x D/L -- a constant assumed fraction h/L
    of duration, about 4.17% at the assumed values -- and
    carries an assumed independent probability q of
    dropping a critical fact. With D = kL + r the handover
    count is k or k+1, so the chance of at least one drop
    is exact, not a Poisson approximation. At the assumed
    12-hour shift, assumed incidents of 2/4/8 hours cross a
    boundary about 16.7/33.3/66.7% of the time and drop a
    fact about 1.67/3.33/6.67% of the time at assumed
    q = 0.10; assumed 12/24/48-hour incidents always cross,
    expect 1/2/4 handovers and 0.5/1.0/2.0 hours of
    re-brief, and drop at least one fact about
    10.0/19.0/34.4% of the time. For an assumed 24-hour
    incident, assumed 8/12/24-hour shifts expect 3/2/1
    handovers, 1.5/1.0/0.5 hours of re-brief and drop
    chances of about 27.1/19.0/10.0% -- longer shifts buy
    fewer handovers, while any fatigue cost of the longer
    shift is outside this arithmetic and must be declared
    separately, never netted silently. Cutting the assumed
    drop probability from 0.10 to an assumed structured,
    written 0.02 cuts the assumed 48-hour drop chance from
    about 34.4% to about 7.8%: the written incident log,
    not memory, is what survives the boundary. No value
    states any real duration, shift length, re-brief time
    or drop probability.
    """
    if assumed_shift_length_hours <= 0.0:
        raise ValueError("shift length must be positive")
    if assumed_rebrief_hours_per_handover < 0.0:
        raise ValueError("re-brief hours must be non-negative")
    for q in (assumed_drop_probability_per_handover,
              assumed_structured_drop_probability):
        if not 0.0 <= q <= 1.0:
            raise ValueError("drop probability must lie in [0, 1]")

    def row(duration: float, shift: float, q: float) -> dict:
        if duration <= 0.0:
            raise ValueError("incident duration must be positive")
        if shift <= 0.0:
            raise ValueError("shift length must be positive")
        whole = int(duration // shift)
        rest = duration - whole * shift
        frac = rest / shift
        prob_no_drop = ((1.0 - frac) * (1.0 - q) ** whole
                        + frac * (1.0 - q) ** (whole + 1))
        expected = duration / shift
        overhead = assumed_rebrief_hours_per_handover * expected
        return {
            "expected_handovers": round(expected, 6),
            "prob_at_least_one_handover": round(
                min(1.0, expected), 6),
            "expected_rebrief_hours": round(overhead, 6),
            "expected_elapsed_hours": round(duration + overhead, 6),
            "prob_at_least_one_dropped_fact": round(
                1.0 - prob_no_drop, 6),
            "expected_dropped_facts": round(q * expected, 6),
        }

    q = assumed_drop_probability_per_handover
    by_duration = {
        f"duration_{d:g}_hours": row(
            d, assumed_shift_length_hours, q)
        for d in assumed_incident_durations_hours}
    by_shift = {
        f"shift_{s:g}_hours": row(24.0, s, q)
        for s in assumed_shift_lengths_hours}
    longest = max(assumed_incident_durations_hours)
    structured = row(longest, assumed_shift_length_hours,
                     assumed_structured_drop_probability)
    return {"shift_handover": {
        "by_assumed_duration_hours": by_duration,
        "assumed_24_hour_incident_by_assumed_shift_hours":
            by_shift,
        "longest_assumed_incident_structured_handover":
            structured}}


def shift_fatigue_sensitivity(
    assumed_shift_lengths_hours: tuple[float, ...] = (
        8.0, 12.0, 16.0, 24.0),
    assumed_baseline_error_rate_per_hour: float = 0.01,
    assumed_fatigue_doubling_hours: float = 8.0,
    assumed_doubling_hours_options: tuple[float, ...] = (
        6.0, 8.0, 12.0),
) -> dict[str, object]:
    """A longer shift buys fewer handovers and pays in fatigue.

    Exact integral of an assumed exponentially growing
    error hazard, not a claim about any real operator,
    shift or error rate. The assumed hazard of a critical
    error at hour t into a shift is lambda0 x 2^(t/H):
    it starts at an assumed baseline lambda0 per hour and
    doubles every assumed H hours of continuous duty, with
    no rest, circadian or task effect -- those sit outside
    this arithmetic and must be declared separately.
    Expected errors in a shift of length L are exactly
    lambda0 x (H/ln 2) x (2^(L/H) - 1), and covering an
    assumed 24 hours takes 24/L such shifts, each assumed
    to start fresh. At assumed lambda0 = 0.01 per hour and
    assumed H = 8 hours, assumed 8/12/16/24-hour shifts
    expect about 0.115/0.211/0.346/0.808 errors per shift
    and about 0.346/0.422/0.519/0.808 per covered day, so
    the chance of at least one assumed critical error in
    the day rises from about 29.3% to about 55.4% even
    though the longer shift has fewer handovers: the
    average hazard over the shift is about 1.44/1.76/
    2.16/3.37 times baseline, the hazard at the end is
    2/2.83/4/8 times baseline, and about 58.6/62.7/66.7/
    73.9% of expected errors fall in the second half. The
    assumed doubling time dominates the answer: for an
    assumed 24-hour shift, assumed H of 6/8/12 hours gives
    about 1.298/0.808/0.519 expected errors and about
    72.7/55.4/40.5% chance of at least one, so H is a
    quantity to measure, never a constant to borrow. No
    value states any real error rate, fatigue curve or
    safe shift length.
    """
    if assumed_baseline_error_rate_per_hour < 0.0:
        raise ValueError("baseline error rate must be non-negative")
    if assumed_fatigue_doubling_hours <= 0.0:
        raise ValueError("fatigue doubling time must be positive")
    lam0 = assumed_baseline_error_rate_per_hour
    horizon = 24.0

    def row(shift: float, doubling: float) -> dict:
        if shift <= 0.0:
            raise ValueError("shift length must be positive")
        if doubling <= 0.0:
            raise ValueError(
                "fatigue doubling time must be positive")
        growth = 2.0 ** (shift / doubling)
        per_shift = (lam0 * (doubling / math.log(2.0))
                     * (growth - 1.0))
        per_day = per_shift * horizon / shift
        second_half = ((growth - 2.0 ** (shift / (2.0 * doubling)))
                       / (growth - 1.0))
        return {
            "expected_errors_per_shift": round(per_shift, 6),
            "expected_errors_per_covered_day": round(per_day, 6),
            "prob_at_least_one_error_per_day": round(
                1.0 - math.exp(-per_day), 6),
            "average_hazard_multiplier": round(
                per_shift / (lam0 * shift), 6) if lam0 else 1.0,
            "end_of_shift_hazard_multiplier": round(growth, 6),
            "share_of_expected_errors_in_second_half": round(
                second_half, 6),
            "shifts_per_covered_day": round(horizon / shift, 6),
        }

    by_shift = {
        f"shift_{length:g}_hours": row(
            length, assumed_fatigue_doubling_hours)
        for length in assumed_shift_lengths_hours}
    longest = max(assumed_shift_lengths_hours)
    by_doubling = {
        f"doubling_{h:g}_hours": row(longest, h)
        for h in assumed_doubling_hours_options}
    return {"shift_fatigue": {
        "by_assumed_shift_hours": by_shift,
        "longest_assumed_shift_by_assumed_doubling_hours":
            by_doubling}}

def rest_recovery_sensitivity(
    assumed_shift_length_hours: float = 12.0,
    assumed_rest_lengths_hours: tuple[float, ...] = (
        8.0, 12.0, 16.0, 24.0, 48.0),
    assumed_baseline_error_rate_per_hour: float = 0.01,
    assumed_fatigue_doubling_hours: float = 8.0,
    assumed_recovery_half_life_hours: float = 8.0,
    assumed_half_life_options_hours: tuple[float, ...] = (
        4.0, 8.0, 12.0, 24.0),
    assumed_reference_rest_hours: float = 12.0,
    assumed_penalty_targets: tuple[float, ...] = (
        1.05, 1.10, 1.25, 1.50, 2.00),
) -> dict[str, object]:
    """Rest between shifts does not reset the fatigue clock.

    Exact steady state of an assumed fatigue-age account,
    not a claim about any real operator, roster or error
    rate. Fatigue is an assumed effective age a, in hours
    of continuous-duty equivalent: an assumed shift of
    length L adds L to the age, and assumed rest of length
    R decays it by the assumed factor 2^(-R/Hr), with Hr
    the assumed recovery half-life. Repeated shift/rest
    cycles settle at the exact steady starting age
    a* = L x d/(1-d), d = 2^(-R/Hr) -- never zero for any
    finite assumed rest. The assumed error hazard of the
    fatigue section, lambda0 x 2^(t/H), then starts the
    shift already multiplied by 2^(a*/H), so expected
    errors per shift are exactly the fresh-shift value
    times that multiplier. At assumed L = 12 hours,
    assumed lambda0 = 0.01 per hour, assumed H = 8 hours
    and assumed Hr = 8 hours, assumed rest of 8/12/16/
    24/48 hours settles at a starting age of about 12.0/
    6.56/4.0/1.71/0.19 hours, a hazard multiplier of
    about 2.83/1.77/1.41/1.16/1.02 and about 0.597/
    0.373/0.298/0.245/0.215 expected errors per shift
    against about 0.211 fresh: the assumed 12-on/12-off
    rotation never starts fresh, and holding the penalty
    to an assumed 10% needs about 28.6 assumed hours of
    rest, to an assumed 25% about 20.0. The assumed
    recovery half-life dominates: at assumed 12 hours of
    rest, assumed Hr of 4/8/12/24 hours gives multipliers
    of about 1.16/1.77/2.83/12.3, so Hr is a quantity to
    measure, never a constant to borrow. No value states
    any real error rate, recovery curve or safe roster.
    """
    if assumed_shift_length_hours <= 0.0:
        raise ValueError("shift length must be positive")
    if assumed_baseline_error_rate_per_hour < 0.0:
        raise ValueError("baseline error rate must be non-negative")
    if assumed_fatigue_doubling_hours <= 0.0:
        raise ValueError("fatigue doubling time must be positive")
    if assumed_recovery_half_life_hours <= 0.0:
        raise ValueError("recovery half-life must be positive")
    lam0 = assumed_baseline_error_rate_per_hour
    shift = assumed_shift_length_hours
    doubling = assumed_fatigue_doubling_hours
    fresh = (lam0 * (doubling / math.log(2.0))
             * (2.0 ** (shift / doubling) - 1.0))

    def row(rest: float, half_life: float) -> dict:
        if rest < 0.0:
            raise ValueError("rest length must be non-negative")
        if half_life <= 0.0:
            raise ValueError(
                "recovery half-life must be positive")
        decay = 2.0 ** (-rest / half_life)
        if decay >= 1.0:
            raise ValueError(
                "zero rest has no steady state")
        age = shift * decay / (1.0 - decay)
        multiplier = 2.0 ** (age / doubling)
        errors = fresh * multiplier
        return {
            "steady_starting_age_hours": round(age, 6),
            "hazard_multiplier_vs_fresh": round(multiplier, 6),
            "expected_errors_per_shift": round(errors, 6),
            "prob_at_least_one_error_per_shift": round(
                1.0 - math.exp(-errors), 6),
        }

    by_rest = {
        f"rest_{length:g}_hours": row(
            length, assumed_recovery_half_life_hours)
        for length in assumed_rest_lengths_hours}
    by_half_life = {
        f"half_life_{h:g}_hours": row(
            assumed_reference_rest_hours, h)
        for h in assumed_half_life_options_hours}
    rest_for_target = {}
    for target in assumed_penalty_targets:
        if target <= 1.0:
            raise ValueError("penalty target must exceed 1")
        max_age = doubling * math.log2(target)
        decay = max_age / (shift + max_age)
        rest_for_target[f"penalty_at_most_{target:g}"] = round(
            -assumed_recovery_half_life_hours
            * math.log2(decay), 6)
    return {"rest_recovery": {
        "fresh_shift_expected_errors": round(fresh, 6),
        "by_assumed_rest_hours": by_rest,
        "reference_rest_by_assumed_half_life_hours":
            by_half_life,
        "assumed_rest_hours_for_penalty_target":
            rest_for_target}}



def circadian_night_sensitivity(
    assumed_baseline_error_rate_per_hour: float = 0.01,
    assumed_fatigue_doubling_hours: float = 8.0,
    assumed_night_start_hour: float = 0.0,
    assumed_night_end_hour: float = 6.0,
    assumed_night_multiplier: float = 2.0,
    assumed_shift_starts_and_lengths: tuple[
        tuple[float, float], ...] = (
        (6.0, 8.0), (14.0, 8.0), (22.0, 8.0),
        (7.0, 12.0), (19.0, 12.0)),
    assumed_reference_start_and_length: tuple[
        float, float] = (22.0, 8.0),
    assumed_night_multiplier_options: tuple[float, ...] = (
        1.0, 1.5, 2.0, 3.0),
    assumed_rotation_offsets_hours: tuple[float, ...] = (
        0.0, 2.0, 4.0, 6.0),
    assumed_rotation_shift_length_hours: float = 8.0,
) -> dict[str, object]:
    """The same shift is not the same shift at night.

    Exact piecewise integral of an assumed hazard, not a
    claim about any real operator, roster or error rate.
    The assumed hazard of the fatigue section,
    lambda0 x 2^(t/H) at t hours into a fresh shift, is
    multiplied by an assumed factor k inside an assumed
    night window of the clock and by 1 outside it, so
    expected errors depend on where the shift sits on
    the clock, not only on its length. At assumed
    lambda0 = 0.01 per hour, assumed H = 8 hours, an
    assumed night window of 00:00-06:00 and assumed
    k = 2, assumed 8-hour shifts starting at 06:00 and
    14:00 expect about 0.115 errors each, while the
    assumed 22:00-06:00 shift expects about 0.209 --
    about 1.81 times the same shift without the night
    factor, with about 89.6% of its expected errors in
    the assumed night window, which is 75% of its hours
    but its last, most fatigued hours. An assumed
    12-hour shift starting at 19:00 expects about 0.332
    against about 0.211 starting at 07:00. Alignment
    alone moves the covered day: three assumed fresh
    8-hour shifts covering 24 hours expect about 0.425
    errors per day when the rotation starts at 00:00
    and about 0.440 when it starts at 06:00, with the
    same assumed night hours covered, because the
    growing fatigue hazard weights night hours late in
    a shift more than night hours early in one. The
    assumed night multiplier dominates: for the assumed
    22:00 shift, assumed k of 1/1.5/2/3 gives about
    0.115/0.162/0.209/0.303 expected errors, so k and
    the night window are quantities to measure, never
    constants to borrow. No value states any real error
    rate, circadian curve or safe roster.
    """
    if assumed_baseline_error_rate_per_hour < 0.0:
        raise ValueError("baseline error rate must be non-negative")
    if assumed_fatigue_doubling_hours <= 0.0:
        raise ValueError("fatigue doubling time must be positive")
    if not 0.0 <= assumed_night_start_hour < 24.0:
        raise ValueError("night start must be a clock hour")
    if not 0.0 < assumed_night_end_hour <= 24.0:
        raise ValueError("night end must be a clock hour")
    if assumed_night_end_hour <= assumed_night_start_hour:
        raise ValueError("night window must not wrap midnight")
    lam0 = assumed_baseline_error_rate_per_hour
    doubling = assumed_fatigue_doubling_hours

    def segment(a: float, b: float, factor: float) -> float:
        return (lam0 * factor * (doubling / math.log(2.0))
                * (2.0 ** (b / doubling)
                   - 2.0 ** (a / doubling)))

    def row(start: float, length: float,
            multiplier: float) -> dict:
        if not 0.0 <= start < 24.0:
            raise ValueError("shift start must be a clock hour")
        if length <= 0.0 or length > 24.0:
            raise ValueError("shift length must be in (0, 24]")
        if multiplier <= 0.0:
            raise ValueError("night multiplier must be positive")
        points = {0.0, length}
        for boundary in (assumed_night_start_hour,
                         assumed_night_end_hour):
            elapsed = (boundary - start) % 24.0
            while elapsed < length:
                if elapsed > 0.0:
                    points.add(elapsed)
                elapsed += 24.0
        ordered = sorted(points)
        total = 0.0
        night_errors = 0.0
        night_hours = 0.0
        for a, b in zip(ordered, ordered[1:]):
            clock = (start + (a + b) / 2.0) % 24.0
            is_night = (assumed_night_start_hour <= clock
                        < assumed_night_end_hour)
            value = segment(
                a, b, multiplier if is_night else 1.0)
            total += value
            if is_night:
                night_errors += value
                night_hours += b - a
        without_night = segment(0.0, length, 1.0)
        return {
            "night_hours_in_shift": round(night_hours, 6),
            "expected_errors_per_shift": round(total, 6),
            "prob_at_least_one_error_per_shift": round(
                1.0 - math.exp(-total), 6),
            "multiplier_vs_no_night_factor": round(
                total / without_night, 6)
            if without_night > 0.0 else 1.0,
            "share_of_expected_errors_at_night": round(
                night_errors / total, 6) if total > 0.0 else 0.0,
        }

    by_start = {
        f"start_{start:g}_length_{length:g}_hours": row(
            start, length, assumed_night_multiplier)
        for start, length in assumed_shift_starts_and_lengths}
    ref_start, ref_length = assumed_reference_start_and_length
    by_multiplier = {
        f"night_multiplier_{k:g}": row(ref_start, ref_length, k)
        for k in assumed_night_multiplier_options}
    if (assumed_rotation_shift_length_hours <= 0.0
            or 24.0 % assumed_rotation_shift_length_hours != 0.0):
        raise ValueError(
            "rotation shift length must divide 24 hours")
    shifts_per_day = int(
        24.0 / assumed_rotation_shift_length_hours)
    by_offset = {}
    for offset in assumed_rotation_offsets_hours:
        total = sum(
            row((offset + i * assumed_rotation_shift_length_hours)
                % 24.0, assumed_rotation_shift_length_hours,
                assumed_night_multiplier
                )["expected_errors_per_shift"]
            for i in range(shifts_per_day))
        by_offset[f"rotation_offset_{offset:g}_hours"] = {
            "expected_errors_per_covered_day": round(total, 6),
            "prob_at_least_one_error_per_day": round(
                1.0 - math.exp(-total), 6),
        }
    return {"circadian_night": {
        "by_assumed_shift_start_and_length": by_start,
        "reference_shift_by_assumed_night_multiplier":
            by_multiplier,
        "rotation_by_assumed_offset_hours": by_offset}}


def independent_check_sensitivity(
    assumed_error_prob_per_action: float = 0.01,
    assumed_detection_prob: float = 0.9,
    assumed_common_cause_shares: tuple[float, ...] = (
        0.0, 0.05, 0.1, 0.25, 0.5, 0.9),
    assumed_actions_per_year: float = 1000.0,
    assumed_reference_common_cause_share: float = 0.1,
    assumed_checker_counts: tuple[int, ...] = (0, 1, 2, 3),
    assumed_coverage_fractions: tuple[float, ...] = (
        0.5, 0.8, 0.9, 0.99, 1.0),
    assumed_target_escape_fraction: float = 0.1,
    assumed_required_detection_shares: tuple[float, ...] = (
        0.0, 0.05, 0.09, 0.1),
) -> dict[str, object]:
    """A second pair of eyes is only as good as its independence.

    Exact beta-factor arithmetic on assumed premises, not
    a claim about any real operator, procedure or error
    rate. An assumed critical action carries an assumed
    error probability p. An assumed checker catches an
    error with assumed probability d when the check is
    genuinely independent, but an assumed common-cause
    share beta of errors -- same wrong premise, same
    data, same tool, same fatigue -- defeats every
    checker at once, so the escape fraction given an
    error is exactly beta + (1-beta) x (1-d) for one
    checker and beta + (1-beta) x (1-d)^n for n assumed
    checkers: beta is a floor no number of checkers
    crosses. At assumed p = 0.01 and assumed d = 0.9,
    a fully independent check cuts escapes tenfold, to
    0.001 per action, but assumed beta of 0.1 leaves
    0.0019 (about 5.26x, not 10x), assumed beta of 0.5
    leaves 0.0055 (about 1.82x) and assumed beta of 0.9
    leaves 0.0091, barely better than no check at all.
    Over an assumed 1,000 critical actions a year that
    is about 1.0/1.9/5.5 expected escapes against 10
    unchecked. Extra checkers hit the floor fast: at
    assumed beta 0.1, one/two/three assumed checkers
    leave escape fractions of about 0.19/0.109/0.101
    against the 0.10 floor. Coverage is the other
    silent term: even at assumed beta 0, checking only
    an assumed half of actions leaves an escape
    fraction of 0.55, and an assumed 90% coverage
    leaves 0.19 -- the same as full coverage at assumed
    beta 0.1. A tenfold escape target is arithmetically
    impossible once assumed beta reaches 0.1, and below
    it the required assumed detection rises from 0.90
    at beta 0 to about 0.947 at beta 0.05 and about
    0.989 at beta 0.09. No value states any real error
    rate, detection rate or safe procedure.
    """
    p = assumed_error_prob_per_action
    d = assumed_detection_prob
    if not 0.0 <= p <= 1.0:
        raise ValueError("error probability must be in [0, 1]")
    if not 0.0 <= d <= 1.0:
        raise ValueError("detection probability must be in [0, 1]")
    if assumed_actions_per_year < 0.0:
        raise ValueError("actions per year must be non-negative")
    if not 0.0 < assumed_target_escape_fraction <= 1.0:
        raise ValueError("target escape fraction must be in (0, 1]")

    def check_share(beta: float) -> None:
        if not 0.0 <= beta <= 1.0:
            raise ValueError("common-cause share must be in [0, 1]")

    def row(escape_fraction: float) -> dict:
        escape = p * escape_fraction
        return {
            "escape_fraction_given_error": round(
                escape_fraction, 6),
            "escape_prob_per_action": round(escape, 6),
            "reduction_factor_vs_no_check": round(
                1.0 / escape_fraction, 6)
            if escape_fraction > 0.0 else None,
            "expected_escapes_per_year": round(
                assumed_actions_per_year * escape, 6),
            "prob_at_least_one_escape_per_year": round(
                1.0 - (1.0 - escape)
                ** assumed_actions_per_year, 6),
        }

    by_beta = {}
    for beta in assumed_common_cause_shares:
        check_share(beta)
        by_beta[f"common_cause_share_{beta:g}"] = row(
            beta + (1.0 - beta) * (1.0 - d))
    beta_ref = assumed_reference_common_cause_share
    check_share(beta_ref)
    by_checkers = {}
    for n in assumed_checker_counts:
        if n < 0:
            raise ValueError("checker count must be non-negative")
        fraction = (1.0 if n == 0 else
                    beta_ref + (1.0 - beta_ref) * (1.0 - d) ** n)
        by_checkers[f"checkers_{n}"] = row(fraction)
    by_coverage = {}
    for s in assumed_coverage_fractions:
        if not 0.0 <= s <= 1.0:
            raise ValueError("coverage fraction must be in [0, 1]")
        # Coverage isolated at assumed beta 0: unchecked
        # actions escape in full, checked ones at (1-d).
        by_coverage[f"coverage_{s:g}"] = row(
            (1.0 - s) + s * (1.0 - d))
    target = assumed_target_escape_fraction
    required = {}
    for beta in assumed_required_detection_shares:
        check_share(beta)
        feasible = beta < target
        required[f"common_cause_share_{beta:g}"] = {
            "target_feasible": feasible,
            "required_detection_prob": round(
                1.0 - (target - beta) / (1.0 - beta), 6)
            if feasible else None,
        }
    return {"independent_check": {
        "by_assumed_common_cause_share": by_beta,
        "by_assumed_checker_count_at_reference_share":
            by_checkers,
        "by_assumed_coverage_at_zero_common_cause":
            by_coverage,
        "required_detection_for_assumed_target": required}}


def skill_decay_sensitivity(
    assumed_retained_floor: float = 0.5,
    assumed_half_life_months: tuple[float, ...] = (
        3.0, 6.0, 12.0, 24.0),
    assumed_refresher_intervals_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
    assumed_reference_half_life_months: float = 6.0,
    assumed_reference_interval_months: float = 12.0,
    assumed_staggered_team_sizes: tuple[int, ...] = (
        1, 2, 4, 6, 12),
    assumed_worst_case_target: float = 0.9,
    assumed_floor_sensitivity: tuple[float, ...] = (
        0.0, 0.25, 0.5, 0.75),
) -> dict[str, object]:
    """Training is a perishable: readiness decays between drills.

    Exact exponential-decay arithmetic on assumed
    premises, not a claim about any real operator,
    procedure or training programme. Assumed readiness
    just after an assumed refresher is 1 and decays
    toward an assumed retained floor f with an assumed
    half-life H months: R(t) = f + (1-f) x 2^(-t/H).
    A real incident does not schedule itself just after
    a drill, so what matters is the readiness at the
    end of the assumed refresher interval T (the worst
    moment, just before the next drill) and the average
    over the interval, f + (1-f) x H/(T ln 2) x
    (1 - 2^(-T/H)), which is also the expected
    readiness at an incident arriving uniformly in
    time. At assumed f = 0.5 and assumed H = 6 months,
    an assumed annual refresher leaves worst/average
    readiness of about 0.625/0.770, an assumed
    semiannual one about 0.750/0.861, quarterly about
    0.854/0.923 and monthly about 0.945/0.972: the
    certificate says trained, the calendar says how
    much is left. Holding even the worst moment at an
    assumed 0.9 needs an interval of at most about
    0.322 x H -- about 1.93 assumed months at H = 6,
    about 0.97 at H = 3 and only about 7.73 even at
    H = 24 -- so an annual refresher meets an assumed
    0.9 worst-case target under none of these assumed
    half-lives. Staggering is the cheap lever: with an
    assumed team whose drills are evenly staggered,
    the freshest member is never more than T/k months
    from a drill, so an assumed team of 4 on an assumed
    annual cycle keeps a freshest member at worst/
    average about 0.854/0.923 -- the quarterly numbers
    -- without drilling anyone more often, provided
    the freshest member is actually the one called and
    the stagger survives leave and turnover. The floor
    dominates the long run: at assumed H = 6 and
    T = 12, assumed floors of 0/0.25/0.5/0.75 leave
    worst readiness of about 0.250/0.438/0.625/0.813,
    so what a procedure retains without practice --
    checklists, forcing functions, rehearsed defaults
    -- matters as much as the drill calendar. Half-life
    and floor are quantities to measure, by scored
    exercises at varied times since training, never
    constants borrowed from this table. No value
    states any real skill, decay rate or safe interval.
    """
    f = assumed_retained_floor
    if not 0.0 <= f < 1.0:
        raise ValueError("retained floor must be in [0, 1)")
    target = assumed_worst_case_target
    if not 0.0 < target < 1.0:
        raise ValueError("worst-case target must be in (0, 1)")

    def readiness(floor: float, half_life: float,
                  age: float) -> float:
        return floor + (1.0 - floor) * 2.0 ** (-age / half_life)

    def average(floor: float, half_life: float,
                interval: float) -> float:
        return floor + (1.0 - floor) * (
            half_life / (interval * math.log(2.0))) * (
                1.0 - 2.0 ** (-interval / half_life))

    def check_positive(name: str, value: float) -> None:
        if value <= 0.0:
            raise ValueError(f"{name} must be positive")

    by_half_life = {}
    for half_life in assumed_half_life_months:
        check_positive("half-life", half_life)
        rows = {}
        for interval in assumed_refresher_intervals_months:
            check_positive("refresher interval", interval)
            rows[f"interval_months_{interval:g}"] = {
                "worst_readiness": round(
                    readiness(f, half_life, interval), 6),
                "average_readiness": round(
                    average(f, half_life, interval), 6),
            }
        feasible = target > f
        by_half_life[f"half_life_months_{half_life:g}"] = {
            "by_assumed_refresher_interval": rows,
            "max_interval_for_assumed_worst_case_target_months":
                round(half_life * math.log2(
                    (1.0 - f) / (target - f)), 6)
                if feasible else None,
        }
    half_ref = assumed_reference_half_life_months
    interval_ref = assumed_reference_interval_months
    check_positive("reference half-life", half_ref)
    check_positive("reference interval", interval_ref)
    by_team = {}
    for k in assumed_staggered_team_sizes:
        if k < 1:
            raise ValueError("team size must be at least 1")
        freshest_max_age = interval_ref / k
        by_team[f"team_{k}"] = {
            "freshest_max_age_months": round(
                freshest_max_age, 6),
            "freshest_worst_readiness": round(
                readiness(f, half_ref, freshest_max_age), 6),
            "freshest_average_readiness": round(
                average(f, half_ref, freshest_max_age), 6),
        }
    by_floor = {}
    for floor in assumed_floor_sensitivity:
        if not 0.0 <= floor < 1.0:
            raise ValueError("retained floor must be in [0, 1)")
        by_floor[f"floor_{floor:g}"] = {
            "worst_readiness": round(
                readiness(floor, half_ref, interval_ref), 6),
            "average_readiness": round(
                average(floor, half_ref, interval_ref), 6),
        }
    return {"skill_decay": {
        "by_assumed_half_life": by_half_life,
        "by_assumed_staggered_team_size_at_reference": by_team,
        "by_assumed_retained_floor_at_reference": by_floor}}


def version_skew_sensitivity(
    assumed_per_site_update_probabilities: tuple[float, ...] = (
        0.8, 0.9, 0.95, 0.99),
    assumed_fleet_sizes: tuple[int, ...] = (10, 25, 50, 100),
    assumed_reference_fleet_size: int = 25,
    assumed_all_current_target: float = 0.9,
    assumed_retry_probabilities: tuple[float, ...] = (
        0.5, 0.8, 0.9),
    assumed_retry_rounds: tuple[int, ...] = (1, 2, 3, 5, 7, 10),
) -> dict[str, object]:
    """Version skew: 90% updated is almost never all updated.

    Exact binomial/geometric arithmetic on assumed
    premises, not a claim about any real fleet, site or
    update mechanism. If each of N assumed sites is
    independently on the assumed current version with
    assumed probability p after an assumed rollout
    window, the probability that the whole fleet is
    current is p^N and the expected number of stale
    sites is N(1-p). At assumed p = 0.9 that leaves the
    whole fleet current only about 34.9%/7.2%/0.5% of
    the time at assumed N = 10/25/50, with about
    1/2.5/5 stale sites expected: a dashboard reading
    "90% updated" and a fleet that actually runs one
    version are different statements, and the second
    is the one interoperability, correction formats and
    incident diagnosis depend on. Even assumed
    p = 0.99 leaves an assumed fleet of 100 all-current
    only about 36.6% of the time. Holding the whole
    fleet current with assumed probability 0.9 needs
    per-site p of at least about 0.9895/0.9958/0.9979/
    0.9989 at assumed N = 10/25/50/100, so the per-site
    bar rises with fleet size and cannot be set once
    for every scale. Retries converge slowly at the
    tail: with assumed per-round success 0.5 and
    independent rounds, an assumed fleet of 25 is fully
    current after assumed 5/7/10 rounds only about
    45.2%/82.2%/97.6% of the time (expected rounds to
    full convergence about 6.01), while assumed 0.9
    needs about 2.18 expected rounds -- the last site,
    not the average site, sets the convergence clock.
    Mixed versions also meet each other: a random pair
    of sites disagrees with assumed probability
    2p(1-p), about 18.0% at assumed p = 0.9 and about
    9.5% at assumed p = 0.95, so cross-site checks must
    be designed for the mixed state, not the target
    state. Independence is itself an assumption to
    test: a shared cause (one unreachable region, one
    bad package) correlates staleness and makes p^N
    optimistic. Per-site update probability, its
    correlation across sites and rounds to full
    convergence are quantities to measure in every
    rollout, never constants borrowed from this table.
    No value states any real fleet or update rate.
    """
    target = assumed_all_current_target
    if not 0.0 < target < 1.0:
        raise ValueError("all-current target must be in (0, 1)")
    for n in (*assumed_fleet_sizes,
              assumed_reference_fleet_size):
        if n < 1:
            raise ValueError("fleet size must be at least 1")
    for r in assumed_retry_rounds:
        if r < 1:
            raise ValueError("retry rounds must be at least 1")

    def check_p(name: str, value: float) -> None:
        if not 0.0 < value <= 1.0:
            raise ValueError(f"{name} must be in (0, 1]")

    by_p = {}
    for prob in assumed_per_site_update_probabilities:
        check_p("update probability", prob)
        rows = {}
        for n in assumed_fleet_sizes:
            rows[f"fleet_{n}"] = {
                "probability_all_current": round(prob ** n, 6),
                "expected_stale_sites": round(
                    n * (1.0 - prob), 6),
            }
        by_p[f"p_{prob:g}"] = {
            "by_assumed_fleet_size": rows,
            "probability_random_pair_disagrees": round(
                2.0 * prob * (1.0 - prob), 6),
        }
    required = {}
    for n in assumed_fleet_sizes:
        required[f"fleet_{n}"] = round(target ** (1.0 / n), 6)
    n_ref = assumed_reference_fleet_size
    by_retry = {}
    for prob in assumed_retry_probabilities:
        check_p("retry probability", prob)
        rows = {}
        for rounds in assumed_retry_rounds:
            per_site = 1.0 - (1.0 - prob) ** rounds
            rows[f"rounds_{rounds}"] = {
                "per_site_current_probability": round(
                    per_site, 6),
                "probability_all_current": round(
                    per_site ** n_ref, 6),
            }
        expected = sum(
            1.0 - (1.0 - (1.0 - prob) ** r) ** n_ref
            for r in range(0, 1000))
        by_retry[f"p_{prob:g}"] = {
            "by_assumed_retry_rounds": rows,
            "expected_rounds_to_all_current": round(
                expected, 6),
        }
    return {"version_skew": {
        "by_assumed_per_site_update_probability": by_p,
        "required_per_site_probability_for_assumed_"
        "all_current_target": required,
        "retry_convergence_at_reference_fleet": by_retry}}



def canary_rollout_sensitivity(
    assumed_manifestation_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.1, 0.25),
    assumed_canary_sizes: tuple[int, ...] = (1, 3, 5, 10, 25),
    assumed_fleet_size: int = 100,
    assumed_detection_targets: tuple[float, ...] = (0.9, 0.95),
) -> dict[str, object]:
    """Canary rollout: a small first wave only catches loud defects.

    Exact binomial arithmetic on assumed premises, not a
    claim about any real fleet, defect or update
    mechanism. Suppose a defective version is present
    and each assumed canary site independently reveals
    it during the assumed observation window with
    assumed probability q. A canary of n assumed sites
    detects it with probability 1 - (1-q)^n. At assumed
    q = 0.1, canaries of 1/3/5/10/25 assumed sites
    detect only about 10.0%/27.1%/41.0%/65.1%/92.8%:
    the customary handful of first sites is a coin flip
    against a defect that shows at one site in ten,
    and at assumed q = 0.01 even 25 assumed sites
    detect only about 22.2%. Reaching assumed 90%
    detection needs about 230/45/22/9 canary sites at
    assumed q = 0.01/0.05/0.1/0.25 -- more than the
    whole assumed fleet of 100 in the quietest case,
    so no staging of that fleet can promise that
    detection; only a longer window (raising q), a
    louder test, or accepting the escape can. If
    detection stops the rollout and escape exposes the
    rest, expected exposed sites in an assumed fleet
    of 100 are n + (1-q)^n (100-n): at assumed
    q = 0.1, about 61.1 at n = 5, 41.4 at n = 10 and
    30.4 at n = 25, against 100 unstaged, with the
    exposure-minimising canary near 21 assumed sites
    (about 29.6 exposed) -- bigger is not monotone
    better, because every canary site is itself
    exposed. At assumed q = 0.25 the optimum shrinks
    to about 11 assumed sites (about 14.8 exposed),
    while at assumed q = 0.01 it grows to about 44
    and still leaves about 80.0 exposed. A canary
    therefore buys detection only against defects
    loud enough, in the window allowed, at the sites
    chosen; representative site choice, window length
    and the assumed or measured q are part of the
    design, and a silent canary is evidence bounded
    by 1 - (1-q)^n, never proof of a clean version.
    No value states any real defect rate.
    """
    import math
    if assumed_fleet_size < 1:
        raise ValueError("fleet size must be at least 1")
    for n in assumed_canary_sizes:
        if not 1 <= n <= assumed_fleet_size:
            raise ValueError(
                "canary size must be within the fleet")
    for target in assumed_detection_targets:
        if not 0.0 < target < 1.0:
            raise ValueError(
                "detection target must be in (0, 1)")
    by_q = {}
    for q in assumed_manifestation_probabilities:
        if not 0.0 < q < 1.0:
            raise ValueError(
                "manifestation probability must be in (0, 1)")
        rows = {}
        for n in assumed_canary_sizes:
            escape = (1.0 - q) ** n
            rows[f"canary_{n}"] = {
                "probability_detected": round(1.0 - escape, 6),
                "expected_exposed_sites": round(
                    n + escape * (assumed_fleet_size - n), 6),
            }
        required = {}
        for target in assumed_detection_targets:
            required[f"target_{target:g}"] = math.ceil(
                math.log(1.0 - target) / math.log(1.0 - q))
        best_n = min(
            range(assumed_fleet_size + 1),
            key=lambda n: n + (1.0 - q) ** n
            * (assumed_fleet_size - n))
        by_q[f"q_{q:g}"] = {
            "by_assumed_canary_size": rows,
            "required_canary_for_assumed_detection_target":
                required,
            "exposure_minimising_canary_size": best_n,
            "minimum_expected_exposed_sites": round(
                best_n + (1.0 - q) ** best_n
                * (assumed_fleet_size - best_n), 6),
        }
    return {"canary_rollout": {
        "assumed_fleet_size": assumed_fleet_size,
        "by_assumed_manifestation_probability": by_q}}


def rollback_sensitivity(
    assumed_fleet_size: int = 100,
    assumed_rollback_rates_per_hour: tuple[float, ...] = (
        1.0, 5.0, 10.0, 25.0),
    assumed_decision_delays_hours: tuple[float, ...] = (
        0.25, 1.0, 6.0, 24.0),
    assumed_unreachable_fractions: tuple[float, ...] = (
        0.01, 0.05, 0.1, 0.2),
    assumed_horizon_hours: float = 168.0,
) -> dict[str, object]:
    """Rollback: reversing a bad version is a fleet operation.

    Exact arithmetic on assumed premises, not a claim
    about any real fleet or update mechanism. Suppose
    an assumed fleet of N = 100 sites already runs a
    defective version and rollback reverts sites at an
    assumed steady rate r sites per hour, so the exposed
    count falls linearly. Reverting all of them takes
    N/r assumed hours -- 100/20/10/4 at assumed
    r = 1/5/10/25 sites per hour -- and the exposure
    accumulated while reverting is the triangle
    N^2/(2r): about 5,000/1,000/500/200 assumed
    site-hours. Time to 90% reverted is 0.9N/r, so the
    last tenth takes as long as each earlier tenth;
    a report of "rollback started" says nothing about
    when exposure ends. Decision delay before rollback
    starts costs N times the delay in assumed
    site-hours, with the whole fleet exposed: assumed
    delays of 0.25/1/6/24 hours cost about
    25/100/600/2,400 assumed site-hours, so an assumed
    6-hour decision delay (600) outweighs the entire
    revert triangle at assumed r = 10 (500), and
    speeding rollback from assumed r = 10 to 25 then
    cuts total exposure only from about 1,100 to 800
    assumed site-hours -- deciding fast can matter
    more than reverting fast. The unreachable tail
    dominates the long run: if an assumed fraction f
    of sites cannot be reached by the rollback push,
    fN assumed sites stay on the defective version
    indefinitely -- 1/5/10/20 assumed sites at assumed
    f = 0.01/0.05/0.1/0.2 -- and over an assumed
    168-hour horizon that residual alone accrues about
    168/840/1,680/3,360 assumed site-hours, dwarfing
    the reachable triangle (about 490/451/405/320 at
    assumed r = 10). A rollback plan is therefore only
    as good as its decision trigger, its measured
    revert rate and its route to the sites the push
    cannot reach; "we can roll back" without those
    three numbers is a hope, not a control. No value
    states any real rate, delay or fraction.
    """
    if assumed_fleet_size < 1:
        raise ValueError("fleet size must be at least 1")
    if assumed_horizon_hours <= 0:
        raise ValueError("horizon must be positive")
    by_rate = {}
    for r in assumed_rollback_rates_per_hour:
        if r <= 0:
            raise ValueError("rollback rate must be positive")
        by_rate[f"rate_{r:g}"] = {
            "hours_to_revert_all": round(
                assumed_fleet_size / r, 6),
            "hours_to_revert_90_percent": round(
                0.9 * assumed_fleet_size / r, 6),
            "exposure_site_hours_while_reverting": round(
                assumed_fleet_size ** 2 / (2.0 * r), 6),
        }
    by_delay = {}
    for d in assumed_decision_delays_hours:
        if d < 0:
            raise ValueError("decision delay cannot be negative")
        by_delay[f"delay_{d:g}h"] = {
            "exposure_site_hours_before_rollback": round(
                assumed_fleet_size * d, 6),
        }
    by_unreachable = {}
    reference_rate = 10.0
    for f in assumed_unreachable_fractions:
        if not 0.0 <= f < 1.0:
            raise ValueError(
                "unreachable fraction must be in [0, 1)")
        reachable = (1.0 - f) * assumed_fleet_size
        by_unreachable[f"f_{f:g}"] = {
            "residual_exposed_sites": round(
                f * assumed_fleet_size, 6),
            "hours_to_revert_reachable_at_rate_10": round(
                reachable / reference_rate, 6),
            "reachable_exposure_site_hours_at_rate_10":
                round(reachable ** 2
                      / (2.0 * reference_rate), 6),
            "residual_exposure_site_hours_over_horizon":
                round(f * assumed_fleet_size
                      * assumed_horizon_hours, 6),
        }
    return {"rollback": {
        "assumed_fleet_size": assumed_fleet_size,
        "assumed_horizon_hours": assumed_horizon_hours,
        "by_assumed_rollback_rate_per_hour": by_rate,
        "by_assumed_decision_delay": by_delay,
        "by_assumed_unreachable_fraction": by_unreachable}}


def backup_restore_sensitivity(
    assumed_dataset_gb: float = 100.0,
    assumed_restore_rates_mbit_s: tuple[float, ...] = (
        10.0, 50.0, 100.0, 500.0),
    assumed_backup_intervals_hours: tuple[float, ...] = (
        1.0, 6.0, 24.0, 168.0),
    assumed_updates_per_hour: float = 100.0,
    assumed_unusable_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.1, 0.2),
    assumed_common_cause_fraction: float = 0.01,
) -> dict[str, object]:
    """Backup restore: having a backup is not being restored.

    Exact arithmetic on assumed premises, not a claim
    about any real dataset, link or backup system.
    Suppose an assumed dataset of 100 GB must be
    restored over an assumed steady rate. Moving
    800 assumed Gbit takes about 22.22/4.44/2.22/0.44
    assumed hours at assumed 10/50/100/500 Mbit/s,
    and a full assumed verification read at the same
    rate doubles that to about 44.44/8.89/4.44/0.89
    assumed hours -- restoring within an assumed
    1 hour needs about 222 assumed Mbit/s before
    verification, within an assumed 4 hours about
    56. The backup interval bounds data loss the
    other way: with assumed backups every
    1/6/24/168 hours and failure equally likely at
    any point in the interval, the newest backup is
    on average 0.5/3/12/84 assumed hours old and at
    worst a full interval old; at an assumed 100
    updates per hour that is about 50/300/1,200/
    8,400 assumed updates lost on average and
    100/600/2,400/16,800 at worst, so a daily
    assumed backup silently accepts losing up to a
    day of assumed updates. Copies help only while
    they fail independently: at assumed unusable
    probability p per copy, k copies are all
    unusable with probability p^k -- assumed p = 0.1
    reads 10%/1%/0.1% for 1/2/3 assumed copies --
    but an assumed common-cause fraction c = 0.01
    (same assumed procedure, credentials or site)
    floors that at c + (1-c)p^k, about
    10.9%/1.99%/1.099%/1.01% for 1/2/3/4 assumed
    copies, so the fourth assumed copy buys almost
    nothing until the common cause is removed. A
    backup claim is therefore only as good as its
    measured restore time, its interval and a
    restore actually rehearsed; "backups exist"
    without those numbers is a hope, not recovery.
    No value states any real size, rate or
    probability.
    """
    if assumed_dataset_gb <= 0:
        raise ValueError("dataset size must be positive")
    if assumed_updates_per_hour < 0:
        raise ValueError("updates per hour cannot be negative")
    if not 0.0 <= assumed_common_cause_fraction < 1.0:
        raise ValueError(
            "common-cause fraction must be in [0, 1)")
    assumed_mbit = assumed_dataset_gb * 8_000.0
    by_rate = {}
    for r in assumed_restore_rates_mbit_s:
        if r <= 0:
            raise ValueError("restore rate must be positive")
        hours = assumed_mbit / r / 3600.0
        by_rate[f"rate_{r:g}"] = {
            "hours_to_restore": round(hours, 6),
            "hours_to_restore_and_verify": round(
                2.0 * hours, 6),
        }
    by_interval = {}
    for i in assumed_backup_intervals_hours:
        if i <= 0:
            raise ValueError("backup interval must be positive")
        by_interval[f"interval_{i:g}h"] = {
            "expected_backup_age_hours": round(i / 2.0, 6),
            "worst_backup_age_hours": round(i, 6),
            "expected_updates_lost": round(
                assumed_updates_per_hour * i / 2.0, 6),
            "worst_updates_lost": round(
                assumed_updates_per_hour * i, 6),
        }
    by_copies = {}
    for p in assumed_unusable_probabilities:
        if not 0.0 < p < 1.0:
            raise ValueError(
                "unusable probability must be in (0, 1)")
        entry = {}
        for k in (1, 2, 3, 4):
            entry[f"copies_{k}_all_unusable_percent"] = round(
                100.0 * p ** k, 6)
            entry[
                f"copies_{k}_with_common_cause_percent"
            ] = round(
                100.0 * (
                    assumed_common_cause_fraction
                    + (1.0 - assumed_common_cause_fraction)
                    * p ** k), 6)
        by_copies[f"p_{p:g}"] = entry
    return {"backup_restore": {
        "assumed_dataset_gb": assumed_dataset_gb,
        "assumed_updates_per_hour": assumed_updates_per_hour,
        "assumed_common_cause_fraction":
            assumed_common_cause_fraction,
        "by_assumed_restore_rate_mbit_s": by_rate,
        "by_assumed_backup_interval": by_interval,
        "by_assumed_unusable_probability": by_copies}}


def credential_expiry_sensitivity(
    assumed_fleet_size: int = 100,
    assumed_lifetimes_days: tuple[float, ...] = (
        30.0, 90.0, 365.0, 730.0),
    assumed_renewal_capacities_per_day: tuple[float, ...] = (
        1.0, 5.0, 20.0),
    assumed_renewal_success_probabilities: tuple[float, ...] = (
        0.5, 0.8, 0.9, 0.99),
    assumed_renewal_windows_days: tuple[float, ...] = (
        1.0, 3.0, 7.0, 14.0),
    assumed_channel_outage_fraction: float = 0.01,
) -> dict[str, object]:
    """Credential expiry: issued together, expired together.

    Exact arithmetic on assumed premises, not a claim
    about any real credential, site or renewal system.
    Suppose an assumed fleet of 100 sites holds
    credentials of assumed lifetime L days. Keeping
    the fleet credentialed takes 100 x 365 / L assumed
    renewals a year -- about 1,217/406/100/50 at
    assumed L of 30/90/365/730 days -- so shortening
    lifetime multiplies renewal traffic exactly, it
    does not merely add vigilance. Issuance shape
    decides the cliff: credentials issued on one
    assumed day all expire on one assumed day (100
    assumed sites at once), while uniform staggering
    spreads expiry to 100 / L assumed sites a day,
    about 3.33/1.11/0.27/0.14. Renewal capacity then
    sets the minimum lead time: renewing the whole
    assumed fleet takes 100/20/5 assumed days at
    assumed capacities of 1/5/20 renewals a day, so a
    same-day batch renewed at an assumed 5 a day must
    start at least an assumed 20 days before expiry
    or the tail expires in the queue. Retries help
    only inside the window: with assumed success
    probability p per assumed daily attempt and an
    assumed window of W days, a credential is still
    unrenewed at expiry with probability (1-p)^W --
    assumed p = 0.5 reads about 50%/12.5%/0.78%/
    0.0061% at assumed W of 1/3/7/14 days, assumed
    p = 0.9 about 10%/0.1%/0.00001% -- and because
    the assumed fleet is 100, those percents are
    also the expected numbers of assumed sites
    expired. An assumed renewal-channel outage
    fraction c = 0.01 covering the whole window
    floors that at c + (1-c)(1-p)^W, about 1.099%
    already at assumed p = 0.9 and W = 3, so extra
    retries buy almost nothing until the channel
    itself is redundant. Expiry is therefore a
    scheduled fleet operation with a cliff, a queue
    and a channel, not a date in a spreadsheet. No
    value states any real lifetime, capacity or
    probability.
    """
    if assumed_fleet_size <= 0:
        raise ValueError("fleet size must be positive")
    if not 0.0 <= assumed_channel_outage_fraction < 1.0:
        raise ValueError(
            "channel outage fraction must be in [0, 1)")
    by_lifetime = {}
    for lifetime in assumed_lifetimes_days:
        if lifetime <= 0:
            raise ValueError("lifetime must be positive")
        by_lifetime[f"lifetime_{lifetime:g}d"] = {
            "renewals_per_year": round(
                assumed_fleet_size * 365.0 / lifetime, 6),
            "staggered_expiries_per_day": round(
                assumed_fleet_size / lifetime, 6),
            "same_day_batch_expiries": assumed_fleet_size,
        }
    by_capacity = {}
    for capacity in assumed_renewal_capacities_per_day:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        by_capacity[f"capacity_{capacity:g}_per_day"] = {
            "days_to_renew_fleet": round(
                assumed_fleet_size / capacity, 6),
        }
    by_probability = {}
    for p in assumed_renewal_success_probabilities:
        if not 0.0 < p < 1.0:
            raise ValueError(
                "success probability must be in (0, 1)")
        entry = {}
        for window in assumed_renewal_windows_days:
            if window <= 0:
                raise ValueError("window must be positive")
            failure = (1.0 - p) ** window
            entry[f"window_{window:g}d"] = {
                "unrenewed_at_expiry_percent": round(
                    100.0 * failure, 6),
                "expected_sites_expired": round(
                    assumed_fleet_size * failure, 6),
                "with_channel_outage_percent": round(
                    100.0 * (
                        assumed_channel_outage_fraction
                        + (1.0
                           - assumed_channel_outage_fraction)
                        * failure), 6),
            }
        by_probability[f"p_{p:g}"] = entry
    return {"credential_expiry": {
        "assumed_fleet_size": assumed_fleet_size,
        "assumed_channel_outage_fraction":
            assumed_channel_outage_fraction,
        "by_assumed_lifetime": by_lifetime,
        "by_assumed_renewal_capacity": by_capacity,
        "by_assumed_renewal_success_probability":
            by_probability}}


def revocation_propagation_sensitivity(
    assumed_fleet_size: int = 100,
    assumed_poll_intervals_hours: tuple[float, ...] = (
        1.0, 6.0, 24.0, 168.0),
    assumed_unreachable_fractions: tuple[float, ...] = (
        0.01, 0.05, 0.10, 0.20),
    assumed_revocation_list_entries: tuple[int, ...] = (
        100, 1000, 10000, 100000),
    assumed_bytes_per_entry: float = 32.0,
    assumed_link_kbit_per_second: float = 10.0,
    assumed_credential_lifetimes_days: tuple[float, ...] = (
        1.0, 7.0, 30.0, 90.0),
) -> dict[str, object]:
    """Revocation propagation: revoked is not yet distrusted.

    Exact arithmetic on assumed premises, not a claim
    about any real credential, site or distribution
    channel. Expiry bounds a credential that nobody
    renews; revocation must instead reach every site
    that still trusts a compromised one, and until it
    arrives the revoked credential works. If sites
    poll for revocations every assumed T hours and a
    revocation is equally likely at any point in the
    interval, the mean delay is T/2 and the worst case
    is T: assumed intervals of 1/6/24/168 hours mean
    about 0.5/3/12/84 assumed hours on average and
    1/6/24/168 at worst, so a weekly assumed poll
    accepts up to an assumed week of trust in a
    credential already known to be bad. Sites that
    never receive the update are worse than slow: at
    assumed unreachable fraction f in an assumed fleet
    of 100, an expected 100f assumed sites keep
    trusting -- 1/5/10/20 at assumed f of
    0.01/0.05/0.10/0.20 -- and at least one does with
    probability 1-(1-f)^100, about 63.4%/99.4%/
    99.997%/about 100%, so even an assumed 1%
    unreachable fraction usually leaves a trusting
    site somewhere. The list itself is not free: at an
    assumed 32 bytes per entry, assumed lists of
    100/1,000/10,000/100,000 entries are about
    3.2/32/320/3,200 assumed kB, taking about
    2.56/25.6/256/2,560 assumed seconds over an
    assumed 10 kbit/s link -- a full-list download on
    a slow assumed link can rival the poll interval,
    which is why deltas, not whole lists, are the
    unit to budget. Short lifetimes cap what
    revocation misses: worst-case exposure is
    min(poll interval, remaining lifetime), so against
    an assumed weekly poll an assumed 1-day lifetime
    caps exposure at 24 assumed hours while assumed
    7/30/90-day lifetimes leave the full 168 assumed
    hours -- expiry and revocation are complements,
    neither replaces the other. No value states any
    real interval, fraction, size or lifetime.
    """
    if assumed_fleet_size <= 0:
        raise ValueError("fleet size must be positive")
    if assumed_bytes_per_entry <= 0:
        raise ValueError("bytes per entry must be positive")
    if assumed_link_kbit_per_second <= 0:
        raise ValueError("link rate must be positive")
    by_poll = {}
    for interval in assumed_poll_intervals_hours:
        if interval <= 0:
            raise ValueError("poll interval must be positive")
        by_poll[f"poll_{interval:g}h"] = {
            "mean_delay_hours": round(interval / 2.0, 6),
            "worst_delay_hours": round(interval, 6),
        }
    by_unreachable = {}
    for fraction in assumed_unreachable_fractions:
        if not 0.0 <= fraction < 1.0:
            raise ValueError(
                "unreachable fraction must be in [0, 1)")
        by_unreachable[f"f_{fraction:g}"] = {
            "expected_sites_still_trusting": round(
                assumed_fleet_size * fraction, 6),
            "at_least_one_trusting_percent": round(
                100.0 * (1.0 - (1.0 - fraction)
                         ** assumed_fleet_size), 6),
        }
    by_list = {}
    for entries in assumed_revocation_list_entries:
        if entries <= 0:
            raise ValueError("entries must be positive")
        size_bytes = entries * assumed_bytes_per_entry
        by_list[f"entries_{entries:g}"] = {
            "size_kilobytes": round(size_bytes / 1000.0, 6),
            "download_seconds": round(
                size_bytes * 8.0
                / (assumed_link_kbit_per_second * 1000.0), 6),
        }
    weekly_poll = max(assumed_poll_intervals_hours)
    by_lifetime = {}
    for lifetime in assumed_credential_lifetimes_days:
        if lifetime <= 0:
            raise ValueError("lifetime must be positive")
        by_lifetime[f"lifetime_{lifetime:g}d"] = {
            "worst_exposure_vs_slowest_poll_hours": round(
                min(weekly_poll, lifetime * 24.0), 6),
        }
    return {"revocation_propagation": {
        "assumed_fleet_size": assumed_fleet_size,
        "assumed_bytes_per_entry": assumed_bytes_per_entry,
        "assumed_link_kbit_per_second":
            assumed_link_kbit_per_second,
        "by_assumed_poll_interval": by_poll,
        "by_assumed_unreachable_fraction": by_unreachable,
        "by_assumed_revocation_list_size": by_list,
        "by_assumed_credential_lifetime": by_lifetime}}



def shared_key_blast_radius_sensitivity(
    assumed_fleet_size: int = 100,
    assumed_group_sizes: tuple[int, ...] = (1, 5, 10, 25, 100),
    assumed_compromise_probability_per_site_year: float = 0.01,
    assumed_compromise_probabilities: tuple[float, ...] = (
        0.001, 0.01, 0.05),
    assumed_reference_group_size: int = 10,
    assumed_rekey_capacity_sites_per_day: float = 5.0,
) -> dict[str, object]:
    """Shared-key blast radius: one site, whole group.

    Exact arithmetic on assumed premises, not a claim
    about any real key, site or compromise rate.
    Expiry and revocation bound a credential in time;
    sharing decides how much of the fleet one
    compromise reaches in space. If an assumed group
    of g sites shares one key and each site is
    compromised independently with assumed probability
    p per assumed year, a site is exposed whenever
    any member of its group is, with probability
    1-(1-p)^g, so an assumed fleet of 100 at assumed
    p = 0.01 expects about 1.0/4.90/9.56/22.22/63.40
    exposed sites for assumed group sizes of
    1/5/10/25/100 -- sharing multiplies the expected
    damage of the same compromise rate, and the
    conditional blast of one incident is the whole
    group. Grouping does not change the chance that
    something happens: at least one site is
    compromised with probability 1-(1-p)^100, about
    63.4% at assumed p = 0.01, whatever the group
    size; it only decides whether that event costs
    one site or the fleet. The rate matters as much
    as the grouping: at an assumed group of 10,
    assumed p of 0.001/0.01/0.05 expects about
    1.00/9.56/40.13 exposed sites. Recovery is work,
    not a switch: rekeying the group at an assumed
    capacity of 5 sites per day takes about
    0.2/1/2/5/20 assumed days for the same group
    sizes, during which the old key must be treated
    as hostile. No value states any real group size,
    compromise probability or rekey capacity.
    """
    if assumed_fleet_size <= 0:
        raise ValueError("fleet size must be positive")
    p = assumed_compromise_probability_per_site_year
    if not 0.0 <= p < 1.0:
        raise ValueError(
            "compromise probability must be in [0, 1)")
    if assumed_rekey_capacity_sites_per_day <= 0:
        raise ValueError("rekey capacity must be positive")
    by_group = {}
    for group in assumed_group_sizes:
        if group <= 0 or group > assumed_fleet_size:
            raise ValueError(
                "group size must be in [1, fleet size]")
        by_group[f"group_{group:g}"] = {
            "expected_sites_exposed": round(
                assumed_fleet_size
                * (1.0 - (1.0 - p) ** group), 6),
            "conditional_blast_sites": group,
            "rekey_days": round(
                group
                / assumed_rekey_capacity_sites_per_day, 6),
        }
    if (assumed_reference_group_size <= 0
            or assumed_reference_group_size
            > assumed_fleet_size):
        raise ValueError(
            "reference group size must be in [1, fleet]")
    by_probability = {}
    for prob in assumed_compromise_probabilities:
        if not 0.0 <= prob < 1.0:
            raise ValueError(
                "compromise probability must be in [0, 1)")
        by_probability[f"p_{prob:g}"] = {
            "expected_sites_exposed_reference_group":
                round(assumed_fleet_size * (
                    1.0 - (1.0 - prob)
                    ** assumed_reference_group_size), 6),
            "at_least_one_compromised_percent": round(
                100.0 * (1.0 - (1.0 - prob)
                         ** assumed_fleet_size), 6),
        }
    return {"shared_key_blast_radius": {
        "assumed_fleet_size": assumed_fleet_size,
        "assumed_compromise_probability_per_site_year": p,
        "assumed_reference_group_size":
            assumed_reference_group_size,
        "assumed_rekey_capacity_sites_per_day":
            assumed_rekey_capacity_sites_per_day,
        "at_least_one_compromised_percent": round(
            100.0 * (1.0 - (1.0 - p)
                     ** assumed_fleet_size), 6),
        "by_assumed_group_size": by_group,
        "by_assumed_compromise_probability":
            by_probability}}


def audit_log_anchor_window_sensitivity(
    assumed_records_per_day: float = 10000.0,
    assumed_anchor_intervals_hours: tuple[float, ...] = (
        1.0, 6.0, 24.0, 168.0),
    assumed_missed_anchor_probabilities: tuple[float, ...] = (
        0.0, 0.01, 0.1, 0.5),
    assumed_reference_interval_hours: float = 24.0,
    assumed_witness_counts: tuple[int, ...] = (1, 2, 3, 5),
    assumed_witness_failure_probability: float = 0.1,
    assumed_verification_interval_hours: float = 24.0,
) -> dict[str, object]:
    """Audit-log anchoring: a hash chain alone proves little.

    Exact arithmetic on assumed premises, not a claim
    about any real log, record rate or witness. A
    hash-chained log held only by its operator can be
    rewritten whole, chain and all; it becomes
    tamper-evident only when its head is anchored
    outside the operator's control, so everything
    since the last anchor is the rewritable window.
    At an assumed 10,000 records per day, assumed
    anchor intervals of 1/6/24/168 hours leave at
    most about 417/2,500/10,000/70,000 records
    rewritable, half that in expectation if the
    tampering lands uniformly in the interval.
    Anchoring is not detection: with verification
    every assumed 24 hours, expected time from
    tampering to detection is about 12.5/15/24/96
    assumed hours for the same intervals, and the
    worst case adds a full verification interval.
    Missed anchors stretch the window geometrically:
    at an assumed reference interval of 24 hours,
    assumed miss probabilities of 0/0.01/0.1/0.5
    give expected gaps between successful anchors
    of about 24/24.24/26.67/48 assumed hours, and a
    gap of at least three intervals with probability
    q^2, about 0/0.01/1/25 percent. Independent
    witnesses are what make an anchor hard to erase:
    if each assumed witness independently fails to
    retain the original with assumed probability
    0.1, at least one of an assumed 1/2/3/5
    witnesses retains it with probability about
    90/99/99.9/99.999 percent -- but witnesses under
    the same control are one witness. No value
    states any real record rate, anchor interval,
    miss probability or witness reliability.
    """
    if assumed_records_per_day <= 0:
        raise ValueError("records per day must be positive")
    if assumed_reference_interval_hours <= 0:
        raise ValueError("reference interval must be positive")
    if assumed_verification_interval_hours <= 0:
        raise ValueError(
            "verification interval must be positive")
    r = assumed_witness_failure_probability
    if not 0.0 <= r < 1.0:
        raise ValueError(
            "witness failure probability must be in [0, 1)")
    by_interval = {}
    for hours in assumed_anchor_intervals_hours:
        if hours <= 0:
            raise ValueError("anchor interval must be positive")
        max_records = assumed_records_per_day * hours / 24.0
        by_interval[f"interval_{hours:g}h"] = {
            "max_records_rewritable": round(max_records, 6),
            "expected_records_rewritable": round(
                max_records / 2.0, 6),
            "expected_hours_to_detection": round(
                hours / 2.0
                + assumed_verification_interval_hours / 2.0, 6),
            "max_hours_to_detection": round(
                hours + assumed_verification_interval_hours, 6),
        }
    by_missed = {}
    for q in assumed_missed_anchor_probabilities:
        if not 0.0 <= q < 1.0:
            raise ValueError(
                "missed-anchor probability must be in [0, 1)")
        expected_gap = assumed_reference_interval_hours / (1.0 - q)
        by_missed[f"q_{q:g}"] = {
            "expected_hours_between_successful_anchors": round(
                expected_gap, 6),
            "expected_max_records_rewritable": round(
                assumed_records_per_day * expected_gap / 24.0, 6),
            "gap_at_least_two_intervals_percent": round(
                100.0 * q, 6),
            "gap_at_least_three_intervals_percent": round(
                100.0 * q ** 2, 6),
        }
    by_witness = {}
    for count in assumed_witness_counts:
        if count <= 0:
            raise ValueError("witness count must be positive")
        by_witness[f"witnesses_{count:g}"] = {
            "at_least_one_retains_original_percent": round(
                100.0 * (1.0 - r ** count), 6),
            "all_witnesses_fail_percent": round(
                100.0 * r ** count, 6),
        }
    return {"audit_log_anchor_window": {
        "assumed_records_per_day": assumed_records_per_day,
        "assumed_reference_interval_hours":
            assumed_reference_interval_hours,
        "assumed_witness_failure_probability": r,
        "assumed_verification_interval_hours":
            assumed_verification_interval_hours,
        "by_assumed_anchor_interval_hours": by_interval,
        "by_assumed_missed_anchor_probability": by_missed,
        "by_assumed_witness_count": by_witness}}


def quorum_threshold_sensitivity(
    assumed_holder_counts: tuple[int, ...] = (3, 5, 7),
    assumed_holder_availability: float = 0.9,
    assumed_holder_compromise_probability: float = 0.05,
    assumed_response_mean_hours: float = 1.0,
    assumed_common_cause_compromise: float = 0.01,
    assumed_common_outage: float = 0.01,
) -> dict[str, object]:
    """Threshold quorum: safety and availability trade off.

    Exact binomial arithmetic on assumed premises, not
    a claim about any real holder, ceremony or key.
    Splitting authority m-of-n means an attacker must
    compromise m holders, but legitimate action also
    needs m holders reachable: raising m buys safety
    with availability, exactly. At assumed holder
    availability 0.9 and assumed compromise probability
    0.05 each, an assumed 3-of-5 quorum is available
    about 99.144 percent of the time and reached by an
    attacker about 0.116 percent, while assumed 5-of-5
    drops availability to about 59.049 percent for
    about 0.00003 percent attacker reach and assumed
    2-of-5 keeps about 99.954 percent availability at
    about 2.259 percent reach. More holders at the same
    fraction help both sides: assumed 4-of-7 reads
    about 99.727 percent available and about 0.019
    percent reached. Assembly also takes time: with
    assumed exponential responses of mean 1 hour, the
    expected wait for the m-th of n holders is the sum
    of 1/(n-i), about 0.45/0.78/1.28/2.28 assumed hours
    for assumed 2/3/4/5-of-5. Independence is the load-
    bearing premise: an assumed common-cause compromise
    of 0.01 floors attacker reach near 1 percent
    whatever m is, and an assumed common outage of
    0.01 caps availability near 99 percent. No value
    states any real availability or compromise rate.
    """
    from math import comb

    def tail(n: int, m: int, prob: float) -> float:
        return sum(
            comb(n, k) * prob ** k * (1.0 - prob) ** (n - k)
            for k in range(m, n + 1))

    a = assumed_holder_availability
    if not 0.0 < a <= 1.0:
        raise ValueError("availability must be in (0, 1]")
    p = assumed_holder_compromise_probability
    if not 0.0 <= p < 1.0:
        raise ValueError("compromise probability must be in [0, 1)")
    if assumed_response_mean_hours <= 0:
        raise ValueError("response mean must be positive")
    for c in (assumed_common_cause_compromise,
              assumed_common_outage):
        if not 0.0 <= c < 1.0:
            raise ValueError(
                "common-cause probability must be in [0, 1)")
    by_quorum = {}
    for n in assumed_holder_counts:
        if n <= 0:
            raise ValueError("holder count must be positive")
        for m in range(1, n + 1):
            by_quorum[f"{m}_of_{n}"] = {
                "quorum_available_percent": round(
                    100.0 * tail(n, m, a), 6),
                "attacker_reaches_quorum_percent": round(
                    100.0 * tail(n, m, p), 6),
                "expected_hours_to_assemble": round(
                    assumed_response_mean_hours * sum(
                        1.0 / (n - i) for i in range(m)), 6),
            }
    ref_avail = tail(5, 3, a)
    ref_comp = tail(5, 3, p)
    return {"quorum_threshold": {
        "assumed_holder_availability": a,
        "assumed_holder_compromise_probability": p,
        "assumed_response_mean_hours":
            assumed_response_mean_hours,
        "by_assumed_quorum": by_quorum,
        "reference_3_of_5_with_common_cause": {
            "available_percent_capped_by_common_outage":
                round(100.0 * (1.0 - assumed_common_outage)
                      * ref_avail, 6),
            "attacker_percent_floored_by_common_cause":
                round(100.0 * (assumed_common_cause_compromise
                      + (1.0 - assumed_common_cause_compromise)
                      * ref_comp), 6),
        }}}



def delayed_action_timelock_sensitivity(
    assumed_delays_hours: tuple[float, ...] = (
        0.0, 1.0, 4.0, 12.0, 24.0, 72.0),
    assumed_detection_mean_hours: float = 2.0,
    assumed_veto_success_given_detection: float = 0.9,
    assumed_emergency_deadline_mean_hours: float = 6.0,
) -> dict[str, object]:
    """Delayed action: a time-lock buys a veto window.

    Exact exponential arithmetic on assumed premises,
    not a claim about any real operation, alert or
    authority. A sensitive action (changing signing
    keys, assistance-data configuration, authority
    itself) that only takes effect after an assumed
    delay D gives defenders D hours to notice and
    veto it, but legitimate emergency action pays the
    same D. With assumed exponential detection of mean
    2 hours, detection before the delay expires is
    1-exp(-D/2): about 39.347/86.466/99.752 percent at
    assumed delays of 1/4/12 hours, so 90 percent
    detection needs about 4.605 assumed hours and 99
    percent about 9.210. Detection is not blocking:
    at assumed veto success 0.9 given detection, the
    blocked share caps at 90 percent however long the
    delay, about 77.820 percent at an assumed 4 hours
    and about 89.777 at 12, leaving a floor near 10
    percent that no delay removes. The legitimate
    side pays in deadlines: with an assumed
    exponential emergency deadline of mean 6 hours,
    the chance the deadline still allows an assumed
    delay is exp(-D/6), about 84.648/51.342/13.534/
    1.832 percent at assumed 1/4/12/24 hours -- a
    day-long lock is a near-certain miss for that
    emergency class, so classes need different delays
    or a separately governed break-glass path.
    Detection speed dominates delay length: at an
    assumed 24-hour delay, assumed detection means of
    0.5/2/8/24 hours block about 90/90/85.519/56.891
    percent. Serialisation is load-bearing: if only
    one sensitive action can be pending at a time, an
    attacker retrying after each veto faces expected
    calendar time D/(1-blocked), about 18.034 assumed
    hours at an assumed 4-hour delay and about
    239.987 at 24; parallel pending actions defeat
    that multiplication. A silent delay buys nothing:
    the pending action must be visible, alerted and
    vetoable, or the lock is only latency. No value
    states any real detection, veto or deadline rate.
    """
    from math import exp, log

    tau = assumed_detection_mean_hours
    if tau <= 0:
        raise ValueError("detection mean must be positive")
    veto = assumed_veto_success_given_detection
    if not 0.0 <= veto <= 1.0:
        raise ValueError("veto success must be in [0, 1]")
    deadline = assumed_emergency_deadline_mean_hours
    if deadline <= 0:
        raise ValueError("deadline mean must be positive")
    by_delay = {}
    for delay in assumed_delays_hours:
        if delay < 0:
            raise ValueError("delay must not be negative")
        detected = 1.0 - exp(-delay / tau)
        blocked = veto * detected
        by_delay[f"{delay:g}_h"] = {
            "detected_before_effect_percent": round(
                100.0 * detected, 6),
            "blocked_percent": round(100.0 * blocked, 6),
            "attacker_succeeds_percent": round(
                100.0 * (1.0 - blocked), 6),
            "emergency_still_in_time_percent": round(
                100.0 * exp(-delay / deadline), 6),
            "expected_serial_attacker_calendar_hours":
                round(delay / (1.0 - blocked), 6)
                if blocked < 1.0 else None,
        }
    by_detection_mean = {}
    for mean in (0.5, 2.0, 8.0, 24.0):
        by_detection_mean[f"{mean:g}_h"] = round(
            100.0 * veto * (1.0 - exp(-24.0 / mean)), 6)
    by_deadline_mean = {}
    for mean in (1.0, 6.0, 24.0, 72.0):
        by_deadline_mean[f"{mean:g}_h"] = round(
            100.0 * exp(-24.0 / mean), 6)
    return {"delayed_action_timelock": {
        "assumed_detection_mean_hours": tau,
        "assumed_veto_success_given_detection": veto,
        "assumed_emergency_deadline_mean_hours": deadline,
        "by_assumed_delay": by_delay,
        "delay_hours_for_90_percent_detection": round(
            -tau * log(0.1), 6),
        "delay_hours_for_99_percent_detection": round(
            -tau * log(0.01), 6),
        "blocked_percent_at_assumed_24h_by_detection_mean":
            by_detection_mean,
        "emergency_in_time_percent_at_assumed_24h_by_"
        "deadline_mean": by_deadline_mean,
    }}


def break_glass_exception_sensitivity(
    assumed_bypass_invocation_probabilities: tuple[
        float, ...] = (0.0, 0.01, 0.05, 0.10, 0.25, 0.50, 1.0),
    assumed_timelock_blocked_share: float = 0.9,
    assumed_review_detection_share: float = 0.95,
    assumed_reversal_given_detection: float = 0.8,
    assumed_bypass_availability: float = 0.99,
    assumed_timelock_emergency_in_time_share: float = 0.01831564,
    assumed_misuse_hazard_per_hour: float = 0.01,
    assumed_fleet_sites: float = 100.0,
    assumed_review_and_reversal_hours: float = 4.0,
) -> dict[str, object]:
    """Break-glass exception: the emergency path is
    also the attack path.

    Exact arithmetic on assumed premises, not a claim
    about any real operation, authority or incident.
    A time-lock blocks an assumed 90 percent of
    sensitive-action attacks, but an emergency bypass
    that skips the delay is available to whoever can
    invoke it: if an attacker can invoke it with
    assumed probability p, attacker success is
    p + (1-p)*0.10, about 10/10.9/14.5/19/32.5/55/
    100 percent at assumed p of 0/0.01/0.05/0.10/
    0.25/0.50/1 -- an assumed 11.1 percent invocation
    chance already doubles success, and a bypass the
    attacker can always invoke deletes the time-lock
    entirely. Post-hoc review rescues the design:
    with assumed review detection 0.95 and assumed
    reversal 0.8 given detection (76 percent
    overall), residual success is p*0.24 + (1-p)*
    0.10, about 10.14/10.7/11.4/13.5/17/24 percent
    at the same assumed p from 0.01 up, and doubling
    then needs assumed invocation near 71.4 percent
    -- but reversal only helps for reversible
    actions, and damage before reversal is not
    reversed. The legitimate side is why the path
    exists: against an assumed time-lock emergency
    in-time share of about 1.832 percent, assumed
    bypass availability 0.99 lifts in-time share to
    about 50.416/89.283/98.028 percent when
    legitimate invocation succeeds with assumed
    probability 0.5/0.9/0.99. Grant expiry bounds
    misuse: at an assumed misuse hazard of 0.01 per
    hour, a grant valid for an assumed 1/4/12/24/72
    hours is misused with probability about 0.995/
    3.921/11.308/21.337/51.325 percent -- a standing
    grant is a standing bypass. Scope bounds damage:
    assumed fleet 100 sites and assumed review plus
    reversal 4 hours give exposure about 400/100/40/
    4 site-hours at assumed scope shares 1/0.25/
    0.10/0.01. Normalisation is the slow failure:
    routing an assumed 1/5/10/25/50 percent of an
    assumed 100 sensitive actions a year through
    break-glass loads review with about 1/5/10/25/50
    reviews a year; past review capacity the
    exception becomes the unreviewed normal path.
    No value states any real invocation, detection,
    reversal or misuse rate.
    """
    from math import exp
    blocked = assumed_timelock_blocked_share
    if not 0.0 <= blocked <= 1.0:
        raise ValueError("blocked share must be in [0, 1]")
    for name, value in (
            ("review detection", assumed_review_detection_share),
            ("reversal", assumed_reversal_given_detection),
            ("bypass availability", assumed_bypass_availability),
            ("timelock in-time",
             assumed_timelock_emergency_in_time_share)):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} share must be in [0, 1]")
    if assumed_misuse_hazard_per_hour < 0:
        raise ValueError("misuse hazard must not be negative")
    if assumed_fleet_sites <= 0:
        raise ValueError("fleet sites must be positive")
    if assumed_review_and_reversal_hours < 0:
        raise ValueError("review hours must not be negative")
    reversal = (assumed_review_detection_share
                * assumed_reversal_given_detection)
    floor = 1.0 - blocked
    by_invocation = {}
    for p in assumed_bypass_invocation_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError(
                "invocation probability must be in [0, 1]")
        by_invocation[f"{p:g}"] = {
            "attacker_success_without_reversal_percent":
                round(100.0 * (p + (1.0 - p) * floor), 6),
            "attacker_success_with_reversal_percent":
                round(100.0 * (p * (1.0 - reversal)
                               + (1.0 - p) * floor), 6),
        }
    by_legitimate = {}
    for q in (0.0, 0.5, 0.9, 0.99, 1.0):
        by_legitimate[f"{q:g}"] = round(100.0 * (
            q * assumed_bypass_availability
            + (1.0 - q)
            * assumed_timelock_emergency_in_time_share), 6)
    by_grant_window = {}
    for hours in (1.0, 4.0, 12.0, 24.0, 72.0):
        by_grant_window[f"{hours:g}_h"] = round(100.0 * (
            1.0 - exp(-assumed_misuse_hazard_per_hour
                      * hours)), 6)
    by_scope = {}
    for scope in (1.0, 0.25, 0.10, 0.01):
        by_scope[f"{scope:g}"] = round(
            assumed_fleet_sites * scope
            * assumed_review_and_reversal_hours, 6)
    by_routing = {}
    for share in (0.01, 0.05, 0.10, 0.25, 0.50):
        by_routing[f"{share:g}"] = round(100.0 * share, 6)
    return {"break_glass_exception": {
        "assumed_timelock_blocked_share": blocked,
        "assumed_overall_reversal_share": round(reversal, 6),
        "by_assumed_attacker_invocation_probability":
            by_invocation,
        "invocation_probability_doubling_success_"
        "without_reversal": round(
            floor / (1.0 - floor), 6) if floor < 1.0 else None,
        "invocation_probability_doubling_success_"
        "with_reversal": round(
            floor / ((1.0 - reversal) - floor), 6)
            if (1.0 - reversal) > floor else None,
        "emergency_in_time_percent_by_assumed_"
        "legitimate_invocation": by_legitimate,
        "misuse_percent_by_assumed_grant_window":
            by_grant_window,
        "exposure_site_hours_by_assumed_scope_share":
            by_scope,
        "reviews_per_year_by_assumed_routing_share_"
        "of_100_actions": by_routing,
    }}

def audit_sampling_sensitivity(
    assumed_population: int = 1000,
    assumed_defective_counts: tuple[int, ...] = (1, 5, 10, 50, 100),
    assumed_sample_sizes: tuple[int, ...] = (10, 30, 60, 100, 300),
    assumed_detection_target: float = 0.95,
) -> dict[str, object]:
    """Audit sampling: a clean sample bounds, never proves.

    Exact hypergeometric arithmetic on assumed premises,
    not a claim about any real records, sites or defect
    rate. Sampling n of an assumed population of 1,000
    records containing K defective ones finds at least
    one with probability 1 - C(1000-K, n)/C(1000, n).
    Rare defects hide: at assumed K = 10 (1 percent),
    assumed samples of 10/30/60/100/300 detect about
    9.603/26.361/46.294/65.307/97.230 percent, so the
    common assumed sample of 30 misses a 1 percent
    defect rate about three times in four; at assumed
    K = 1 detection is exactly the sampled share, so
    95 percent detection of a single defect means
    auditing 950 of 1,000 -- sampling cannot find the
    one bad record. At assumed K = 50 (5 percent) the
    same samples detect about 40.269/79.032/95.819/
    99.552/~100 percent, and at assumed K = 100 about
    65.307/95.965/99.854/~100/~100: sampling is a tool
    against common defects, not rare ones. Inverting
    (binomial form), 95 percent detection needs an
    assumed sample near 2,995/598/299/59/29 at assumed
    defect rates of 0.1/0.5/1/5/10 percent. Finding
    zero is a bound, not a clean bill: zero in an
    assumed sample of 30/60/100/300 still allows a
    defect rate up to about 9.503/4.870/2.951/0.994
    percent at 95 percent confidence. Predictability
    deletes the arithmetic: a sample the audited side
    can foresee or influence can be cleaned in advance,
    so detection falls toward zero whatever n is; the
    draw must be random, secret until drawn, and from
    a frame the audited side cannot edit. No value
    states any real defect rate or audit result.
    """
    from math import comb, log, ceil
    n_pop = assumed_population
    if n_pop <= 0:
        raise ValueError("population must be positive")
    if not 0.0 < assumed_detection_target < 1.0:
        raise ValueError("detection target must be in (0, 1)")
    for k in assumed_defective_counts:
        if not 0 <= k <= n_pop:
            raise ValueError(
                "defective count must be in [0, population]")
    for n in assumed_sample_sizes:
        if not 0 <= n <= n_pop:
            raise ValueError(
                "sample size must be in [0, population]")

    def detection(k: int, n: int) -> float:
        if k == 0 or n == 0:
            return 0.0
        if n > n_pop - k:
            return 1.0
        return 1.0 - comb(n_pop - k, n) / comb(n_pop, n)

    by_defective = {}
    for k in assumed_defective_counts:
        by_defective[f"{k}"] = {
            f"sample_{n}": round(100.0 * detection(k, n), 6)
            for n in assumed_sample_sizes}
    required = {}
    for rate in (0.001, 0.005, 0.01, 0.05, 0.10):
        required[f"{rate:g}"] = ceil(
            log(1.0 - assumed_detection_target)
            / log(1.0 - rate))
    zero_bound = {}
    for n in (30, 60, 100, 300, 1000):
        zero_bound[f"sample_{n}"] = round(100.0 * (
            1.0 - (1.0 - assumed_detection_target)
            ** (1.0 / n)), 6)
    return {"audit_sampling": {
        "assumed_population": n_pop,
        "detection_percent_by_assumed_defective_count":
            by_defective,
        "sample_for_95_percent_detection_by_assumed_"
        "defect_rate_binomial": required,
        "zero_found_95_percent_upper_rate_percent":
            zero_bound,
        "single_defect_sample_for_95_percent_detection":
            ceil(assumed_detection_target * n_pop),
    }}

def segregation_of_duties_sensitivity(
    assumed_team_sizes: tuple[int, ...] = (2, 3, 5, 10, 20, 50),
    assumed_dishonest_rates: tuple[float, ...] = (
        0.005, 0.01, 0.02, 0.05),
    assumed_action_counts: tuple[int, ...] = (10, 50, 100),
    assumed_unavailable_rate: float = 0.20,
) -> dict[str, object]:
    """Segregation of duties: maker-checker is a team-size claim.

    Exact arithmetic on assumed premises, not a claim
    about any real team or dishonesty rate. If maker
    and checker were drawn independently from an
    assumed team of N, they coincide with probability
    1/N -- about 50/33.333/20/10/5/2 percent at
    assumed N = 2/3/5/10/20/50 -- so a rule written
    on paper but not enforced by the system fails at
    that rate whenever assignment is careless, and a
    checker the maker can choose is self-approval by
    proxy at 100 percent. Enforced distinctness moves
    the risk to collusion: the assumed team holds
    C(N, 2) pairs, 1/3/10/45/190/1,225 at the same
    sizes, and if each member were independently
    dishonest at assumed rate p, the chance the team
    contains at least two is 1 - (1-p)^N - Np(1-p)^(N-1):
    at assumed p = 1 percent about 0.010/0.030/0.098/
    0.427/1.686/8.944 percent, at assumed p = 5
    percent about 0.250/0.725/2.259/8.614/26.416/
    72.057 percent -- the larger team that dilutes
    self-approval also assembles a colluding pair
    more surely. Random checker assignment among the
    other N-1 members gives a specific colluding
    partner probability 1/(N-1) per action and an
    expected wait of N-1 actions, so over an assumed
    50 actions the pair meets with probability about
    100/93.302 percent at assumed N = 5/20 and about
    99.723 percent at assumed N = 10: rotation makes
    pairing unchoosable, never impossible, and fixed
    pairs hand a colluding pair every action.
    Smallness charges availability: with assumed
    unavailable rate 20 percent per member, no
    eligible checker exists with probability
    0.20^(N-1), about 20/4/0.16 percent at assumed
    N = 2/3/5, which is exactly the pressure that
    invents break-glass exceptions. No value states
    any real team, rate or incident.
    """
    from math import comb
    if not 0.0 <= assumed_unavailable_rate <= 1.0:
        raise ValueError("unavailable rate must be in [0, 1]")
    for n_team in assumed_team_sizes:
        if n_team < 2:
            raise ValueError("team size must be at least 2")
    for p in assumed_dishonest_rates:
        if not 0.0 <= p <= 1.0:
            raise ValueError("dishonest rate must be in [0, 1]")
    for m in assumed_action_counts:
        if m < 0:
            raise ValueError("action count must be nonnegative")

    def at_least_two(n_team: int, p: float) -> float:
        return 100.0 * (1.0 - (1.0 - p) ** n_team
                        - n_team * p * (1.0 - p) ** (n_team - 1))

    return {"segregation_of_duties": {
        "self_approval_percent_if_drawn_independently": {
            f"team_{n}": round(100.0 / n, 6)
            for n in assumed_team_sizes},
        "pair_count_by_assumed_team_size": {
            f"team_{n}": comb(n, 2)
            for n in assumed_team_sizes},
        "at_least_two_dishonest_percent": {
            f"{p:g}": {
                f"team_{n}": round(at_least_two(n, p), 6)
                for n in assumed_team_sizes}
            for p in assumed_dishonest_rates},
        "colluding_partner_meets_percent": {
            f"team_{n}": {
                f"actions_{m}": round(100.0 * (
                    1.0 - (1.0 - 1.0 / (n - 1)) ** m), 6)
                for m in assumed_action_counts}
            for n in assumed_team_sizes if n > 2},
        "expected_actions_to_colluding_pairing": {
            f"team_{n}": n - 1
            for n in assumed_team_sizes if n > 2},
        "no_eligible_checker_percent": {
            f"team_{n}": round(100.0
                               * assumed_unavailable_rate ** (n - 1), 6)
            for n in assumed_team_sizes},
    }}


def mandatory_leave_rotation_sensitivity(
    assumed_leave_blocks_days: tuple[float, ...] = (
        5, 10, 14, 21, 30),
    assumed_intervention_intervals_days: tuple[float, ...] = (
        1, 7, 14, 30, 90),
    assumed_total_absence_days: float = 20,
    assumed_split_counts: tuple[int, ...] = (1, 2, 4, 10, 20),
    assumed_split_interval_days: float = 30,
    assumed_detection_rates: tuple[float, ...] = (0.5, 0.8, 0.95),
    assumed_remote_access_rates: tuple[float, ...] = (
        0.0, 0.5, 0.9, 1.0),
    assumed_rotation_months: tuple[float, ...] = (
        3, 6, 12, 24, 60),
) -> dict[str, object]:
    """Mandatory leave and rotation: absence is a detector.

    Exact arithmetic on assumed premises, not a claim
    about any real person, scheme or workplace. A
    concealed scheme that needs its holder to intervene
    every assumed I days is exposed to a substitute
    only if an intervention falls inside a continuous
    absence block of assumed L days; with random phase
    that probability is min(1, L/I). An assumed 14-day
    block therefore catches about 100/100/46.667/
    15.556 percent of schemes needing intervention
    every assumed 7/14/30/90 days, and an assumed
    5-day block only about 71.429/35.714/16.667/5.556
    percent: block length against intervention
    interval is the whole claim, and total days per
    year say nothing by themselves. Splitting hurts:
    an assumed 20 days against an assumed 30-day
    interval hits with probability about 66.667
    percent in one block, about 55.556/51.775/49.839/
    49.238 percent split into 2/4/10/20 blocks of
    independent phase, toward the 48.658 percent
    limit of scattered single days. A hit is not a
    detection: at assumed substitute detection rates
    of 0.5/0.8/0.95 the assumed 14-day block against
    the assumed 30-day interval detects about 23.333/
    37.333/44.333 percent, and retained remote access
    multiplies exposure by (1-a), so assumed a = 0.9
    cuts about 46.667 percent to about 4.667 percent
    and full retained access to zero -- leave with
    credentials still live is not absence. A scheme
    that can simply pause, or be pre-serviced before
    announced leave, is not caught at any block length;
    mandatory leave only detects schemes that cannot
    stop. Rotation caps duration instead: rotating a
    role every assumed R months bounds a scheme by R,
    leaves expected remaining tenure R/2 for a scheme
    starting at a uniform point in the tenure, and a
    scheme survives past an assumed 12 months with
    probability about 0/50/80 percent at assumed
    R = 12/24/60 months. Coverage is the price:
    an assumed 14 absence days a year is about 3.836
    percent of one person's year, and the substitute
    who makes detection possible must actually do the
    work, with the holder's access suspended, or the
    arithmetic above is void. No value states any real
    scheme, interval or detection rate.
    """
    for days in assumed_leave_blocks_days:
        if days <= 0:
            raise ValueError("leave block must be positive")
    for days in assumed_intervention_intervals_days:
        if days <= 0:
            raise ValueError("interval must be positive")
    if assumed_total_absence_days <= 0:
        raise ValueError("total absence must be positive")
    if assumed_split_interval_days <= 0:
        raise ValueError("split interval must be positive")
    for k in assumed_split_counts:
        if k < 1:
            raise ValueError("split count must be at least 1")
    for rate in assumed_detection_rates + assumed_remote_access_rates:
        if not 0.0 <= rate <= 1.0:
            raise ValueError("rate must be in [0, 1]")
    for months in assumed_rotation_months:
        if months <= 0:
            raise ValueError("rotation must be positive")

    def hit(block: float, interval: float) -> float:
        return 100.0 * min(1.0, block / interval)

    reference_hit = hit(14, 30)
    return {"mandatory_leave_rotation": {
        "intervention_falls_in_absence_percent": {
            f"block_{block:g}_days": {
                f"interval_{interval:g}_days": round(
                    hit(block, interval), 6)
                for interval in assumed_intervention_intervals_days}
            for block in assumed_leave_blocks_days},
        "split_absence_hit_percent": {
            f"blocks_{k}": round(100.0 * (1.0 - (
                1.0 - min(1.0, (assumed_total_absence_days / k)
                          / assumed_split_interval_days)) ** k), 6)
            for k in assumed_split_counts},
        "detection_percent_reference_block_14_interval_30": {
            f"{d:g}": round(reference_hit * d, 6)
            for d in assumed_detection_rates},
        "exposure_percent_by_retained_remote_access": {
            f"{a:g}": round(reference_hit * (1.0 - a), 6)
            for a in assumed_remote_access_rates},
        "rotation_expected_remaining_months": {
            f"rotation_{r:g}_months": r / 2.0
            for r in assumed_rotation_months},
        "scheme_survives_past_12_months_percent": {
            f"rotation_{r:g}_months": round(
                100.0 * max(0.0, 1.0 - 12.0 / r), 6)
            for r in assumed_rotation_months},
        "absence_share_of_year_percent": {
            f"block_{block:g}_days": round(
                100.0 * block / 365.0, 6)
            for block in assumed_leave_blocks_days},
    }}


def anonymous_reporting_sensitivity(
    assumed_knower_counts: tuple[int, ...] = (2, 3, 5, 10, 20, 50),
    assumed_detail_counts: tuple[int, ...] = (0, 1, 2, 3, 4, 5),
    assumed_reference_knowers: int = 20,
    assumed_subset_fractions: tuple[float, ...] = (1.0, 0.5, 0.25, 0.1),
    assumed_intersection_knowers: int = 50,
    assumed_intersection_fraction: float = 0.5,
    assumed_report_counts: tuple[int, ...] = (1, 2, 3, 4),
    assumed_unit_knowers: int = 5,
    assumed_batch_units: tuple[int, ...] = (1, 2, 4, 10, 20),
    assumed_pooled_reports_per_month: float = 2.0,
    assumed_guess_ceilings_percent: tuple[float, ...] = (
        10.0, 5.0, 2.0, 1.0),
) -> dict[str, object]:
    """Anonymous reporting: the anonymity set is the claim.

    Exact arithmetic on assumed premises, not a claim
    about any real workplace or channel. A report about
    a fact known to an assumed k people can only hide
    its author among those k, so a random guess names
    the author with probability 1/k: about 50/33.333/
    20/10/5/2 percent at assumed k = 2/3/5/10/20/50,
    an anonymity entropy of about 1/1.585/2.322/3.322/
    4.322/5.644 bits. Content spends that set: each
    assumed independent binary distinguishing detail
    (shift, site, role, timing, vocabulary) halves the
    expected set, so an assumed 20 knowers fall to
    20/10/5/2.5/1.25 at 0/1/2/3/4 assumed details and
    the guess rises to about 5/10/20/40/80 percent,
    identifying in this model at 5 assumed details; an
    assumed 50 knowers afford only 2 such details
    before the expected set drops below 10. A subset
    is a detail too: a report that could only come
    from an assumed half/quarter/tenth of 20 knowers
    leaves 10/5/2 candidates, about 10/20/50 percent
    to guess. Reports intersect: from an assumed 50
    knowers, 1/2/3/4 reports each narrowing to an
    assumed half leave 25/12.5/6.25/3.125 candidates,
    about 4/8/16/32 percent to guess, so a repeat
    reporter is easier to name than a first one.
    Pooling buys set back: batching reports across an
    assumed 1/2/4/10/20 similar units of an assumed
    5 knowers each gives sets of 5/10/20/50/100 and
    guesses of about 20/10/5/2/1 percent, but at an
    assumed pooled arrival of 2 reports a month the
    first reporter waits an expected 0/2/4.5/9.5
    months for a batch of 1/5/10/20, so anonymity
    bought by delay is unavailable to an urgent
    safety report. Holding a guess at or below an
    assumed 10/5/2/1 percent needs at least an
    assumed 10/20/50/100 knowers before any detail
    is spent. Metadata voids all of it: a channel
    that logs who authenticated, from where or when
    has an anonymity set of one whatever the content
    says. A small site therefore cannot honestly
    promise anonymity, only confidentiality, external
    handling, redaction and anti-retaliation
    protection; promising more deters exactly the
    reports the channel exists for once it is
    disbelieved. No value states any real team,
    report rate or channel.
    """
    import math
    for k in assumed_knower_counts:
        if k < 1:
            raise ValueError("knowers must be at least 1")
    for d in assumed_detail_counts:
        if d < 0:
            raise ValueError("details must be non-negative")
    if assumed_reference_knowers < 1:
        raise ValueError("reference knowers must be at least 1")
    if assumed_intersection_knowers < 1:
        raise ValueError("intersection knowers must be at least 1")
    if assumed_unit_knowers < 1:
        raise ValueError("unit knowers must be at least 1")
    for f in assumed_subset_fractions:
        if not 0.0 < f <= 1.0:
            raise ValueError("subset fraction must be in (0, 1]")
    if not 0.0 < assumed_intersection_fraction <= 1.0:
        raise ValueError("intersection fraction must be in (0, 1]")
    for r in assumed_report_counts:
        if r < 1:
            raise ValueError("report count must be at least 1")
    for m in assumed_batch_units:
        if m < 1:
            raise ValueError("batch units must be at least 1")
    if assumed_pooled_reports_per_month <= 0:
        raise ValueError("report rate must be positive")
    for c in assumed_guess_ceilings_percent:
        if not 0.0 < c <= 100.0:
            raise ValueError("guess ceiling must be in (0, 100]")

    def guess_percent(anonymity_set: float) -> float:
        return round(100.0 / max(1.0, anonymity_set), 6)

    return {"anonymous_reporting": {
        "random_guess_percent_by_knowers": {
            f"knowers_{k}": guess_percent(k)
            for k in assumed_knower_counts},
        "anonymity_entropy_bits_by_knowers": {
            f"knowers_{k}": round(math.log2(k), 6)
            for k in assumed_knower_counts},
        "expected_set_by_details_reference_knowers": {
            f"details_{d}": round(max(
                1.0, assumed_reference_knowers / 2 ** d), 6)
            for d in assumed_detail_counts},
        "guess_percent_by_details_reference_knowers": {
            f"details_{d}": guess_percent(
                assumed_reference_knowers / 2 ** d)
            for d in assumed_detail_counts},
        "expected_set_by_subset_fraction": {
            f"{f:g}": round(max(
                1.0, assumed_reference_knowers * f), 6)
            for f in assumed_subset_fractions},
        "guess_percent_by_subset_fraction": {
            f"{f:g}": guess_percent(
                assumed_reference_knowers * f)
            for f in assumed_subset_fractions},
        "expected_set_by_intersecting_reports": {
            f"reports_{r}": round(max(
                1.0, assumed_intersection_knowers
                * assumed_intersection_fraction ** r), 6)
            for r in assumed_report_counts},
        "guess_percent_by_intersecting_reports": {
            f"reports_{r}": guess_percent(
                assumed_intersection_knowers
                * assumed_intersection_fraction ** r)
            for r in assumed_report_counts},
        "pooled_set_by_batch_units": {
            f"units_{m}": assumed_unit_knowers * m
            for m in assumed_batch_units},
        "pooled_guess_percent_by_batch_units": {
            f"units_{m}": guess_percent(
                assumed_unit_knowers * m)
            for m in assumed_batch_units},
        "expected_first_reporter_wait_months_by_batch": {
            f"batch_{m}": round(
                (m - 1) / assumed_pooled_reports_per_month, 6)
            for m in (1, 5, 10, 20)},
        "minimum_knowers_for_guess_ceiling": {
            f"{c:g}_percent": math.ceil(100.0 / c)
            for c in assumed_guess_ceilings_percent},
        "detail_budget_keeping_set_at_least_10": {
            f"knowers_{k}": (
                math.floor(math.log2(k / 10)) if k >= 10 else -1)
            for k in (10, 20, 50, 100)},
    }}


def cooling_off_revolving_door_sensitivity(
    assumed_half_lives_months: tuple[float, ...] = (3.0, 6.0, 12.0),
    assumed_cooling_months: tuple[float, ...] = (
        0.0, 6.0, 12.0, 24.0, 36.0),
    assumed_reference_half_life_months: float = 6.0,
    assumed_knowledge_ceilings_percent: tuple[float, ...] = (
        25.0, 10.0, 5.0, 1.0),
    assumed_contract_months: float = 60.0,
    assumed_conflict_probabilities: tuple[float, ...] = (
        0.005, 0.01, 0.02, 0.05),
    assumed_decision_counts: tuple[int, ...] = (20, 50, 100, 200),
    assumed_scope_coverage_fractions: tuple[float, ...] = (
        0.5, 0.8, 0.95, 1.0),
) -> dict[str, object]:
    """Cooling-off: knowledge decays, the favour does not.

    Exact arithmetic on assumed premises, not a claim
    about any real person, employer or rule. Insider
    knowledge is modelled as decaying with an assumed
    half-life: at an assumed 6-month half-life the
    remaining share after an assumed 0/6/12/24/36
    months of cooling-off is 100/50/25/6.25/1.5625
    percent, but at an assumed 12-month half-life an
    assumed 12 months still leaves 50 percent and 36
    months leaves 12.5 percent, while an assumed
    3-month half-life leaves only 6.25 percent at 12
    months -- the same nominal ban is a different
    control depending on how fast the knowledge it
    targets actually stales, which is a property of
    the role, not of the calendar. Reaching an
    assumed ceiling of 25/10/5/1 percent remaining
    takes about 12/19.93/25.93/39.86 months at the
    assumed 6-month half-life and about 24/39.86/
    51.86/79.73 months at the assumed 12-month one,
    so a ceiling must be declared before a duration
    can be judged. The favour bought before exit
    does not decay on the same clock: a decision
    awarding an assumed 60-month contract still has
    90/80/60 percent of its term left when the
    decision-maker joins the beneficiary after an
    assumed 6/12/24 months, so cooling-off taxes
    knowledge transfer and does almost nothing to a
    long-lived benefit already granted; that needs
    recusal, disclosure of negotiations and review
    of decisions taken while a move was in prospect,
    none of which a waiting period supplies. Exposure
    before exit compounds: with an assumed per-
    decision conflict probability of 1 percent, the
    chance of at least one conflicted decision among
    an assumed 20/50/100/200 decisions is about
    18.209/39.499/63.397/86.602 percent, and at an
    assumed 5 percent it is about 64.151/92.306/
    99.408/99.996 percent, so a busy decision-maker
    is near-certain to have decided something
    touching a future employer and a rule that only
    starts at exit arrives after the exposure.
    Scope multiplies what is left: a ban covering an
    assumed 50/80/95/100 percent of the routes to
    the same beneficiary (direct employment,
    consultancy, affiliate, intermediary) leaves a
    residual route share of 50/20/5/0 percent, and
    combined with the assumed 25 percent knowledge
    remaining after 12 months at the assumed 6-month
    half-life the combined residual is about 12.5/5/
    1.25/0 percent -- a long ban with a consultancy
    hole can be weaker than a short ban without one.
    The incoming direction is symmetric in this
    model: a hire arriving from a beneficiary brings
    the same decaying knowledge and the same
    undecayed loyalty horizon, so entry recusal
    periods need the same declared half-life,
    ceiling and scope. No value states any real
    half-life, contract, decision rate or rule.
    """
    import math
    for h in assumed_half_lives_months:
        if h <= 0:
            raise ValueError("half-life must be positive")
    for m in assumed_cooling_months:
        if m < 0:
            raise ValueError("cooling months must be non-negative")
    if assumed_reference_half_life_months <= 0:
        raise ValueError("reference half-life must be positive")
    for c in assumed_knowledge_ceilings_percent:
        if not 0.0 < c < 100.0:
            raise ValueError("ceiling must be in (0, 100)")
    if assumed_contract_months <= 0:
        raise ValueError("contract months must be positive")
    for p in assumed_conflict_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("probability must be in [0, 1]")
    for n in assumed_decision_counts:
        if n < 0:
            raise ValueError("decision count must be non-negative")
    for f in assumed_scope_coverage_fractions:
        if not 0.0 <= f <= 1.0:
            raise ValueError("coverage fraction must be in [0, 1]")

    def remaining_percent(months: float, half_life: float) -> float:
        return round(100.0 * 0.5 ** (months / half_life), 6)

    reference_12 = remaining_percent(
        12.0, assumed_reference_half_life_months)
    return {"cooling_off_revolving_door": {
        "knowledge_remaining_percent_by_half_life_and_months": {
            f"half_life_{h:g}": {
                f"months_{m:g}": remaining_percent(m, h)
                for m in assumed_cooling_months}
            for h in assumed_half_lives_months},
        "months_to_knowledge_ceiling_by_half_life": {
            f"half_life_{h:g}": {
                f"{c:g}_percent": round(
                    h * math.log2(100.0 / c), 6)
                for c in assumed_knowledge_ceilings_percent}
            for h in assumed_half_lives_months},
        "contract_term_remaining_percent_by_cooling": {
            f"months_{m:g}": round(100.0 * max(
                0.0, assumed_contract_months - m)
                / assumed_contract_months, 6)
            for m in assumed_cooling_months},
        "at_least_one_conflicted_decision_percent": {
            f"p_{p:g}": {
                f"decisions_{n}": round(
                    100.0 * (1.0 - (1.0 - p) ** n), 6)
                for n in assumed_decision_counts}
            for p in assumed_conflict_probabilities},
        "residual_route_percent_by_scope_coverage": {
            f"{f:g}": round(100.0 * (1.0 - f), 6)
            for f in assumed_scope_coverage_fractions},
        "combined_residual_percent_12_months_by_scope": {
            f"{f:g}": round(
                reference_12 * (1.0 - f), 6)
            for f in assumed_scope_coverage_fractions},
    }}


def single_bid_competition_sensitivity(
    assumed_bidder_counts: tuple[int, ...] = (1, 2, 3, 5, 10, 20),
    assumed_invited_counts: tuple[int, ...] = (5, 10, 20),
    assumed_participation_probabilities: tuple[float, ...] = (
        0.2, 0.3, 0.5),
    assumed_pool_size: int = 20,
    assumed_spec_exclusion_fractions: tuple[float, ...] = (
        0.0, 0.5, 0.8, 0.9, 0.95),
    assumed_ring_sizes: tuple[int, ...] = (1, 2, 5, 8, 10),
    assumed_ring_field_size: int = 10,
    assumed_price_thresholds_percent: tuple[float, ...] = (30.0, 50.0),
    assumed_expected_minimum_targets_percent: tuple[float, ...] = (
        25.0, 20.0, 10.0, 5.0),
) -> dict[str, object]:
    """Single-bid procurement: competition is effective bidders.

    Exact arithmetic on assumed premises, not a claim
    about any real tender, supplier or price. Bids are
    modelled as independent draws uniform over an
    assumed 0-100 percent-of-ceiling range, so the
    expected lowest of n bids is 100/(n+1) percent:
    about 50/33.333/25/16.667/9.091/4.762 percent at
    assumed n = 1/2/3/5/10/20 -- a single bid expects
    three times the lowest of five and about 5.5
    times the lowest of ten in this model, and the
    gains diminish, so the second and third bidders
    are worth far more than the tenth. The chance
    the lowest bid still exceeds an assumed 30
    percent of the range is 70/49/34.3/16.807/2.825
    percent at assumed n = 1/2/3/5/10, and exceeds
    an assumed 50 percent with chance 50/25/12.5/
    3.125/0.098 percent: one bid is a coin flip
    against the midpoint, five are not. Invited is
    not bidding: if each of an assumed m invited
    suppliers bids independently with assumed
    probability p, zero or one bid arrives with
    chance about 73.728/37.581/6.918 percent at
    assumed p = 0.2 for assumed m = 5/10/20, about
    52.822/14.931/0.764 percent at assumed p = 0.3
    and about 18.75/1.074/0.002 percent at assumed
    p = 0.5, so a long invitation list with low
    participation still manufactures single-bid
    tenders, and expected bidders m*p hides the
    tail. Specification tailoring shrinks the pool
    before anyone bids: excluding an assumed 0/50/
    80/90/95 percent of an assumed pool of 20 leaves
    an assumed 20/10/4/2/1 eligible suppliers and
    raises the expected lowest bid from about 4.762
    to 9.091/20/33.333/50 percent, so a tailored
    specification can cost more than any negotiation
    after it recovers. A colluding ring counts once:
    in an assumed field of 10, a ring of an assumed
    2/5/8/10 bidders acting as one leaves an
    effective 9/6/3/1 and raises the expected lowest
    bid by about 10/57.143/175/450 percent over the
    honest field -- ten envelopes can be one bid.
    Holding the expected lowest bid at or below an
    assumed 25/20/10/5 percent of the range needs at
    least an assumed 3/4/9/19 effective bidders.
    No value states any real participation rate,
    price distribution, pool or tender.
    """
    import math
    for n in assumed_bidder_counts:
        if n < 1:
            raise ValueError("bidder count must be positive")
    for m in assumed_invited_counts:
        if m < 1:
            raise ValueError("invited count must be positive")
    for p in assumed_participation_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("probability must be in [0, 1]")
    if assumed_pool_size < 1:
        raise ValueError("pool size must be positive")
    for f in assumed_spec_exclusion_fractions:
        if not 0.0 <= f <= 1.0:
            raise ValueError("exclusion fraction must be in [0, 1]")
    if assumed_ring_field_size < 1:
        raise ValueError("field size must be positive")
    for k in assumed_ring_sizes:
        if not 1 <= k <= assumed_ring_field_size:
            raise ValueError("ring size must be within the field")
    for t in assumed_price_thresholds_percent:
        if not 0.0 < t < 100.0:
            raise ValueError("threshold must be in (0, 100)")
    for t in assumed_expected_minimum_targets_percent:
        if not 0.0 < t < 100.0:
            raise ValueError("target must be in (0, 100)")

    def expected_minimum_percent(n: float) -> float:
        return round(100.0 / (n + 1.0), 6)

    return {"single_bid_competition": {
        "expected_lowest_bid_percent_by_bidder_count": {
            f"bidders_{n}": expected_minimum_percent(n)
            for n in assumed_bidder_counts},
        "lowest_bid_above_threshold_percent": {
            f"threshold_{t:g}": {
                f"bidders_{n}": round(
                    100.0 * (1.0 - t / 100.0) ** n, 6)
                for n in assumed_bidder_counts}
            for t in assumed_price_thresholds_percent},
        "zero_or_one_bid_percent_by_invited_and_participation": {
            f"p_{p:g}": {
                f"invited_{m}": round(100.0 * (
                    (1.0 - p) ** m
                    + m * p * (1.0 - p) ** (m - 1)), 6)
                for m in assumed_invited_counts}
            for p in assumed_participation_probabilities},
        "expected_bidders_by_invited_and_participation": {
            f"p_{p:g}": {
                f"invited_{m}": round(m * p, 6)
                for m in assumed_invited_counts}
            for p in assumed_participation_probabilities},
        "eligible_after_spec_exclusion": {
            f"{f:g}": round(assumed_pool_size * (1.0 - f), 6)
            for f in assumed_spec_exclusion_fractions},
        "expected_lowest_bid_percent_by_spec_exclusion": {
            f"{f:g}": expected_minimum_percent(
                assumed_pool_size * (1.0 - f))
            for f in assumed_spec_exclusion_fractions},
        "effective_bidders_by_ring_size": {
            f"ring_{k}": assumed_ring_field_size - k + 1
            for k in assumed_ring_sizes},
        "expected_lowest_bid_premium_percent_by_ring_size": {
            f"ring_{k}": round(100.0 * (
                (assumed_ring_field_size + 1.0)
                / (assumed_ring_field_size - k + 2.0)
                - 1.0), 6)
            for k in assumed_ring_sizes},
        "minimum_effective_bidders_for_expected_minimum_target": {
            f"{t:g}_percent": math.ceil(100.0 / t - 1.0)
            for t in assumed_expected_minimum_targets_percent},
    }}



def contract_amendment_creep_sensitivity(
    assumed_amendment_fractions: tuple[float, ...] = (
        0.05, 0.10, 0.25),
    assumed_amendment_counts: tuple[int, ...] = (
        1, 2, 3, 4, 6, 10),
    assumed_caps_fraction_of_original: tuple[float, ...] = (
        0.10, 0.25, 0.50, 1.0),
    assumed_lowball_discounts: tuple[float, ...] = (
        0.10, 0.20, 0.30, 0.40),
    assumed_recovery_amendments: tuple[float, ...] = (
        0.0, 0.25, 0.50, 1.0),
    assumed_quantity_cuts: tuple[float, ...] = (
        0.10, 0.20, 0.25, 0.50),
    assumed_scope_creep_probabilities: tuple[float, ...] = (
        0.05, 0.10, 0.20),
    assumed_scope_creep_counts: tuple[int, ...] = (
        1, 3, 5, 10, 20),
) -> dict[str, object]:
    """Contract amendments: the cap base is the control.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, supplier or amendment
    rule. An amendment cap stated on the original
    price bounds the total at 110/125/150/200 percent
    of the original for assumed caps of 10/25/50/100
    percent, but the same percentage applied
    repeatedly to the current price compounds:
    assumed amendments of 10 percent of current,
    1/2/3/4/6/10 times, add about 10/21/33.1/46.41/
    77.156/159.374 percent of the original, against
    10/20/30/40/60/100 percent if each is measured
    on the original; assumed 25 percent amendments
    compound to about 25/56.25/95.312/144.141/
    281.47/831.323 percent. Exceeding an assumed
    25/50/100 percent cap takes only an assumed
    5/9/15 amendments of an assumed 5 percent of
    current, or 3/5/8 of an assumed 10 percent, so
    a per-amendment limit without a cumulative cap
    on the original is a speed limit, not a wall.
    A low bid is recovered through amendments: a bid
    an assumed 10/20/30/40 percent below an assumed
    honest price of 100 needs an amendment of about
    11.111/25/42.857/66.667 percent of the bid just
    to return to the honest price, and with an
    assumed 50 percent recovery amendment it ends
    at 135/120/105/90 percent of honest -- the
    deepest lowball still wins the comparison at
    award and loses it after amendment. Cutting
    quantity at a fixed total raises the unit price
    by about 11.111/25/33.333/100 percent for
    assumed cuts of 10/20/25/50 percent, so a
    total-preserving amendment can be a large unit
    price increase with no change in the headline.
    Scope creep compounds in probability too: if
    each amendment independently carries an assumed
    5/10/20 percent chance of undisclosed scope,
    at least one such amendment among an assumed
    1/3/5/10/20 has chance about 5/14.263/22.622/
    40.126/64.151 percent at the assumed 5 percent,
    about 10/27.1/40.951/65.132/87.842 percent at
    the assumed 10 percent and about 20/48.8/
    67.232/89.263/98.847 percent at the assumed
    20 percent. No value states any real amendment
    rate, cap, discount or creep probability.
    """
    import math
    for f in assumed_amendment_fractions:
        if f < 0.0:
            raise ValueError("amendment fraction must be >= 0")
    for k in assumed_amendment_counts + assumed_scope_creep_counts:
        if k < 1:
            raise ValueError("amendment count must be positive")
    for c in assumed_caps_fraction_of_original:
        if c <= 0.0:
            raise ValueError("cap must be positive")
    for d in assumed_lowball_discounts:
        if not 0.0 <= d < 1.0:
            raise ValueError("discount must be in [0, 1)")
    for a in assumed_recovery_amendments:
        if a < 0.0:
            raise ValueError("recovery amendment must be >= 0")
    for cut in assumed_quantity_cuts:
        if not 0.0 <= cut < 1.0:
            raise ValueError("quantity cut must be in [0, 1)")
    for q in assumed_scope_creep_probabilities:
        if not 0.0 <= q <= 1.0:
            raise ValueError("probability must be in [0, 1]")

    def amendments_to_exceed(cap: float, fraction: float) -> int:
        if fraction <= 0.0:
            raise ValueError("fraction must be positive to exceed")
        return math.floor(
            math.log1p(cap) / math.log1p(fraction)) + 1

    return {"contract_amendment_creep": {
        "total_percent_of_original_at_cap": {
            f"{c:g}": round(100.0 * (1.0 + c), 6)
            for c in assumed_caps_fraction_of_original},
        "cumulative_percent_of_original_compounded_on_current": {
            f"{f:g}": {
                f"amendments_{k}": round(
                    100.0 * ((1.0 + f) ** k - 1.0), 6)
                for k in assumed_amendment_counts}
            for f in assumed_amendment_fractions},
        "cumulative_percent_of_original_additive_on_original": {
            f"{f:g}": {
                f"amendments_{k}": round(100.0 * f * k, 6)
                for k in assumed_amendment_counts}
            for f in assumed_amendment_fractions},
        "amendments_to_exceed_cap": {
            f"cap_{c:g}": {
                f"{f:g}": amendments_to_exceed(c, f)
                for f in assumed_amendment_fractions}
            for c in assumed_caps_fraction_of_original},
        "final_percent_of_honest_price_by_lowball_and_recovery": {
            f"discount_{d:g}": {
                f"recovery_{a:g}": round(
                    100.0 * (1.0 - d) * (1.0 + a), 6)
                for a in assumed_recovery_amendments}
            for d in assumed_lowball_discounts},
        "breakeven_amendment_percent_of_bid": {
            f"discount_{d:g}": round(100.0 * d / (1.0 - d), 6)
            for d in assumed_lowball_discounts},
        "unit_price_increase_percent_by_quantity_cut": {
            f"{cut:g}": round(100.0 * (1.0 / (1.0 - cut) - 1.0), 6)
            for cut in assumed_quantity_cuts},
        "at_least_one_scope_creep_percent": {
            f"q_{q:g}": {
                f"amendments_{k}": round(
                    100.0 * (1.0 - (1.0 - q) ** k), 6)
                for k in assumed_scope_creep_counts}
            for q in assumed_scope_creep_probabilities},
    }}



def performance_bond_sensitivity(
    assumed_bond_fractions: tuple[float, ...] = (
        0.05, 0.10, 0.20, 0.30, 0.50),
    assumed_completion_loss_fractions: tuple[float, ...] = (
        0.10, 0.25, 0.50, 1.0),
    assumed_premium_rates: tuple[float, ...] = (
        0.01, 0.02, 0.05),
    assumed_default_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.10),
    assumed_surety_nonpayment_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.10, 0.20),
    assumed_defect_latency_means_years: tuple[float, ...] = (
        1.0, 2.0, 5.0),
    assumed_bond_terms_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_portfolio_sizes: tuple[int, ...] = (
        10, 25, 50, 100),
    assumed_surety_capacity_fractions: tuple[float, ...] = (
        0.10, 0.20),
    assumed_portfolio_default_probability: float = 0.05,
) -> dict[str, object]:
    """Performance bonds: the bond fraction is not coverage.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, supplier, surety or bond
    rule. Coverage is min(bond, loss)/loss, so an
    assumed 10 percent bond covers 100/40/20/10
    percent of an assumed completion loss of
    10/25/50/100 percent of the contract and leaves
    a shortfall of 0/15/40/90 percent of the
    contract; even an assumed 50 percent bond covers
    only 50 percent of an assumed 100 percent loss.
    Premium is paid on the whole bond whether or not
    it can be used: at an assumed premium rate of
    2 percent of the bond, assumed bonds of
    5/10/20/30/50 percent cost 0.1/0.2/0.4/0.6/1.0
    percent of the contract, and the break-even
    default probability is the premium rate itself
    (2 percent) whenever the loss reaches the bond,
    but rises to 4/6/10 percent for assumed bonds of
    20/30/50 percent against an assumed 10 percent
    loss -- bond above the plausible loss buys
    premium, not recovery. Expected payout at an
    assumed 50 percent loss and assumed default
    probability 0.05 is 0.25/0.5/1.0/1.5/2.5 percent
    of the contract for those bonds, exactly the
    premium at an assumed 5 percent rate, so the
    comparison is default probability against
    premium rate, not bond size against fear. A
    surety that does not pay multiplies recovery by
    1-q: assumed non-payment of 1/5/10/20 percent
    leaves 99/95/90/80 percent of the nominal bond,
    and if non-payment clusters with the defaults
    that trigger claims the conditional q, not the
    unconditional one, is the number that matters.
    Expiry is a second cap: with assumed exponential
    defect latency of mean 2 years, a bond term of
    an assumed 0.5/1/2/5/10 years expires before
    discovery with chance about 77.88/60.653/
    36.788/8.209/0.674 percent. Concentration is a
    third: one surety behind an assumed 10/25/50/100
    contracts, each defaulting independently with
    assumed probability 0.05 and capacity to pay an
    assumed 10 percent of them in full, is exceeded
    with chance about 8.614/12.711/3.778/1.147
    percent, leaving about 0.099/0.170/0.054/0.018
    unpaid claims expected; capacity of an assumed
    20 percent cuts exceedance to about 1.150/
    0.121/0.003/0.000 percent. No value states any
    real bond fraction, premium, default or
    non-payment rate.
    """
    import math
    for b in assumed_bond_fractions:
        if not 0.0 < b <= 1.0:
            raise ValueError("bond fraction must be in (0, 1]")
    for loss in assumed_completion_loss_fractions:
        if loss <= 0.0:
            raise ValueError("completion loss must be positive")
    for r in assumed_premium_rates:
        if r < 0.0:
            raise ValueError("premium rate must be >= 0")
    for prob in (assumed_default_probabilities
                 + assumed_surety_nonpayment_probabilities
                 + (assumed_portfolio_default_probability,)):
        if not 0.0 <= prob <= 1.0:
            raise ValueError("probability must be in [0, 1]")
    for mean in assumed_defect_latency_means_years:
        if mean <= 0.0:
            raise ValueError("latency mean must be positive")
    for term in assumed_bond_terms_years:
        if term < 0.0:
            raise ValueError("bond term must be >= 0")
    for n in assumed_portfolio_sizes:
        if n < 1:
            raise ValueError("portfolio size must be positive")
    for cap in assumed_surety_capacity_fractions:
        if not 0.0 <= cap <= 1.0:
            raise ValueError("capacity fraction must be in [0, 1]")

    def binom_pmf(n: int, k: int, prob: float) -> float:
        return (math.comb(n, k) * prob ** k
                * (1.0 - prob) ** (n - k))

    return {"performance_bond": {
        "coverage_percent_of_loss": {
            f"loss_{loss:g}": {
                f"bond_{b:g}": round(
                    100.0 * min(b, loss) / loss, 6)
                for b in assumed_bond_fractions}
            for loss in assumed_completion_loss_fractions},
        "shortfall_percent_of_contract": {
            f"loss_{loss:g}": {
                f"bond_{b:g}": round(
                    100.0 * max(loss - b, 0.0), 6)
                for b in assumed_bond_fractions}
            for loss in assumed_completion_loss_fractions},
        "premium_percent_of_contract": {
            f"rate_{r:g}": {
                f"bond_{b:g}": round(100.0 * b * r, 6)
                for b in assumed_bond_fractions}
            for r in assumed_premium_rates},
        "breakeven_default_probability_percent": {
            f"rate_{r:g}": {
                f"loss_{loss:g}": {
                    f"bond_{b:g}": round(
                        100.0 * b * r / min(b, loss), 6)
                    for b in assumed_bond_fractions}
                for loss in assumed_completion_loss_fractions}
            for r in assumed_premium_rates},
        "expected_payout_percent_of_contract": {
            f"p_{prob:g}": {
                f"loss_{loss:g}": {
                    f"bond_{b:g}": round(
                        100.0 * prob * min(b, loss), 6)
                    for b in assumed_bond_fractions}
                for loss in assumed_completion_loss_fractions}
            for prob in assumed_default_probabilities},
        "effective_percent_of_nominal_bond_after_nonpayment": {
            f"q_{q:g}": round(100.0 * (1.0 - q), 6)
            for q in assumed_surety_nonpayment_probabilities},
        "expires_before_discovery_percent": {
            f"mean_{mean:g}": {
                f"term_{term:g}": round(
                    100.0 * math.exp(-term / mean), 6)
                for term in assumed_bond_terms_years}
            for mean in assumed_defect_latency_means_years},
        "surety_capacity_exceeded_percent": {
            f"contracts_{n}": {
                f"capacity_{cap:g}": round(100.0 * sum(
                    binom_pmf(
                        n, k,
                        assumed_portfolio_default_probability)
                    for k in range(int(n * cap) + 1, n + 1)), 6)
                for cap in assumed_surety_capacity_fractions}
            for n in assumed_portfolio_sizes},
        "expected_unpaid_claims": {
            f"contracts_{n}": {
                f"capacity_{cap:g}": round(sum(
                    max(k - int(n * cap), 0) * binom_pmf(
                        n, k,
                        assumed_portfolio_default_probability)
                    for k in range(n + 1)), 6)
                for cap in assumed_surety_capacity_fractions}
            for n in assumed_portfolio_sizes},
    }}


def liquidated_damages_sensitivity(
    assumed_daily_rates: tuple[float, ...] = (
        0.001, 0.0025, 0.005, 0.01),
    assumed_caps: tuple[float, ...] = (0.05, 0.10, 0.20),
    assumed_delay_days: tuple[int, ...] = (7, 30, 90, 180, 365),
    assumed_delay_means_days: tuple[float, ...] = (15.0, 30.0, 90.0),
    assumed_daily_loss_rates: tuple[float, ...] = (
        0.002, 0.005, 0.01),
    assumed_daily_savings: tuple[float, ...] = (
        0.001, 0.0025, 0.005, 0.01),
    assumed_enforcement_probabilities: tuple[float, ...] = (
        0.25, 0.5, 0.9, 1.0),
    assumed_reference_rate: float = 0.005,
    assumed_reference_cap: float = 0.10,
) -> dict[str, object]:
    """Liquidated damages: the cap switches deterrence off.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, penalty clause or delay.
    Penalty is min(rate x delay, cap), so days to the
    cap are cap/rate: an assumed cap of 10 percent is
    reached in 100/40/20/10 assumed days at assumed
    rates of 0.1/0.25/0.5/1 percent per day, and at
    an assumed 30/90/365 days of delay the assumed
    0.5 percent rate already reads the full 10
    percent cap -- every further day is free at the
    margin. Expected penalty under assumed
    exponential delay of mean 30 days is about
    2.893/5.523/7.299/8.504 percent of the contract
    at those rates, with the cap binding with chance
    about 3.567/26.360/51.342/71.653 percent; raising
    the rate mostly raises how often the cap binds,
    not what a long delay pays. Coverage of the
    buyer's own loss decays after the cap: penalty at
    the assumed 0.5 percent rate capped at an assumed
    10 percent covers 100 percent of an assumed loss
    of 0.5 percent per day up to day 20, then about
    66.667/22.222/5.479 percent at assumed delays of
    30/90/365 days -- a clause calibrated for a short
    delay is a rounding error on a long one. Delay
    pays whenever the contractor's assumed saving per
    day beats the rate, and after the cap it pays at
    any positive saving: saving an assumed 0.25
    percent per day against the assumed 0.5 percent
    rate nets -5 percent of the contract at 20
    assumed days but +12.5 percent at 90 assumed
    days, so the cap converts the penalty into a
    fixed-price option to be late. Enforcement scales
    everything: assumed collection probability of
    0.25/0.5/0.9/1.0 turns the assumed 0.5 percent
    rate into an effective 0.125/0.25/0.45/0.5
    percent per day. No value states any real rate,
    cap, delay, loss, saving or collection chance.
    """
    import math
    for r in assumed_daily_rates + (assumed_reference_rate,):
        if r <= 0.0:
            raise ValueError("daily rate must be positive")
    for c in assumed_caps + (assumed_reference_cap,):
        if not 0.0 < c <= 1.0:
            raise ValueError("cap must be in (0, 1]")
    for d in assumed_delay_days:
        if d < 0:
            raise ValueError("delay must be >= 0")
    for mu in assumed_delay_means_days:
        if mu <= 0.0:
            raise ValueError("delay mean must be positive")
    for loss in assumed_daily_loss_rates:
        if loss <= 0.0:
            raise ValueError("daily loss must be positive")
    for s in assumed_daily_savings:
        if s < 0.0:
            raise ValueError("daily saving must be >= 0")
    for q in assumed_enforcement_probabilities:
        if not 0.0 <= q <= 1.0:
            raise ValueError("probability must be in [0, 1]")

    def penalty(rate: float, cap: float, days: float) -> float:
        return min(rate * days, cap)

    return {"liquidated_damages": {
        "days_to_cap": {
            f"cap_{c:g}": {
                f"rate_{r:g}": round(c / r, 6)
                for r in assumed_daily_rates}
            for c in assumed_caps},
        "penalty_percent_of_contract": {
            f"cap_{c:g}": {
                f"rate_{r:g}": {
                    f"delay_{d}": round(
                        100.0 * penalty(r, c, d), 6)
                    for d in assumed_delay_days}
                for r in assumed_daily_rates}
            for c in assumed_caps},
        "expected_penalty_percent_of_contract": {
            f"mean_{mu:g}": {
                f"cap_{c:g}": {
                    f"rate_{r:g}": round(
                        100.0 * r * mu
                        * (1.0 - math.exp(-c / (r * mu))), 6)
                    for r in assumed_daily_rates}
                for c in assumed_caps}
            for mu in assumed_delay_means_days},
        "cap_binds_percent": {
            f"mean_{mu:g}": {
                f"cap_{c:g}": {
                    f"rate_{r:g}": round(
                        100.0 * math.exp(-c / (r * mu)), 6)
                    for r in assumed_daily_rates}
                for c in assumed_caps}
            for mu in assumed_delay_means_days},
        "coverage_percent_of_buyer_loss": {
            f"loss_rate_{loss:g}": {
                f"delay_{d}": round(
                    100.0 * penalty(
                        assumed_reference_rate,
                        assumed_reference_cap, d) / (loss * d), 6)
                if d > 0 else 0.0
                for d in assumed_delay_days}
            for loss in assumed_daily_loss_rates},
        "net_gain_from_delay_percent_of_contract": {
            f"saving_{s:g}": {
                f"delay_{d}": round(
                    100.0 * (s * d - penalty(
                        assumed_reference_rate,
                        assumed_reference_cap, d)), 6)
                for d in assumed_delay_days}
            for s in assumed_daily_savings},
        "effective_daily_rate_percent": {
            f"q_{q:g}": round(
                100.0 * assumed_reference_rate * q, 6)
            for q in assumed_enforcement_probabilities},
    }}


def advance_payment_exposure_sensitivity(
    assumed_advance_fractions: tuple[float, ...] = (
        0.10, 0.20, 0.30),
    assumed_progress_fractions: tuple[float, ...] = (
        0.0, 0.25, 0.50, 0.75, 0.90, 1.0),
    assumed_recovery_factors: tuple[float, ...] = (
        1.0, 1.5, 2.0, 3.0),
    assumed_recovery_on_default: tuple[float, ...] = (
        0.0, 0.25, 0.50, 0.90),
    assumed_default_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.10),
    assumed_financing_rates: tuple[float, ...] = (
        0.05, 0.10, 0.15),
    assumed_durations_years: tuple[float, ...] = (
        1.0, 2.0, 3.0),
    assumed_retention_fractions: tuple[float, ...] = (
        0.05, 0.10),
    assumed_reference_advance: float = 0.20,
) -> dict[str, object]:
    """Advance payment: paid ahead of certified value.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, advance or default. With
    an assumed advance fraction a recovered in
    proportion to certified progress x, exposure --
    paid minus certified value -- is a(1-x): an
    assumed 20 percent advance still leaves exposure
    of 20/15/10/5/2 percent of the contract at
    assumed progress of 0/25/50/75/90 percent, and
    reaches zero only at completion. Accelerated
    recovery by an assumed factor k gives
    a*max(1-kx, 0), fully recovered at progress
    1/k: assumed k of 1.5/2/3 clears the assumed
    20 percent advance at 66.667/50/33.333 percent
    progress and halves exposure at assumed 25
    percent progress from 15 to 10 percent at k=2.
    Default converts exposure to loss times one
    minus recovery: at assumed recovery 0.25 the
    assumed 20 percent advance loses 15/11.25/7.5/
    3.75 percent of the contract on default at
    assumed progress 0/25/50/75 percent, and at
    assumed default probability 0.05 expected loss
    is 0.375 percent if default timing is uniform
    over progress but 0.75 percent if it concentrates
    at the start -- timing doubles it. The advance
    is also financing: average outstanding a/2 over
    assumed duration T at assumed rate i is worth
    a*i*T/2, so the assumed 20 percent advance over
    an assumed 2 years at an assumed 10 percent is
    worth 2 percent of the contract, and a bid
    discount smaller than that is a subsidy, not a
    saving. Retention is the mirror: assumed
    retention of 5/10 percent withheld from progress
    payments peaks at 5/10 percent at completion,
    and net position a(1-x)-r*x crosses zero at
    progress a/(a+r) -- assumed advance 20 percent
    with assumed retention 5 percent stays ahead
    until 80 percent progress, with 10 percent
    retention until 66.667 percent. Front-loaded
    milestones are the same exposure without the
    name: paid fraction minus certified fraction.
    No value states any real advance, recovery,
    default chance, rate, duration or retention.
    """
    for a in assumed_advance_fractions + (
            assumed_reference_advance,):
        if not 0.0 < a <= 1.0:
            raise ValueError("advance must be in (0, 1]")
    for x in assumed_progress_fractions:
        if not 0.0 <= x <= 1.0:
            raise ValueError("progress must be in [0, 1]")
    for k in assumed_recovery_factors:
        if k <= 0.0:
            raise ValueError("recovery factor must be positive")
    for u in assumed_recovery_on_default:
        if not 0.0 <= u <= 1.0:
            raise ValueError("recovery must be in [0, 1]")
    for p in assumed_default_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("probability must be in [0, 1]")
    for i in assumed_financing_rates:
        if i < 0.0:
            raise ValueError("rate must be >= 0")
    for t in assumed_durations_years:
        if t <= 0.0:
            raise ValueError("duration must be positive")
    for r in assumed_retention_fractions:
        if not 0.0 <= r <= 1.0:
            raise ValueError("retention must be in [0, 1]")

    a = assumed_reference_advance
    return {"advance_payment_exposure": {
        "exposure_percent_of_contract": {
            f"advance_{av:g}": {
                f"progress_{x:g}": round(
                    100.0 * av * (1.0 - x), 6)
                for x in assumed_progress_fractions}
            for av in assumed_advance_fractions},
        "exposure_with_recovery_factor_percent": {
            f"k_{k:g}": {
                f"progress_{x:g}": round(
                    100.0 * a * max(1.0 - k * x, 0.0), 6)
                for x in assumed_progress_fractions}
            for k in assumed_recovery_factors},
        "fully_recovered_at_progress_percent": {
            f"k_{k:g}": round(100.0 / k, 6)
            for k in assumed_recovery_factors},
        "loss_on_default_percent_of_contract": {
            f"recovery_{u:g}": {
                f"progress_{x:g}": round(
                    100.0 * a * (1.0 - x) * (1.0 - u), 6)
                for x in assumed_progress_fractions}
            for u in assumed_recovery_on_default},
        "expected_loss_percent_uniform_timing": {
            f"p_{p:g}": {
                f"recovery_{u:g}": round(
                    100.0 * p * (a / 2.0) * (1.0 - u), 6)
                for u in assumed_recovery_on_default}
            for p in assumed_default_probabilities},
        "expected_loss_percent_at_start": {
            f"p_{p:g}": {
                f"recovery_{u:g}": round(
                    100.0 * p * a * (1.0 - u), 6)
                for u in assumed_recovery_on_default}
            for p in assumed_default_probabilities},
        "financing_value_percent_of_contract": {
            f"advance_{av:g}": {
                f"rate_{i:g}": {
                    f"years_{t:g}": round(
                        100.0 * av * i * t / 2.0, 6)
                    for t in assumed_durations_years}
                for i in assumed_financing_rates}
            for av in assumed_advance_fractions},
        "retention_peak_percent_of_contract": {
            f"retention_{r:g}": round(100.0 * r, 6)
            for r in assumed_retention_fractions},
        "net_position_percent_of_contract": {
            f"retention_{r:g}": {
                f"progress_{x:g}": round(
                    100.0 * (a * (1.0 - x) - r * x), 6)
                for x in assumed_progress_fractions}
            for r in assumed_retention_fractions},
        "net_zero_at_progress_percent": {
            f"retention_{r:g}": round(
                100.0 * a / (a + r), 6) if a + r > 0 else 0.0
            for r in assumed_retention_fractions},
    }}


def price_indexation_mismatch_sensitivity(
    assumed_cost_shares: tuple[float, ...] = (
        0.80, 0.90, 0.95),
    assumed_cost_growth_rates: tuple[float, ...] = (
        0.05, 0.06, 0.08, 0.10),
    assumed_index_growth_rates: tuple[float, ...] = (
        0.0, 0.05, 0.08),
    assumed_years: tuple[float, ...] = (
        0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 10.0),
    assumed_lag_months: tuple[float, ...] = (
        0.0, 3.0, 6.0, 12.0),
    assumed_index_caps: tuple[float, ...] = (
        0.03, 0.05),
    assumed_uncapped_index_growth: float = 0.08,
    assumed_imported_shares: tuple[float, ...] = (
        0.20, 0.40),
    assumed_fx_depreciations: tuple[float, ...] = (
        0.10, 0.20, 0.30),
    assumed_component_growths: tuple[float, ...] = (
        0.10, 0.0, 0.15),
    assumed_cost_weights: tuple[float, ...] = (
        0.50, 0.30, 0.20),
    assumed_index_weights: tuple[float, ...] = (
        0.20, 0.60, 0.20),
    assumed_reference_cost_share: float = 0.90,
    assumed_reference_cost_growth: float = 0.08,
    assumed_reference_index_growth: float = 0.05,
) -> dict[str, object]:
    """Price indexation: the index is not the cost.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, index or cost. With an
    assumed initial cost share c of the price, assumed
    cost growth gc and assumed index growth gi, margin
    as a share of the current price at assumed year T
    is 1 - c*((1+gc)/(1+gi))^T. At assumed c of 0.90,
    gc of 8 percent and gi of 5 percent, margin falls
    from 10 percent to about 7.429/4.784/2.063 percent
    at assumed years 1/2/3 and turns negative by
    assumed year 4 (about -0.735 percent). Margin
    reaches zero at T = ln(1/c)/ln((1+gc)/(1+gi)):
    about 3.740 assumed years for that pair, about
    11.115 for assumed gc of 6 percent against gi of
    5 percent, about 2.265 for assumed gc of 10
    percent, and never when gc does not exceed gi.
    A fixed price is gi of zero: assumed gc of 5/8
    percent erases the assumed 10 percent margin in
    about 2.159/1.369 assumed years. Index lag is a
    silent cut: shortfall 1-(1+g)^(-lag/12) is about
    1.906/3.775/7.407 percent at assumed g of
    8 percent with assumed lag of 3/6/12 months. An
    assumed cap of 5 percent against assumed index
    growth of 8 percent leaves price about
    8.104/13.138/24.551 percent below the uncapped
    path at assumed years 3/5/10. Basket weights
    create the gap: assumed component growth of
    10/0/15 percent with assumed cost weights
    0.5/0.3/0.2 grows cost 8 percent, while assumed
    index weights 0.2/0.6/0.2 grow the index only
    5 percent. An imported share s turns assumed
    depreciation d into cost growth s*d at once:
    assumed s of 0.40 and d of 20/30 percent cut the
    assumed 10 percent margin to 2.8/-0.8 percent,
    and break-even depreciation is (1/c-1)/s, about
    27.778 percent. The mismatch is symmetric: assumed
    gi of 8 percent against gc of 5 percent inflates
    margin to about 21.825 percent of the current
    price by assumed year 5, a windfall the buyer
    funds. No value states any real cost, index,
    weight, cap, lag or exchange rate.
    """
    import math as _math
    for c in assumed_cost_shares + (
            assumed_reference_cost_share,):
        if not 0.0 < c < 1.0:
            raise ValueError("cost share must be in (0, 1)")
    for g in (assumed_cost_growth_rates
              + assumed_index_growth_rates
              + assumed_index_caps
              + assumed_component_growths
              + (assumed_uncapped_index_growth,
                 assumed_reference_cost_growth,
                 assumed_reference_index_growth)):
        if g <= -1.0:
            raise ValueError("growth must exceed -1")
    for t in assumed_years:
        if t < 0.0:
            raise ValueError("years must be >= 0")
    for lag in assumed_lag_months:
        if lag < 0.0:
            raise ValueError("lag must be >= 0")
    for s in assumed_imported_shares:
        if not 0.0 < s <= 1.0:
            raise ValueError("imported share in (0, 1]")
    for d in assumed_fx_depreciations:
        if d < 0.0:
            raise ValueError("depreciation must be >= 0")
    if not (len(assumed_component_growths)
            == len(assumed_cost_weights)
            == len(assumed_index_weights)):
        raise ValueError("basket lengths must match")
    for weights in (assumed_cost_weights,
                    assumed_index_weights):
        if any(w < 0.0 for w in weights) or abs(
                sum(weights) - 1.0) > 1e-9:
            raise ValueError("weights must sum to 1")

    c = assumed_reference_cost_share
    gc = assumed_reference_cost_growth
    gi = assumed_reference_index_growth

    def margin_percent(cost_growth, index_growth, t):
        price = (1.0 + index_growth) ** t
        cost = c * (1.0 + cost_growth) ** t
        return round(100.0 * (price - cost) / price, 6)

    def break_even(cost_share, cost_growth, index_growth):
        if cost_growth <= index_growth:
            return None
        return round(
            _math.log(1.0 / cost_share)
            / _math.log((1.0 + cost_growth)
                        / (1.0 + index_growth)), 6)

    return {"price_indexation_mismatch": {
        "margin_percent_of_current_price": {
            f"years_{t:g}": margin_percent(gc, gi, t)
            for t in assumed_years},
        "windfall_margin_percent_of_current_price": {
            f"years_{t:g}": margin_percent(gi, gc, t)
            for t in assumed_years},
        "break_even_years": {
            f"cost_share_{cs:g}": {
                f"cost_growth_{cg:g}": {
                    f"index_growth_{ig:g}": break_even(
                        cs, cg, ig)
                    for ig in assumed_index_growth_rates}
                for cg in assumed_cost_growth_rates}
            for cs in assumed_cost_shares},
        "lag_shortfall_percent": {
            f"index_growth_{g:g}": {
                f"lag_months_{lag:g}": round(
                    100.0 * (1.0 - (1.0 + g)
                             ** (-lag / 12.0)), 6)
                for lag in assumed_lag_months}
            for g in assumed_index_growth_rates},
        "cap_shortfall_percent": {
            f"cap_{cap:g}": {
                f"years_{t:g}": round(
                    100.0 * (1.0 - ((1.0 + cap) / (
                        1.0 + assumed_uncapped_index_growth))
                        ** t), 6) if cap
                    < assumed_uncapped_index_growth else 0.0
                for t in assumed_years}
            for cap in assumed_index_caps},
        "basket_cost_growth_percent": round(
            100.0 * sum(w * g for w, g in zip(
                assumed_cost_weights,
                assumed_component_growths)), 6),
        "basket_index_growth_percent": round(
            100.0 * sum(w * g for w, g in zip(
                assumed_index_weights,
                assumed_component_growths)), 6),
        "fx_shock_margin_percent_of_price": {
            f"imported_share_{s:g}": {
                f"depreciation_{d:g}": round(
                    100.0 * (1.0 - c * (1.0 + s * d)), 6)
                for d in assumed_fx_depreciations}
            for s in assumed_imported_shares},
        "fx_break_even_depreciation_percent": {
            f"imported_share_{s:g}": round(
                100.0 * (1.0 / c - 1.0) / s, 6)
            for s in assumed_imported_shares},
    }}

def performance_payment_deduction_sensitivity(
    assumed_shortfalls_pp: tuple[float, ...] = (
        0.0, 0.5, 1.0, 2.0, 5.0, 7.5, 10.0, 20.0),
    assumed_deduction_rates: tuple[float, ...] = (
        1.0, 2.0, 5.0),
    assumed_caps_percent: tuple[float, ...] = (
        10.0, 15.0, 20.0, 30.0),
    assumed_reference_rate: float = 2.0,
    assumed_reference_cap_percent: float = 15.0,
    assumed_deadband_pp: float = 0.5,
    assumed_measurement_sigmas_pp: tuple[float, ...] = (
        0.1, 0.25, 0.5, 1.0),
    assumed_margin_percent: float = 10.0,
    assumed_kpi_counts: tuple[int, ...] = (1, 3, 5, 10),
    assumed_kpi_trigger_probability: float = 0.2,
    assumed_window_months: tuple[int, ...] = (1, 3, 12),
    assumed_monthly_sigma_pp: float = 0.5,
) -> dict[str, object]:
    """Performance payment: the deduction cap is the incentive.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, target or measurement.
    Deduction as a percent of the period payment is
    min(cap, rate * shortfall), with shortfall in
    assumed percentage points below an assumed
    availability target, rate in assumed percent of
    payment per point and cap in assumed percent of
    payment. At the assumed reference rate of 2 and
    assumed cap of 15 percent, assumed shortfalls of
    0.5/1/2/5 points deduct 1/2/4/10 percent of the
    payment and the cap binds from an assumed
    shortfall of 7.5 points on: beyond it the marginal
    incentive to recover availability is zero, exactly
    where the service is worst. Saturation shortfall
    cap/rate is an assumed 10/7.5/10/3 points at
    assumed cap/rate pairs 10/1, 15/2, 20/2 and 15/5,
    so a steep rate with a low cap stops incentivising
    sooner, not later. An assumed deadband of 0.5
    points shifts the curve: assumed shortfalls of
    1/2/5 points deduct 1/3/9 percent and saturation
    moves to 8 points. Measurement noise taxes a
    compliant operator: at true shortfall zero with
    assumed Gaussian measurement sigma in points, the
    expected deduction is rate*sigma/sqrt(2*pi) --
    about 0.080/0.199/0.399/0.798 percent of payment
    at assumed sigma of 0.1/0.25/0.5/1.0 points with
    the assumed rate of 2, and the 95th-percentile
    deduction is about 1.645 percent at assumed sigma
    of 0.5. Averaging over an assumed window of 12
    independent months cuts that expected false
    deduction to about 0.115 percent from about 0.399
    monthly, at the price of slower response. Against
    an assumed margin of 10 percent of payment,
    deductions of 2/5/10/15 percent of payment are
    20/50/100/150 percent of the margin, so the cap
    can exceed the whole margin. Stacked indicators
    multiply exposure: with an assumed trigger
    probability of 0.2 per indicator, at least one of
    an assumed 5 indicators deducts about 67.232
    percent of periods, and separate assumed caps of
    15 percent stack to 75 percent, while a shared
    cap lets the first indicator saturate the rest.
    No value states any real target, rate, cap,
    margin, noise or indicator set.
    """
    import math as _math
    for v in assumed_shortfalls_pp:
        if v < 0.0:
            raise ValueError("shortfall must be >= 0")
    for r in assumed_deduction_rates + (
            assumed_reference_rate,):
        if r <= 0.0:
            raise ValueError("rate must be > 0")
    for c in assumed_caps_percent + (
            assumed_reference_cap_percent,):
        if not 0.0 < c <= 100.0:
            raise ValueError("cap must be in (0, 100]")
    if assumed_deadband_pp < 0.0:
        raise ValueError("deadband must be >= 0")
    for sig in assumed_measurement_sigmas_pp + (
            assumed_monthly_sigma_pp,):
        if sig < 0.0:
            raise ValueError("sigma must be >= 0")
    if assumed_margin_percent <= 0.0:
        raise ValueError("margin must be > 0")
    for n in assumed_kpi_counts:
        if n < 1:
            raise ValueError("kpi count must be >= 1")
    if not 0.0 <= assumed_kpi_trigger_probability <= 1.0:
        raise ValueError("probability must be in [0, 1]")
    for m in assumed_window_months:
        if m < 1:
            raise ValueError("window must be >= 1")

    rate = assumed_reference_rate
    cap = assumed_reference_cap_percent

    def deduction(shortfall, r=rate, c=cap, deadband=0.0):
        return round(min(
            c, r * max(0.0, shortfall - deadband)), 6)

    def false_deduction(sigma):
        return round(
            rate * sigma / _math.sqrt(2.0 * _math.pi), 6)

    return {"performance_payment_deduction": {
        "deduction_percent_of_payment": {
            f"shortfall_pp_{s:g}": deduction(s)
            for s in assumed_shortfalls_pp},
        "deduction_with_deadband_percent_of_payment": {
            f"shortfall_pp_{s:g}": deduction(
                s, deadband=assumed_deadband_pp)
            for s in assumed_shortfalls_pp},
        "saturation_shortfall_pp": {
            f"cap_{c:g}": {
                f"rate_{r:g}": round(c / r, 6)
                for r in assumed_deduction_rates}
            for c in assumed_caps_percent},
        "expected_false_deduction_percent_of_payment": {
            f"sigma_pp_{sig:g}": false_deduction(sig)
            for sig in assumed_measurement_sigmas_pp},
        "p95_false_deduction_percent_of_payment": {
            f"sigma_pp_{sig:g}": round(
                min(cap, rate * 1.644854 * sig), 6)
            for sig in assumed_measurement_sigmas_pp},
        "window_expected_false_deduction_percent": {
            f"months_{m:g}": false_deduction(
                assumed_monthly_sigma_pp / _math.sqrt(m))
            for m in assumed_window_months},
        "deduction_as_percent_of_margin": {
            f"shortfall_pp_{s:g}": round(
                100.0 * deduction(s)
                / assumed_margin_percent, 6)
            for s in assumed_shortfalls_pp},
        "any_kpi_deducts_percent_of_periods": {
            f"kpis_{n:g}": round(100.0 * (
                1.0 - (1.0
                       - assumed_kpi_trigger_probability)
                ** n), 6)
            for n in assumed_kpi_counts},
        "stacked_cap_percent_of_payment": {
            f"kpis_{n:g}": round(min(100.0, n * cap), 6)
            for n in assumed_kpi_counts},
    }}



def retention_holdback_sensitivity(
    assumed_retention_rates_percent: tuple[float, ...] = (
        2.5, 5.0, 10.0),
    assumed_caps_percent: tuple[float, ...] = (
        2.5, 5.0, 10.0),
    assumed_reference_rate_percent: float = 5.0,
    assumed_reference_cap_percent: float = 5.0,
    assumed_construction_years: float = 2.0,
    assumed_defect_period_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0),
    assumed_cost_of_capital_percent: float = 10.0,
    assumed_defect_cost_means_percent: tuple[float, ...] = (
        1.0, 3.0, 5.0),
    assumed_reference_defect_mean_percent: float = 3.0,
    assumed_discovery_latency_means_years: tuple[float, ...] = (
        1.0, 2.0, 5.0),
    assumed_reference_latency_mean_years: float = 2.0,
    assumed_margin_percent: float = 10.0,
    assumed_release_delay_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
) -> dict[str, object]:
    """Retention holdback: held cash is not coverage.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, defect or release rule.
    Retention withholds an assumed rate percent of
    each payment up to an assumed cap percent of the
    contract. The cap is reached at progress cap/rate
    when cap <= rate, and never when cap > rate: an
    assumed rate of 5 with an assumed cap of 5 reaches
    the cap only at 100 percent progress, an assumed
    rate of 10 with an assumed cap of 5 at 50 percent,
    and an assumed rate of 2.5 with an assumed cap of
    5 never holds more than 2.5 percent. Financing
    the held balance is priced in: an assumed retained
    5 percent held an assumed 1/2/5 years beyond
    completion at an assumed cost of capital of
    10 percent a year costs about 0.5/1.05/3.053
    percent of the contract, and an assumed 10 percent
    held an assumed 2 years about 2.1 percent. With
    assumed uniform payments over an assumed 2-year
    build at the assumed reference rate and cap, the
    balance integral is about 10/15 percent-years for
    full release after an assumed defect period of
    1/2 years (about 7.5/10 with half released at
    completion), a simple financing cost of about
    1.0/1.5 percent of the contract at the assumed
    cost of capital. Coverage is thinner than the
    balance: with assumed exponential defect cost of
    mean 3 percent of the contract, an assumed
    retention of 2.5/5/10 percent is exceeded with
    probability about 43.460/18.888/3.567 percent and
    leaves expected uncovered defect cost of about
    1.304/0.567/0.107 percent. Timing thins it
    further: with assumed exponential discovery
    latency of mean 2 years, about 60.653/36.788/
    8.209 percent of defects are discovered only
    after an assumed release at 1/2/5 years, so the
    expected covered defect cost at the assumed
    reference values is only about 0.957/1.538/2.234
    percent against an assumed mean defect cost of
    3 percent. Against an assumed margin of
    10 percent, an assumed retention of 2.5/5/10
    percent holds 25/50/100 percent of the whole
    margin. Administrative release delay is not free:
    an assumed extra 1/3/6/12 months on an assumed
    retained 5 percent costs about 0.040/0.121/0.244/
    0.5 percent of the contract at the assumed cost
    of capital. No value states any real rate, cap,
    defect cost, latency, margin or release practice.
    """
    import math as _math
    for r in assumed_retention_rates_percent + (
            assumed_reference_rate_percent,):
        if not 0.0 < r <= 100.0:
            raise ValueError("rate must be in (0, 100]")
    for c in assumed_caps_percent + (
            assumed_reference_cap_percent,):
        if not 0.0 < c <= 100.0:
            raise ValueError("cap must be in (0, 100]")
    if assumed_construction_years <= 0.0:
        raise ValueError("construction must be > 0")
    for d in assumed_defect_period_years:
        if d < 0.0:
            raise ValueError("defect period must be >= 0")
    if assumed_cost_of_capital_percent < 0.0:
        raise ValueError("cost of capital must be >= 0")
    for m in assumed_defect_cost_means_percent + (
            assumed_reference_defect_mean_percent,):
        if m <= 0.0:
            raise ValueError("defect mean must be > 0")
    for lat in assumed_discovery_latency_means_years + (
            assumed_reference_latency_mean_years,):
        if lat <= 0.0:
            raise ValueError("latency mean must be > 0")
    if assumed_margin_percent <= 0.0:
        raise ValueError("margin must be > 0")
    for mo in assumed_release_delay_months:
        if mo < 0.0:
            raise ValueError("delay must be >= 0")

    rate = assumed_reference_rate_percent
    cap = assumed_reference_cap_percent
    i = assumed_cost_of_capital_percent / 100.0
    final_balance = min(rate, cap)
    if cap <= rate:
        reach = cap / rate
        build_integral = assumed_construction_years * (
            0.5 * cap * reach + cap * (1.0 - reach))
    else:
        build_integral = (
            assumed_construction_years * rate / 2.0)
    mean = assumed_reference_defect_mean_percent
    covered = mean * (1.0 - _math.exp(-final_balance / mean))

    return {"retention_holdback": {
        "cap_reached_at_progress_percent": {
            f"rate_{r:g}": {
                f"cap_{c:g}": (
                    round(100.0 * c / r, 6) if c <= r
                    else None)
                for c in assumed_caps_percent}
            for r in assumed_retention_rates_percent},
        "max_retained_percent_of_contract": {
            f"rate_{r:g}": {
                f"cap_{c:g}": round(min(r, c), 6)
                for c in assumed_caps_percent}
            for r in assumed_retention_rates_percent},
        "financing_cost_percent_of_contract": {
            f"retained_{c:g}": {
                f"years_{d:g}": round(
                    c * ((1.0 + i) ** d - 1.0), 6)
                for d in assumed_defect_period_years}
            for c in assumed_caps_percent},
        "balance_percent_years_full_release": {
            f"defect_years_{d:g}": round(
                build_integral + final_balance * d, 6)
            for d in assumed_defect_period_years},
        "balance_percent_years_half_release": {
            f"defect_years_{d:g}": round(
                build_integral + final_balance * d / 2.0, 6)
            for d in assumed_defect_period_years},
        "defect_exceeds_retention_percent": {
            f"mean_{m:g}": {
                f"retained_{c:g}": round(
                    100.0 * _math.exp(-c / m), 6)
                for c in assumed_caps_percent}
            for m in assumed_defect_cost_means_percent},
        "expected_uncovered_defect_percent": {
            f"mean_{m:g}": {
                f"retained_{c:g}": round(
                    m * _math.exp(-c / m), 6)
                for c in assumed_caps_percent}
            for m in assumed_defect_cost_means_percent},
        "discovered_after_release_percent": {
            f"latency_mean_{lat:g}": {
                f"release_years_{d:g}": round(
                    100.0 * _math.exp(-d / lat), 6)
                for d in assumed_defect_period_years}
            for lat in assumed_discovery_latency_means_years},
        "effective_expected_covered_defect_percent": {
            f"release_years_{d:g}": round(covered * (
                1.0 - _math.exp(
                    -d
                    / assumed_reference_latency_mean_years)),
                6)
            for d in assumed_defect_period_years},
        "retention_as_percent_of_margin": {
            f"retained_{c:g}": round(
                100.0 * c / assumed_margin_percent, 6)
            for c in assumed_caps_percent},
        "release_delay_cost_percent_of_contract": {
            f"months_{mo:g}": round(final_balance * (
                (1.0 + i) ** (mo / 12.0) - 1.0), 6)
            for mo in assumed_release_delay_months},
    }}

def termination_transition_sensitivity(
    assumed_notice_months: tuple[float, ...] = (
        3.0, 6.0, 12.0, 18.0, 24.0),
    assumed_replacement_lead_means_months: tuple[float, ...] = (
        6.0, 12.0, 18.0),
    assumed_reference_lead_mean_months: float = 12.0,
    assumed_staff_attrition_percent_month: tuple[float, ...] = (
        2.0, 5.0, 10.0),
    assumed_transition_months: tuple[float, ...] = (
        3.0, 6.0, 12.0),
    assumed_contract_terms_years: tuple[float, ...] = (
        5.0, 10.0, 20.0),
    assumed_exit_years: tuple[float, ...] = (
        1.0, 2.0, 5.0),
    assumed_handover_items: tuple[float, ...] = (
        50.0, 200.0, 1000.0),
    assumed_item_missing_percent: tuple[float, ...] = (
        0.1, 1.0),
    assumed_overlap_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
) -> dict[str, object]:
    """Termination transition: an exit clause is not continuity.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, notice rule or supplier.
    A replacement assumed to need an exponential lead
    time of mean 12 months is ready within an assumed
    notice of 3/6/12/24 months with probability about
    22.120/39.347/63.212/86.466 percent, and the
    expected uncovered gap after notice expires is
    about 9.346/7.278/4.415/1.624 months; with an
    assumed lead mean of 18 months even an assumed
    24-month notice leaves about 4.745 expected gap
    months. People leave during the window: assumed
    key-staff attrition of 5 percent a month leaves
    about 85.737/73.509/54.036 percent after an
    assumed 3/6/12 months, and 10 percent a month
    leaves about 28.243 percent after 12. Early exit
    is priced by what is unamortized: straight-line
    over an assumed 10-year term, exit at an assumed
    1/2/5 years leaves about 90/80/50 percent of the
    assumed capital unrecovered (75 percent at
    5 years on an assumed 20-year term). Handover
    completeness multiplies down: an assumed 200
    items each missing with assumed probability
    1 percent are all present only about 13.398
    percent of the time, with 2 expected missing,
    and an assumed 1000 items at an assumed
    0.1 percent are complete only about 36.770
    percent of the time. Dual running is the price
    of overlap: an assumed 1/3/6/12 months of full
    overlap costs about 8.333/25/50/100 percent of
    a year of service. No value states any real
    notice period, lead time, attrition, term,
    handover or overlap practice.
    """
    import math as _math
    for n in assumed_notice_months:
        if n < 0.0:
            raise ValueError("notice must be >= 0")
    for lead in assumed_replacement_lead_means_months + (
            assumed_reference_lead_mean_months,):
        if lead <= 0.0:
            raise ValueError("lead mean must be > 0")
    for a in assumed_staff_attrition_percent_month:
        if not 0.0 <= a < 100.0:
            raise ValueError("attrition must be in [0, 100)")
    for m in assumed_transition_months + assumed_overlap_months:
        if m < 0.0:
            raise ValueError("months must be >= 0")
    for t in assumed_contract_terms_years:
        if t <= 0.0:
            raise ValueError("term must be > 0")
    for y in assumed_exit_years:
        if y < 0.0:
            raise ValueError("exit year must be >= 0")
    for items in assumed_handover_items:
        if items <= 0.0:
            raise ValueError("items must be > 0")
    for p in assumed_item_missing_percent:
        if not 0.0 <= p < 100.0:
            raise ValueError("missing must be in [0, 100)")

    return {"termination_transition": {
        "replacement_ready_percent": {
            f"lead_mean_{lead:g}": {
                f"notice_months_{n:g}": round(
                    100.0 * (1.0 - _math.exp(-n / lead)), 6)
                for n in assumed_notice_months}
            for lead in assumed_replacement_lead_means_months},
        "expected_gap_months": {
            f"lead_mean_{lead:g}": {
                f"notice_months_{n:g}": round(
                    lead * _math.exp(-n / lead), 6)
                for n in assumed_notice_months}
            for lead in assumed_replacement_lead_means_months},
        "key_staff_remaining_percent": {
            f"attrition_{a:g}": {
                f"months_{m:g}": round(
                    100.0 * (1.0 - a / 100.0) ** m, 6)
                for m in assumed_transition_months}
            for a in assumed_staff_attrition_percent_month},
        "unamortized_capital_percent": {
            f"term_years_{t:g}": {
                f"exit_year_{y:g}": round(
                    100.0 * max(0.0, 1.0 - y / t), 6)
                for y in assumed_exit_years}
            for t in assumed_contract_terms_years},
        "handover_complete_percent": {
            f"items_{items:g}": {
                f"missing_{p:g}": round(
                    100.0 * (1.0 - p / 100.0) ** items, 6)
                for p in assumed_item_missing_percent}
            for items in assumed_handover_items},
        "expected_missing_items": {
            f"items_{items:g}": {
                f"missing_{p:g}": round(
                    items * p / 100.0, 6)
                for p in assumed_item_missing_percent}
            for items in assumed_handover_items},
        "dual_running_cost_percent_of_service_year": {
            f"overlap_months_{m:g}": round(
                100.0 * m / 12.0, 6)
            for m in assumed_overlap_months},
    }}


def escrow_deposit_sensitivity(
    assumed_deposit_intervals_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
    assumed_releases_per_month: tuple[float, ...] = (
        0.5, 1.0, 2.0, 4.0),
    assumed_reference_releases_per_month: float = 2.0,
    assumed_deposit_items: tuple[float, ...] = (
        20.0, 50.0, 100.0),
    assumed_item_present_percent: tuple[float, ...] = (
        99.0, 99.5, 99.9),
    assumed_defective_deposit_percent: tuple[float, ...] = (
        10.0, 30.0, 50.0),
    assumed_verification_detection_percent: tuple[float, ...] = (
        0.0, 50.0, 90.0, 99.0),
    assumed_versions_kept: tuple[float, ...] = (
        1.0, 2.0, 3.0, 5.0),
    assumed_scope_share_percent: tuple[float, ...] = (
        50.0, 80.0, 95.0, 100.0),
    assumed_release_latency_means_months: tuple[float, ...] = (
        1.0, 3.0, 6.0),
    assumed_release_deadlines_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
    assumed_cost_per_deposit_percent: tuple[float, ...] = (
        0.05, 0.1, 0.25),
) -> dict[str, object]:
    """Escrow deposit: a sealed box is not a rebuild.

    Exact arithmetic on assumed premises, not a claim
    about any real escrow, supplier or deposit rule.
    Staleness is releases times age: at an assumed
    2 releases a month, an assumed deposit interval
    of 1/3/6/12 months leaves on average about
    1/3/6/12 releases undeposited when failure
    strikes at a uniform moment, and twice that in
    the worst case -- an annual deposit against
    monthly change is a museum. Completeness
    multiplies down: an assumed 50 deposit items
    each present with assumed probability 99 percent
    are all present only about 60.501 percent of
    the time (an assumed 100 items, about
    36.603 percent), with 0.5/1.0 expected missing.
    An unverified deposit is usable only if it was
    never defective: an assumed defective rate of
    30 percent leaves about 70 percent usable with
    no verification, about 85/97/99.7 percent when
    verification detects an assumed 50/90/99 percent
    of defects; keeping assumed 1/2/3/5 versions
    instead gives at least one good deposit about
    70/91/97.3/99.757 percent of the time, at the
    price of rebuilding from an older version.
    Scope caps everything: multiplying assumed
    scope share by the assumed reference
    completeness and verified usability, even an
    assumed 100 percent scope reads about
    58.686 percent effective, and an assumed
    80 percent scope about 46.948 percent -- what
    was never deposited cannot be released.
    Release itself takes time: an assumed
    exponential release latency of mean 3 months
    lands within an assumed 1/3/6-month deadline
    only about 28.347/63.212/86.466 percent of the
    time. Freshness is bought by the deposit: an
    assumed cost of 0.1 percent of the contract per
    deposit costs about 1.2/0.4/0.2/0.1 percent a
    year at assumed intervals of 1/3/6/12 months.
    No value states any real deposit interval,
    completeness, defect rate or release practice.
    """
    import math as _math
    for d in assumed_deposit_intervals_months:
        if d <= 0.0:
            raise ValueError("interval must be > 0")
    for r in assumed_releases_per_month + (
            assumed_reference_releases_per_month,):
        if r < 0.0:
            raise ValueError("releases must be >= 0")
    for items in assumed_deposit_items:
        if items <= 0.0:
            raise ValueError("items must be > 0")
    for p in assumed_item_present_percent:
        if not 0.0 < p <= 100.0:
            raise ValueError("present must be in (0, 100]")
    for q in assumed_defective_deposit_percent:
        if not 0.0 <= q < 100.0:
            raise ValueError("defective must be in [0, 100)")
    for d in assumed_verification_detection_percent:
        if not 0.0 <= d <= 100.0:
            raise ValueError("detection must be in [0, 100]")
    for k in assumed_versions_kept:
        if k < 1.0:
            raise ValueError("versions kept must be >= 1")
    for s in assumed_scope_share_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope must be in [0, 100]")
    for mean in assumed_release_latency_means_months:
        if mean <= 0.0:
            raise ValueError("latency mean must be > 0")
    for dl in assumed_release_deadlines_months:
        if dl < 0.0:
            raise ValueError("deadline must be >= 0")
    for c in assumed_cost_per_deposit_percent:
        if c < 0.0:
            raise ValueError("cost must be >= 0")

    reference_complete = 0.99 ** 50.0
    reference_usable = 1.0 - 0.30 * (1.0 - 0.90)
    return {"escrow_deposit": {
        "expected_missing_releases": {
            f"interval_months_{d:g}": {
                f"releases_per_month_{r:g}": round(
                    r * d / 2.0, 6)
                for r in assumed_releases_per_month}
            for d in assumed_deposit_intervals_months},
        "worst_missing_releases": {
            f"interval_months_{d:g}": round(
                assumed_reference_releases_per_month * d, 6)
            for d in assumed_deposit_intervals_months},
        "deposit_complete_percent": {
            f"items_{items:g}": {
                f"present_{p:g}": round(
                    100.0 * (p / 100.0) ** items, 6)
                for p in assumed_item_present_percent}
            for items in assumed_deposit_items},
        "expected_missing_items": {
            f"items_{items:g}": {
                f"present_{p:g}": round(
                    items * (1.0 - p / 100.0), 6)
                for p in assumed_item_present_percent}
            for items in assumed_deposit_items},
        "usable_after_verification_percent": {
            f"defective_{q:g}": {
                f"detection_{d:g}": round(
                    100.0 * (1.0 - (q / 100.0)
                             * (1.0 - d / 100.0)), 6)
                for d in
                assumed_verification_detection_percent}
            for q in assumed_defective_deposit_percent},
        "at_least_one_good_percent": {
            f"defective_{q:g}": {
                f"versions_{k:g}": round(
                    100.0 * (1.0 - (q / 100.0) ** k), 6)
                for k in assumed_versions_kept}
            for q in assumed_defective_deposit_percent},
        "effective_coverage_percent": {
            f"scope_{s:g}": round(
                s * reference_complete
                * reference_usable, 6)
            for s in assumed_scope_share_percent},
        "release_within_deadline_percent": {
            f"latency_mean_{mean:g}": {
                f"deadline_months_{dl:g}": round(
                    100.0 * (1.0 - _math.exp(-dl / mean)), 6)
                for dl in assumed_release_deadlines_months}
            for mean in assumed_release_latency_means_months},
        "expected_release_excess_months": {
            f"latency_mean_{mean:g}": {
                f"deadline_months_{dl:g}": round(
                    mean * _math.exp(-dl / mean), 6)
                for dl in assumed_release_deadlines_months}
            for mean in assumed_release_latency_means_months},
        "annual_cost_percent_of_contract": {
            f"cost_per_deposit_{c:g}": {
                f"interval_months_{d:g}": round(
                    12.0 / d * c, 6)
                for d in assumed_deposit_intervals_months}
            for c in assumed_cost_per_deposit_percent},
    }}



def step_in_rights_sensitivity(
    assumed_detection_delays_days: tuple[float, ...] = (
        1.0, 7.0, 30.0),
    assumed_cure_periods_days: tuple[float, ...] = (
        0.0, 15.0, 30.0, 60.0),
    assumed_cure_means_days: tuple[float, ...] = (
        15.0, 30.0, 60.0),
    assumed_readiness_items: tuple[float, ...] = (
        5.0, 10.0, 20.0),
    assumed_item_ready_percent: tuple[float, ...] = (
        90.0, 95.0, 99.0),
    assumed_mobilization_means_days: tuple[float, ...] = (
        3.0, 7.0, 14.0),
    assumed_mobilization_deadlines_days: tuple[float, ...] = (
        2.0, 7.0, 14.0, 30.0),
    assumed_scope_share_percent: tuple[float, ...] = (
        50.0, 80.0, 95.0, 100.0),
    assumed_readiness_half_lives_months: tuple[float, ...] = (
        3.0, 6.0, 12.0),
    assumed_exercise_intervals_months: tuple[float, ...] = (
        3.0, 6.0, 12.0, 24.0),
    assumed_standby_costs_percent_year: tuple[float, ...] = (
        0.5, 1.0, 2.0),
    assumed_losses_avoided_percent: tuple[float, ...] = (
        10.0, 25.0, 50.0),
    assumed_recovery_means_days: tuple[float, ...] = (
        30.0, 60.0, 120.0),
    assumed_duration_caps_days: tuple[float, ...] = (
        30.0, 90.0, 180.0, 365.0),
) -> dict[str, object]:
    """Step-in rights: a right to take over is not a team.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, operator or step-in rule.
    Exposure before step-in can even start is detection
    delay plus cure period: an assumed detection delay
    of 7 days with an assumed cure period of 0/15/30/60
    days leaves about 7/22/37/67 days of failing
    service before the right is exercisable, and an
    assumed 30-day detection delay with an assumed
    60-day cure period leaves about 90. The cure period
    buys recovery only probabilistically: an assumed
    exponential cure of mean 30 days lands within an
    assumed 15/30/60/90-day cure period only about
    39.347/63.212/86.466/95.021 percent of the time,
    with expected excess of about 18.196/11.036/4.06/
    1.494 days beyond it. Readiness multiplies down:
    an assumed 10 readiness items (people, credentials,
    access, spares, data) each ready with assumed
    probability 95 percent are all ready only about
    59.874 percent of the time, with 0.5 expected
    missing, and an assumed 20 items at an assumed
    95 percent only about 35.849 percent. Mobilization
    takes time: an assumed exponential mobilization of
    mean 7 days lands within an assumed 2/7/14/30-day
    deadline only about 24.852/63.212/86.466/98.624
    percent of the time. Scope caps everything:
    multiplying assumed scope share by the assumed
    reference readiness and mobilization, even an
    assumed 100 percent scope reads about 37.847
    percent effective, and an assumed 80 percent scope
    about 30.278 percent. Readiness decays between
    exercises: with an assumed readiness half-life of
    6 months, exercising every assumed 3/6/12/24 months
    keeps average readiness about 84.511/72.135/54.101/
    33.813 percent and end-of-interval readiness about
    70.711/50/25/6.25 percent. Standby is not free: an
    assumed standby cost of 1 percent of the contract a
    year breaks even against an assumed avoided loss of
    10/25/50 percent only if the annual event
    probability reaches about 10/4/2 percent. A duration
    cap can expire before recovery: an assumed
    exponential recovery of mean 60 days lands within an
    assumed 30/90/180/365-day cap only about 39.347/
    77.687/95.021/99.772 percent of the time. No value
    states any real detection delay, cure practice,
    readiness, mobilization or recovery.
    """
    import math as _math
    for d in assumed_detection_delays_days:
        if d < 0.0:
            raise ValueError("detection delay must be >= 0")
    for c in assumed_cure_periods_days:
        if c < 0.0:
            raise ValueError("cure period must be >= 0")
    for mean in assumed_cure_means_days:
        if mean <= 0.0:
            raise ValueError("cure mean must be > 0")
    for items in assumed_readiness_items:
        if items <= 0.0:
            raise ValueError("items must be > 0")
    for p in assumed_item_ready_percent:
        if not 0.0 < p <= 100.0:
            raise ValueError("ready must be in (0, 100]")
    for mean in assumed_mobilization_means_days:
        if mean <= 0.0:
            raise ValueError("mobilization mean must be > 0")
    for dl in assumed_mobilization_deadlines_days:
        if dl < 0.0:
            raise ValueError("deadline must be >= 0")
    for s in assumed_scope_share_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope must be in [0, 100]")
    for h in assumed_readiness_half_lives_months:
        if h <= 0.0:
            raise ValueError("half-life must be > 0")
    for i in assumed_exercise_intervals_months:
        if i <= 0.0:
            raise ValueError("exercise interval must be > 0")
    for c in assumed_standby_costs_percent_year:
        if c < 0.0:
            raise ValueError("standby cost must be >= 0")
    for loss in assumed_losses_avoided_percent:
        if loss <= 0.0:
            raise ValueError("loss avoided must be > 0")
    for mean in assumed_recovery_means_days:
        if mean <= 0.0:
            raise ValueError("recovery mean must be > 0")
    for cap in assumed_duration_caps_days:
        if cap < 0.0:
            raise ValueError("duration cap must be >= 0")

    reference_ready = 0.95 ** 10.0
    reference_mobilized = 1.0 - _math.exp(-7.0 / 7.0)
    return {"step_in_rights": {
        "exposure_before_step_in_days": {
            f"detection_days_{d:g}": {
                f"cure_days_{c:g}": round(d + c, 6)
                for c in assumed_cure_periods_days}
            for d in assumed_detection_delays_days},
        "cure_within_period_percent": {
            f"cure_mean_{mean:g}": {
                f"cure_days_{c:g}": round(
                    100.0 * (1.0 - _math.exp(-c / mean)), 6)
                for c in assumed_cure_periods_days[1:]}
            for mean in assumed_cure_means_days},
        "expected_cure_excess_days": {
            f"cure_mean_{mean:g}": {
                f"cure_days_{c:g}": round(
                    mean * _math.exp(-c / mean), 6)
                for c in assumed_cure_periods_days[1:]}
            for mean in assumed_cure_means_days},
        "all_ready_percent": {
            f"items_{items:g}": {
                f"ready_{p:g}": round(
                    100.0 * (p / 100.0) ** items, 6)
                for p in assumed_item_ready_percent}
            for items in assumed_readiness_items},
        "expected_missing_items": {
            f"items_{items:g}": {
                f"ready_{p:g}": round(
                    items * (1.0 - p / 100.0), 6)
                for p in assumed_item_ready_percent}
            for items in assumed_readiness_items},
        "mobilized_within_deadline_percent": {
            f"mobilization_mean_{mean:g}": {
                f"deadline_days_{dl:g}": round(
                    100.0 * (1.0 - _math.exp(-dl / mean)), 6)
                for dl in
                assumed_mobilization_deadlines_days}
            for mean in assumed_mobilization_means_days},
        "effective_coverage_percent": {
            f"scope_{s:g}": round(
                s * reference_ready
                * reference_mobilized, 6)
            for s in assumed_scope_share_percent},
        "average_readiness_percent": {
            f"half_life_months_{h:g}": {
                f"exercise_months_{i:g}": round(
                    100.0 * (h / (i * _math.log(2.0)))
                    * (1.0 - 2.0 ** (-i / h)), 6)
                for i in assumed_exercise_intervals_months}
            for h in assumed_readiness_half_lives_months},
        "end_of_interval_readiness_percent": {
            f"half_life_months_{h:g}": {
                f"exercise_months_{i:g}": round(
                    100.0 * 2.0 ** (-i / h), 6)
                for i in assumed_exercise_intervals_months}
            for h in assumed_readiness_half_lives_months},
        "standby_breakeven_event_percent_year": {
            f"standby_cost_{c:g}": {
                f"loss_avoided_{loss:g}": round(
                    100.0 * c / loss, 6)
                for loss in assumed_losses_avoided_percent}
            for c in assumed_standby_costs_percent_year},
        "recovery_within_cap_percent": {
            f"recovery_mean_{mean:g}": {
                f"cap_days_{cap:g}": round(
                    100.0 * (1.0 - _math.exp(-cap / mean)), 6)
                for cap in assumed_duration_caps_days}
            for mean in assumed_recovery_means_days},
        "expected_recovery_excess_days": {
            f"recovery_mean_{mean:g}": {
                f"cap_days_{cap:g}": round(
                    mean * _math.exp(-cap / mean), 6)
                for cap in assumed_duration_caps_days}
            for mean in assumed_recovery_means_days},
    }}


def liability_cap_sensitivity(
    assumed_caps_percent: tuple[float, ...] = (
        5.0, 10.0, 25.0, 50.0, 100.0),
    assumed_losses_percent: tuple[float, ...] = (
        10.0, 25.0, 50.0, 100.0),
    assumed_claim_counts: tuple[float, ...] = (
        1.0, 3.0, 5.0, 10.0),
    assumed_carveout_shares_percent: tuple[float, ...] = (
        0.0, 10.0, 25.0, 50.0),
    assumed_insurance_limits_percent: tuple[float, ...] = (
        0.0, 25.0, 50.0),
    assumed_insurance_deductibles_percent: tuple[float, ...] = (
        10.0, 15.0, 25.0),
    assumed_loss_means_percent: tuple[float, ...] = (
        10.0, 25.0, 50.0),
    assumed_annual_fees_percent: tuple[float, ...] = (
        10.0, 20.0, 50.0),
    assumed_margins_percent: tuple[float, ...] = (
        5.0, 10.0, 20.0),
    assumed_claim_latency_means_years: tuple[float, ...] = (
        1.0, 2.0, 5.0),
    assumed_survival_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_collectability_percent: tuple[float, ...] = (
        80.0, 95.0, 100.0),
) -> dict[str, object]:
    """Liability cap: a liability cap is not a loss cap.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, operator or liability rule.
    Recovery is min(cap, loss): an assumed cap of
    10 percent of the contract covers 100/40/20/10
    percent of an assumed loss of 10/25/50/100 percent,
    leaving 0/15/40/90 percent of the contract
    uncovered -- the cap limits what is paid, never
    what is lost. Per-claim and aggregate caps differ
    by the claim count: an assumed per-claim cap of
    10 percent exposes 10/30/50/100 percent across an
    assumed 1/3/5/10 claims, against 10 percent under
    an aggregate cap. Carve-outs move loss outside the
    cap: with an assumed loss of 100 percent and an
    assumed cap of 10 percent, an assumed carve-out
    share of 0/10/25/50 percent of the loss recovers
    10/20/35/60 percent, so the carve-out list is part
    of the cap. An insurance tower above the cap can
    still leave a gap: an assumed cap of 10 percent
    plus assumed insurance of limit 25 percent above
    an assumed deductible of 15 percent recovers
    20/35/35 percent of an assumed loss of 25/50/100
    percent (80/70/35 percent coverage), because the
    band between cap and deductible is nobody's layer.
    Against a loss distribution the cap binds often:
    an assumed exponential loss of mean 25 percent
    exceeds an assumed cap of 5/10/25/50 percent about
    81.873/67.032/36.788/13.534 percent of the time,
    with expected recovery about 4.532/8.242/15.803/
    21.617 percent and expected uncovered about
    20.468/16.758/9.197/3.383 percent. A cap is also
    measured in time: an assumed cap of 10/25/50/100
    percent is 0.5/1.25/2.5/5 years of assumed annual
    fees of 20 percent, or 1/2.5/5/10 years of assumed
    margin of 10 percent. Survival periods expire
    before latent claims arrive: an assumed
    exponential claim latency of mean 2 years lands
    within an assumed survival of 0.5/1/2/5/10 years
    only about 22.120/39.347/63.212/91.792/99.326
    percent of the time. Effective coverage multiplies
    down: nominal coverage of an assumed 50 percent
    loss by an assumed 10 percent cap is 20 percent,
    and times assumed survival capture of about
    63.212 percent and assumed collectability of
    95 percent it reads about 12.010 percent effective.
    No value states any real cap, loss, carve-out,
    insurance or claim latency.
    """
    import math as _math
    for c in assumed_caps_percent:
        if c < 0.0:
            raise ValueError("cap must be >= 0")
    for loss in assumed_losses_percent:
        if loss <= 0.0:
            raise ValueError("loss must be > 0")
    for n in assumed_claim_counts:
        if n <= 0.0:
            raise ValueError("claims must be > 0")
    for s in assumed_carveout_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("carve-out must be in [0, 100]")
    for limit in assumed_insurance_limits_percent:
        if limit < 0.0:
            raise ValueError("insurance limit must be >= 0")
    for d in assumed_insurance_deductibles_percent:
        if d < 0.0:
            raise ValueError("deductible must be >= 0")
    for mean in assumed_loss_means_percent:
        if mean <= 0.0:
            raise ValueError("loss mean must be > 0")
    for fee in assumed_annual_fees_percent:
        if fee <= 0.0:
            raise ValueError("annual fees must be > 0")
    for m in assumed_margins_percent:
        if m <= 0.0:
            raise ValueError("margin must be > 0")
    for mean in assumed_claim_latency_means_years:
        if mean <= 0.0:
            raise ValueError("latency mean must be > 0")
    for y in assumed_survival_years:
        if y < 0.0:
            raise ValueError("survival must be >= 0")
    for p in assumed_collectability_percent:
        if not 0.0 <= p <= 100.0:
            raise ValueError("collectability in [0, 100]")

    reference_survival = 1.0 - _math.exp(-2.0 / 2.0)
    return {"liability_cap": {
        "recovery_percent_of_contract": {
            f"cap_{c:g}": {
                f"loss_{loss:g}": round(min(c, loss), 6)
                for loss in assumed_losses_percent}
            for c in assumed_caps_percent},
        "coverage_percent": {
            f"cap_{c:g}": {
                f"loss_{loss:g}": round(
                    100.0 * min(c, loss) / loss, 6)
                for loss in assumed_losses_percent}
            for c in assumed_caps_percent},
        "uncovered_percent_of_contract": {
            f"cap_{c:g}": {
                f"loss_{loss:g}": round(
                    max(0.0, loss - c), 6)
                for loss in assumed_losses_percent}
            for c in assumed_caps_percent},
        "per_claim_aggregate_exposure_percent": {
            f"cap_{c:g}": {
                f"claims_{n:g}": round(n * c, 6)
                for n in assumed_claim_counts}
            for c in assumed_caps_percent},
        "carveout_recovery_percent_of_contract": {
            f"carveout_{s:g}": {
                f"loss_{loss:g}": round(
                    s / 100.0 * loss + min(
                        10.0, (1.0 - s / 100.0) * loss), 6)
                for loss in assumed_losses_percent}
            for s in assumed_carveout_shares_percent},
        "insurance_tower_recovery_percent": {
            f"deductible_{d:g}": {
                f"limit_{limit:g}": {
                    f"loss_{loss:g}": round(min(
                        loss, 10.0 + min(
                            limit, max(0.0, loss - d))), 6)
                    for loss in assumed_losses_percent}
                for limit in assumed_insurance_limits_percent}
            for d in assumed_insurance_deductibles_percent},
        "cap_binds_percent": {
            f"loss_mean_{mean:g}": {
                f"cap_{c:g}": round(
                    100.0 * _math.exp(-c / mean), 6)
                for c in assumed_caps_percent}
            for mean in assumed_loss_means_percent},
        "expected_recovery_percent": {
            f"loss_mean_{mean:g}": {
                f"cap_{c:g}": round(
                    mean * (1.0 - _math.exp(-c / mean)), 6)
                for c in assumed_caps_percent}
            for mean in assumed_loss_means_percent},
        "expected_uncovered_percent": {
            f"loss_mean_{mean:g}": {
                f"cap_{c:g}": round(
                    mean * _math.exp(-c / mean), 6)
                for c in assumed_caps_percent}
            for mean in assumed_loss_means_percent},
        "cap_years_of_fees": {
            f"annual_fees_{fee:g}": {
                f"cap_{c:g}": round(c / fee, 6)
                for c in assumed_caps_percent}
            for fee in assumed_annual_fees_percent},
        "cap_years_of_margin": {
            f"margin_{m:g}": {
                f"cap_{c:g}": round(c / m, 6)
                for c in assumed_caps_percent}
            for m in assumed_margins_percent},
        "claim_within_survival_percent": {
            f"latency_mean_{mean:g}": {
                f"survival_years_{y:g}": round(
                    100.0 * (1.0 - _math.exp(-y / mean)), 6)
                for y in assumed_survival_years}
            for mean in assumed_claim_latency_means_years},
        "effective_coverage_percent": {
            f"collectability_{p:g}": {
                f"loss_{loss:g}": round(
                    100.0 * min(10.0, loss) / loss
                    * reference_survival * p / 100.0, 6)
                for loss in assumed_losses_percent}
            for p in assumed_collectability_percent},
    }}



def force_majeure_sensitivity(
    assumed_durations_days: tuple[float, ...] = (
        7.0, 30.0, 90.0, 180.0),
    assumed_excused_shares_percent: tuple[float, ...] = (
        0.0, 25.0, 50.0, 75.0, 100.0),
    assumed_notice_means_days: tuple[float, ...] = (
        3.0, 7.0, 14.0),
    assumed_notice_deadlines_days: tuple[float, ...] = (
        2.0, 5.0, 10.0, 30.0),
    assumed_losses_percent: tuple[float, ...] = (
        25.0, 50.0, 100.0),
    assumed_mitigation_shares_percent: tuple[float, ...] = (
        0.0, 25.0, 50.0, 75.0),
    assumed_duration_means_days: tuple[float, ...] = (
        15.0, 30.0, 60.0),
    assumed_thresholds_days: tuple[float, ...] = (
        30.0, 60.0, 90.0, 180.0),
    assumed_payment_continue_shares_percent: tuple[float, ...] = (
        0.0, 50.0, 100.0),
    assumed_retained_capacity_percent: tuple[float, ...] = (
        0.0, 25.0, 50.0, 75.0),
    assumed_event_rates_per_year: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0),
    assumed_event_counts: tuple[float, ...] = (
        3.0, 6.0, 12.0),
    assumed_each_event_days: tuple[float, ...] = (
        10.0, 20.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Force majeure: an excused outage is still an outage.

    Exact arithmetic on assumed premises, not a claim
    about any real contract, event or relief rule.
    Excusing downtime does not restore it: an assumed
    30-day event with an assumed excused share of
    0/50/100 percent leaves 30/15/0 counted downtime
    days and reads about 91.781/95.890/100 percent
    measured availability over an assumed 365-day
    year, while users saw 30 days without service in
    every case. Notice deadlines forfeit relief
    probabilistically: an assumed exponential notice
    delay of mean 7 days lands within an assumed
    2/5/10/30-day deadline only about 24.852/51.046/
    76.035/98.624 percent of the time, so if late
    notice forfeits relief entirely an assumed 30-day
    event yields only about 7.456/15.314/22.810/29.587
    expected excused days. Mitigation is the only term
    that shrinks the loss itself: residual loss is
    (1 - mitigation) times loss, so an assumed loss
    of 50 percent reads 50/37.5/25/12.5 percent at an
    assumed mitigation share of 0/25/50/75 percent.
    A prolonged-event termination threshold is a tail
    probability: an assumed exponential duration of
    mean 30 days exceeds an assumed 30/60/90/180-day
    threshold about 36.788/13.534/4.979/0.248 percent
    of the time, with expected excess beyond it of
    about 11.036/4.060/1.494/0.074 days. Payment during
    the event is paid-for absence: at assumed annual
    fees of 20 percent of the contract, paying in full
    through an assumed 30/90/180-day event pays about
    1.644/4.932/9.863 percent of the contract for no
    service. Partial performance converts to equivalent
    full outage: an assumed 90-day event at assumed
    retained capacity of 0/25/50/75 percent is
    90/67.5/45/22.5 equivalent full-outage days.
    Recurrence compounds: an assumed Poisson rate of
    0.1/0.5/1/2 events a year means at least one event
    about 9.516/39.347/63.212/86.466 percent of years,
    and assumed repeated events of 20 days each reach
    60/120 cumulative days at an assumed 3/6 events
    while no single event crosses an assumed 30-day
    continuous threshold -- cumulative and continuous
    thresholds are different rights. Effective relief
    multiplies down: an assumed 100 percent excused
    share times assumed notice capture of about
    51.046 percent (mean 7 days, deadline 5 days)
    times assumed scope of 80 percent reads about
    40.837 percent effective. No value states any real
    event, duration, notice, mitigation or threshold.
    """
    import math as _math
    for d in assumed_durations_days:
        if d <= 0.0:
            raise ValueError("duration must be > 0")
    for s in assumed_excused_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("excused share in [0, 100]")
    for mean in assumed_notice_means_days:
        if mean <= 0.0:
            raise ValueError("notice mean must be > 0")
    for d in assumed_notice_deadlines_days:
        if d < 0.0:
            raise ValueError("notice deadline must be >= 0")
    for loss in assumed_losses_percent:
        if loss <= 0.0:
            raise ValueError("loss must be > 0")
    for m in assumed_mitigation_shares_percent:
        if not 0.0 <= m <= 100.0:
            raise ValueError("mitigation in [0, 100]")
    for mean in assumed_duration_means_days:
        if mean <= 0.0:
            raise ValueError("duration mean must be > 0")
    for t in assumed_thresholds_days:
        if t < 0.0:
            raise ValueError("threshold must be >= 0")
    for p in assumed_payment_continue_shares_percent:
        if not 0.0 <= p <= 100.0:
            raise ValueError("payment share in [0, 100]")
    for r in assumed_retained_capacity_percent:
        if not 0.0 <= r <= 100.0:
            raise ValueError("retained capacity in [0, 100]")
    for rate in assumed_event_rates_per_year:
        if rate < 0.0:
            raise ValueError("event rate must be >= 0")
    for n in assumed_event_counts:
        if n <= 0.0:
            raise ValueError("event count must be > 0")
    for d in assumed_each_event_days:
        if d <= 0.0:
            raise ValueError("each-event days must be > 0")
    for s in assumed_scope_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope share in [0, 100]")

    reference_notice_capture = 1.0 - _math.exp(-5.0 / 7.0)
    return {"force_majeure": {
        "excused_days": {
            f"duration_{d:g}": {
                f"excused_share_{s:g}": round(
                    d * s / 100.0, 6)
                for s in assumed_excused_shares_percent}
            for d in assumed_durations_days},
        "counted_downtime_days": {
            f"duration_{d:g}": {
                f"excused_share_{s:g}": round(
                    d * (1.0 - s / 100.0), 6)
                for s in assumed_excused_shares_percent}
            for d in assumed_durations_days},
        "measured_availability_percent": {
            f"duration_{d:g}": {
                f"excused_share_{s:g}": round(
                    100.0 * (1.0 - d * (1.0 - s / 100.0)
                             / 365.0), 6)
                for s in assumed_excused_shares_percent}
            for d in assumed_durations_days},
        "notice_within_deadline_percent": {
            f"notice_mean_{mean:g}": {
                f"deadline_days_{d:g}": round(
                    100.0 * (1.0 - _math.exp(-d / mean)), 6)
                for d in assumed_notice_deadlines_days}
            for mean in assumed_notice_means_days},
        "expected_excused_days_if_late_forfeits": {
            f"duration_{d:g}": {
                f"deadline_days_{dl:g}": round(
                    d * (1.0 - _math.exp(-dl / 7.0)), 6)
                for dl in assumed_notice_deadlines_days}
            for d in assumed_durations_days},
        "residual_loss_percent": {
            f"loss_{loss:g}": {
                f"mitigation_{m:g}": round(
                    loss * (1.0 - m / 100.0), 6)
                for m in assumed_mitigation_shares_percent}
            for loss in assumed_losses_percent},
        "duration_exceeds_threshold_percent": {
            f"duration_mean_{mean:g}": {
                f"threshold_days_{t:g}": round(
                    100.0 * _math.exp(-t / mean), 6)
                for t in assumed_thresholds_days}
            for mean in assumed_duration_means_days},
        "expected_excess_beyond_threshold_days": {
            f"duration_mean_{mean:g}": {
                f"threshold_days_{t:g}": round(
                    mean * _math.exp(-t / mean), 6)
                for t in assumed_thresholds_days}
            for mean in assumed_duration_means_days},
        "paid_for_no_service_percent_of_contract": {
            f"duration_{d:g}": {
                f"payment_share_{p:g}": round(
                    20.0 * d / 365.0 * p / 100.0, 6)
                for p in
                assumed_payment_continue_shares_percent}
            for d in assumed_durations_days},
        "equivalent_full_outage_days": {
            f"duration_{d:g}": {
                f"retained_capacity_{r:g}": round(
                    d * (1.0 - r / 100.0), 6)
                for r in assumed_retained_capacity_percent}
            for d in assumed_durations_days},
        "at_least_one_event_percent": {
            f"rate_{rate:g}": round(
                100.0 * (1.0 - _math.exp(-rate)), 6)
            for rate in assumed_event_rates_per_year},
        "cumulative_event_days": {
            f"each_days_{d:g}": {
                f"events_{n:g}": round(n * d, 6)
                for n in assumed_event_counts}
            for d in assumed_each_event_days},
        "effective_relief_percent": {
            f"scope_{scope:g}": {
                f"excused_share_{s:g}": round(
                    s * reference_notice_capture
                    * scope / 100.0, 6)
                for s in assumed_excused_shares_percent}
            for scope in assumed_scope_shares_percent},
    }}


def insurance_coverage_sensitivity(
    assumed_losses_percent: tuple[float, ...] = (
        5.0, 10.0, 25.0, 50.0, 100.0),
    assumed_deductibles_percent: tuple[float, ...] = (
        0.0, 5.0, 10.0),
    assumed_limits_percent: tuple[float, ...] = (
        10.0, 25.0, 50.0, 100.0),
    assumed_coinsurance_shares_percent: tuple[float, ...] = (
        80.0, 90.0, 100.0),
    assumed_exclusion_shares_percent: tuple[float, ...] = (
        0.0, 10.0, 25.0, 50.0),
    assumed_sublimits_percent: tuple[float, ...] = (
        5.0, 10.0, 25.0, 50.0),
    assumed_aggregate_limits_percent: tuple[float, ...] = (
        25.0, 50.0, 100.0),
    assumed_claim_sizes_percent: tuple[float, ...] = (
        10.0, 20.0, 25.0),
    assumed_claim_counts: tuple[float, ...] = (
        1.0, 2.0, 3.0, 5.0, 10.0),
    assumed_policy_periods_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_claim_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.10, 0.20),
    assumed_premiums_percent: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0),
    assumed_nonpayment_shares_percent: tuple[float, ...] = (
        0.0, 1.0, 5.0, 10.0, 25.0),
    assumed_waiting_periods_days: tuple[float, ...] = (
        0.0, 7.0, 14.0, 30.0),
    assumed_outage_durations_days: tuple[float, ...] = (
        30.0, 90.0, 180.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Insurance coverage: nominal cover is not recovery.

    Exact arithmetic on assumed premises, not a claim
    about any real policy, premium or insurer. Recovery
    is min(limit, max(0, loss - deductible)): at an
    assumed deductible of 5 percent and an assumed
    limit of 50 percent, an assumed loss of 5/10/25/
    50/100 percent recovers 0/5/20/45/50 percent
    (0/50/80/90/50 percent of the loss) -- the
    deductible erases small losses and the limit
    truncates large ones, so the same policy is
    strongest in the middle. Coinsurance scales what
    survives: an assumed insurer share of 80/90/100
    percent turns an assumed 45 percent recovery into
    36/40.5/45 percent. Exclusions shrink the covered
    loss before the deductible: an assumed exclusion
    share of 0/10/25/50 percent of an assumed 50
    percent loss recovers 45/40/32.5/20 percent
    (90/80/65/40 percent). A sublimit is a second,
    smaller limit: an assumed sublimit of 5/10/25/50
    percent caps that same recovery at 5/10/25/45
    percent. Aggregate limits erode: assumed claims
    of 20 percent against an assumed aggregate limit
    of 50 percent pay 20/20/10/0/0 percent across
    the first five assumed claims, so later claims
    can be fully insured on paper and unpaid in fact.
    Claims-made cover is a race against latency: an
    assumed exponential claim latency of mean 2 years
    lands within an assumed policy period of 0.5/1/2/
    5/10 years only about 22.120/39.347/63.212/
    91.792/99.326 percent of the time. Premium is
    priced against expected recovery, not the limit:
    an assumed exponential loss of mean 25 percent
    under an assumed deductible of 5 and limit of 50
    percent has expected recovery of about 17.698
    percent given a claim, so at assumed claim
    probabilities of 0.01/0.05/0.10/0.20 the expected
    recovery is about 0.177/0.885/1.770/3.540 percent
    a year and an assumed premium of 2 percent breaks
    even only near an assumed claim probability of
    about 11.301 percent. Non-payment multiplies down:
    an assumed 45 percent recovery at assumed
    non-payment of 0/1/5/10/25 percent collects
    45/44.55/42.75/40.5/33.75 percent. Waiting periods
    erase short outages: an assumed 30-day outage with
    an assumed waiting period of 0/7/14/30 days leaves
    30/23/16/0 covered days. Effective cover
    multiplies down: nominal coverage of 90 percent
    (assumed loss 50, deductible 5, limit 50) times
    assumed claims-made capture of about 39.347
    percent (1 year, mean latency 2 years) times
    assumed collectability of 95 percent times assumed
    scope of 80 percent reads about 26.913 percent
    effective. No value states any real policy, loss,
    premium, latency or insurer.
    """
    import math as _math
    for loss in assumed_losses_percent:
        if loss <= 0.0:
            raise ValueError("loss must be > 0")
    for d in assumed_deductibles_percent:
        if d < 0.0:
            raise ValueError("deductible must be >= 0")
    for limit in assumed_limits_percent:
        if limit <= 0.0:
            raise ValueError("limit must be > 0")
    for s in assumed_coinsurance_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("coinsurance in [0, 100]")
    for e in assumed_exclusion_shares_percent:
        if not 0.0 <= e <= 100.0:
            raise ValueError("exclusion in [0, 100]")
    for s in assumed_sublimits_percent:
        if s <= 0.0:
            raise ValueError("sublimit must be > 0")
    for limit in assumed_aggregate_limits_percent:
        if limit <= 0.0:
            raise ValueError("aggregate limit must be > 0")
    for c in assumed_claim_sizes_percent:
        if c <= 0.0:
            raise ValueError("claim size must be > 0")
    for n in assumed_claim_counts:
        if n <= 0.0:
            raise ValueError("claim count must be > 0")
    for t in assumed_policy_periods_years:
        if t < 0.0:
            raise ValueError("policy period must be >= 0")
    for p in assumed_claim_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("claim probability in [0, 1]")
    for p in assumed_premiums_percent:
        if p < 0.0:
            raise ValueError("premium must be >= 0")
    for q in assumed_nonpayment_shares_percent:
        if not 0.0 <= q <= 100.0:
            raise ValueError("non-payment in [0, 100]")
    for w in assumed_waiting_periods_days:
        if w < 0.0:
            raise ValueError("waiting period must be >= 0")
    for d in assumed_outage_durations_days:
        if d <= 0.0:
            raise ValueError("outage duration must be > 0")
    for s in assumed_scope_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def recovery(loss, deductible, limit):
        return min(limit, max(0.0, loss - deductible))

    reference_recovery = recovery(50.0, 5.0, 50.0)
    expected_recovery_given_claim = 25.0 * (
        _math.exp(-5.0 / 25.0) - _math.exp(-55.0 / 25.0))
    reference_capture = 1.0 - _math.exp(-1.0 / 2.0)
    return {"insurance_coverage": {
        "recovery_percent": {
            f"deductible_{d:g}": {
                f"limit_{limit:g}": {
                    f"loss_{loss:g}": round(
                        recovery(loss, d, limit), 6)
                    for loss in assumed_losses_percent}
                for limit in assumed_limits_percent}
            for d in assumed_deductibles_percent},
        "coverage_share_of_loss_percent": {
            f"loss_{loss:g}": round(
                100.0 * recovery(loss, 5.0, 50.0) / loss, 6)
            for loss in assumed_losses_percent},
        "coinsurance_recovery_percent": {
            f"insurer_share_{s:g}": round(
                reference_recovery * s / 100.0, 6)
            for s in assumed_coinsurance_shares_percent},
        "exclusion_recovery_percent": {
            f"exclusion_{e:g}": round(
                recovery(50.0 * (1.0 - e / 100.0),
                         5.0, 50.0), 6)
            for e in assumed_exclusion_shares_percent},
        "sublimit_recovery_percent": {
            f"sublimit_{s:g}": round(
                min(s, reference_recovery), 6)
            for s in assumed_sublimits_percent},
        "aggregate_paid_total_percent": {
            f"aggregate_limit_{limit:g}": {
                f"claim_size_{c:g}": {
                    f"claims_{n:g}": round(
                        min(limit, n * c), 6)
                    for n in assumed_claim_counts}
                for c in assumed_claim_sizes_percent}
            for limit in assumed_aggregate_limits_percent},
        "aggregate_remaining_percent": {
            f"aggregate_limit_{limit:g}": {
                f"claim_size_{c:g}": {
                    f"claims_{n:g}": round(
                        max(0.0, limit - n * c), 6)
                    for n in assumed_claim_counts}
                for c in assumed_claim_sizes_percent}
            for limit in assumed_aggregate_limits_percent},
        "claims_made_capture_percent": {
            f"policy_years_{t:g}": round(
                100.0 * (1.0 - _math.exp(-t / 2.0)), 6)
            for t in assumed_policy_periods_years},
        "expected_recovery_given_claim_percent": round(
            expected_recovery_given_claim, 6),
        "expected_annual_recovery_percent": {
            f"claim_probability_{p:g}": round(
                p * expected_recovery_given_claim, 6)
            for p in assumed_claim_probabilities},
        "breakeven_claim_probability_percent": {
            f"premium_{p:g}": round(
                100.0 * p / expected_recovery_given_claim, 6)
            for p in assumed_premiums_percent},
        "collected_recovery_percent": {
            f"nonpayment_{q:g}": round(
                reference_recovery * (1.0 - q / 100.0), 6)
            for q in assumed_nonpayment_shares_percent},
        "covered_outage_days": {
            f"outage_days_{d:g}": {
                f"waiting_days_{w:g}": round(
                    max(0.0, d - w), 6)
                for w in assumed_waiting_periods_days}
            for d in assumed_outage_durations_days},
        "effective_coverage_percent": {
            f"scope_{scope:g}": round(
                90.0 * reference_capture * 0.95
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def dispute_resolution_sensitivity(
    assumed_claims_percent: tuple[float, ...] = (
        5.0, 10.0, 25.0, 50.0),
    assumed_delays_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_discount_rates_percent: tuple[float, ...] = (
        0.0, 5.0, 10.0, 20.0),
    assumed_remaining_terms_years: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_tier_settle_probabilities: tuple[float, ...] = (
        0.3, 0.5, 0.7, 0.9),
    assumed_interim_deadlines_days: tuple[float, ...] = (
        7.0, 14.0, 30.0, 90.0),
    assumed_limitation_periods_years: tuple[float, ...] = (
        1.0, 3.0, 5.0, 10.0),
    assumed_settlement_shares_percent: tuple[float, ...] = (
        50.0, 70.0, 90.0),
    assumed_win_probabilities: tuple[float, ...] = (
        0.3, 0.5, 0.6, 0.8),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Dispute resolution: a right to dispute is not a
    remedy in time.

    Exact arithmetic on assumed premises, not a claim
    about any real court, arbitration, contract or
    claim. Delay discounts the remedy: an assumed
    claim of 25 percent paid after an assumed delay
    of 0.5/1/2/5/10 years at an assumed discount rate
    of 10 percent a year is worth about 23.837/
    22.727/20.661/15.523/9.639 percent today (about
    95.346/90.909/82.645/62.092/38.554 percent of the
    claim), and at an assumed 5-year delay an assumed
    discount rate of 0/5/10/20 percent leaves 100/
    about 78.353/62.092/40.188 percent. Assumed
    interest of 5 percent a year on the award only
    partly offsets assumed discounting at 10 percent:
    the recovered share after an assumed 1/2/5/10
    years is about 95.455/91.116/79.247/62.801
    percent. Resolution races the remaining term: an
    assumed exponential resolution time of mean 3
    years lands within an assumed remaining term of
    0.5/1/2/5/10 years only about 15.352/28.347/
    48.658/81.112/96.433 percent of the time, so a
    remedy that arrives after the contract ends is a
    different remedy. Dispute cost eats small claims:
    an assumed fixed cost of 2 percent plus an
    assumed variable cost of 10 percent of the claim
    nets 2.5/7/20.5/43 percent on an assumed claim
    of 5/10/25/50 percent (50/70/82/86 percent of the
    claim) and breaks even only above an assumed
    claim of about 2.222 percent. Escalation tiers
    compound time: assumed sequential tiers of 30/
    60/90 days cumulate to 30/90/180 days, an assumed
    settle probability of 0.3/0.5/0.7/0.9 per tier
    still sends about 34.300/12.500/2.700/0.100
    percent of disputes past all three tiers, and at
    an assumed 0.5 per tier the expected time to
    settle or exhaust the tiers is 82.5 days. Interim
    relief races the outage: an assumed exponential
    interim-decision time of mean 30 days lands
    within an assumed 7/14/30/90 days only about
    20.811/37.291/63.212/95.021 percent of the time.
    Limitation races discovery: an assumed
    exponential discovery latency of mean 2 years
    lands within an assumed limitation period of
    1/3/5/10 years about 39.347/77.687/91.792/99.326
    percent of the time. Settlement now can beat
    winning later: an assumed settlement share of
    50/70/90 percent of an assumed 25 percent claim
    pays 12.5/17.5/22.5 percent now, while litigating
    at an assumed win probability of 0.6, an assumed
    5-year delay, assumed discounting at 10 percent
    and assumed cost of 4.5 percent expects only
    about 4.814 percent. Withholding payment during
    the dispute is its own exposure: at assumed
    annual fees of 20 percent, withholding through
    an assumed 0.5/1/2/5-year dispute withholds 10/
    20/40/100 percent of the contract. Effective
    remedy multiplies down: a nominal 100 percent
    remedy times an assumed win probability of 0.6
    times an assumed present-value factor of about
    62.092 percent (5 years at 10 percent) times
    assumed collectability of 95 percent times
    assumed scope of 80 percent reads about 28.314
    percent effective. No value states any real
    dispute, delay, cost or outcome.
    """
    import math as _math
    for c in assumed_claims_percent:
        if c <= 0.0:
            raise ValueError("claim must be > 0")
    for t in assumed_delays_years:
        if t < 0.0:
            raise ValueError("delay must be >= 0")
    for r in assumed_discount_rates_percent:
        if r < 0.0:
            raise ValueError("discount rate must be >= 0")
    for t in assumed_remaining_terms_years:
        if t < 0.0:
            raise ValueError("remaining term must be >= 0")
    for p in assumed_tier_settle_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("settle probability in [0, 1]")
    for t in assumed_interim_deadlines_days:
        if t < 0.0:
            raise ValueError("interim deadline must be >= 0")
    for t in assumed_limitation_periods_years:
        if t < 0.0:
            raise ValueError("limitation period must be >= 0")
    for s in assumed_settlement_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("settlement share in [0, 100]")
    for p in assumed_win_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("win probability in [0, 1]")
    for s in assumed_scope_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope share in [0, 100]")

    reference_claim = 25.0
    reference_pv_factor = 1.10 ** -5.0
    return {"dispute_resolution": {
        "present_value_percent": {
            f"claim_{c:g}": {
                f"delay_years_{t:g}": round(
                    c * 1.10 ** -t, 6)
                for t in assumed_delays_years}
            for c in assumed_claims_percent},
        "present_value_share_percent": {
            f"delay_years_{t:g}": round(
                100.0 * 1.10 ** -t, 6)
            for t in assumed_delays_years},
        "discount_rate_share_at_5_years_percent": {
            f"discount_rate_{r:g}": round(
                100.0 * (1.0 + r / 100.0) ** -5.0, 6)
            for r in assumed_discount_rates_percent},
        "interest_offset_share_percent": {
            f"delay_years_{t:g}": round(
                100.0 * (1.05 / 1.10) ** t, 6)
            for t in assumed_delays_years},
        "resolution_within_term_percent": {
            f"remaining_years_{t:g}": round(
                100.0 * (1.0 - _math.exp(-t / 3.0)), 6)
            for t in assumed_remaining_terms_years},
        "net_after_dispute_cost_percent": {
            f"claim_{c:g}": round(0.9 * c - 2.0, 6)
            for c in assumed_claims_percent},
        "net_share_of_claim_percent": {
            f"claim_{c:g}": round(
                100.0 * (0.9 * c - 2.0) / c, 6)
            for c in assumed_claims_percent},
        "breakeven_claim_percent": round(2.0 / 0.9, 6),
        "tier_cumulative_days": {
            "tier_1": 30.0, "tier_2": 90.0,
            "tier_3": 180.0},
        "past_all_tiers_percent": {
            f"settle_probability_{p:g}": round(
                100.0 * (1.0 - p) ** 3, 6)
            for p in assumed_tier_settle_probabilities},
        "expected_tier_days_at_settle_0.5": round(
            0.5 * 30.0 + 0.25 * 90.0
            + 0.125 * 180.0 + 0.125 * 180.0, 6),
        "interim_relief_capture_percent": {
            f"deadline_days_{t:g}": round(
                100.0 * (1.0 - _math.exp(-t / 30.0)), 6)
            for t in assumed_interim_deadlines_days},
        "limitation_capture_percent": {
            f"limitation_years_{t:g}": round(
                100.0 * (1.0 - _math.exp(-t / 2.0)), 6)
            for t in assumed_limitation_periods_years},
        "settlement_now_percent": {
            f"settlement_share_{s:g}": round(
                reference_claim * s / 100.0, 6)
            for s in assumed_settlement_shares_percent},
        "expected_litigation_percent": {
            f"win_probability_{p:g}": round(
                p * reference_claim * reference_pv_factor
                - 4.5, 6)
            for p in assumed_win_probabilities},
        "withheld_during_dispute_percent": {
            f"delay_years_{t:g}": round(20.0 * t, 6)
            for t in assumed_delays_years},
        "effective_remedy_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.6 * reference_pv_factor * 0.95
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def subcontracting_chain_sensitivity(
    assumed_margins_percent: tuple[float, ...] = (
        5.0, 10.0, 15.0, 20.0),
    assumed_tiers: tuple[int, ...] = (1, 2, 3, 4, 5),
    assumed_failure_probabilities: tuple[float, ...] = (
        0.01, 0.05, 0.10),
    assumed_subcontractor_counts: tuple[int, ...] = (
        1, 2, 3, 5, 10, 20),
    assumed_flow_down_probabilities: tuple[float, ...] = (
        0.80, 0.90, 0.95, 0.99),
    assumed_payment_lags_days: tuple[float, ...] = (
        15.0, 30.0, 45.0, 60.0),
    assumed_shares_percent: tuple[float, ...] = (
        10.0, 25.0, 50.0, 80.0, 100.0),
    assumed_caps_percent: tuple[float, ...] = (
        10.0, 20.0, 25.0, 50.0),
    assumed_replacement_deadlines_days: tuple[float, ...] = (
        7.0, 14.0, 30.0, 60.0, 90.0, 180.0),
    assumed_undisclosed_probabilities: tuple[float, ...] = (
        0.05, 0.10, 0.20),
    assumed_sub_caps_percent: tuple[float, ...] = (
        0.0, 5.0, 10.0, 25.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Subcontracting: the contract you signed is not
    the chain that delivers.

    Exact arithmetic on assumed premises, not a claim
    about any real contractor or subcontractor. Each
    tier keeps a margin, so value reaching the bottom
    is (1-m)^tiers: at an assumed margin of 10
    percent a tier, an assumed 1/2/3/4/5 tiers leave
    90/81/72.9/65.61/59.049 percent for the work
    itself (overhead 10/19/27.1/34.39/40.951
    percent), and at an assumed 20 percent a tier
    three tiers leave only 51.2 percent. Failure
    compounds the other way: at assumed failure
    probability 0.05 each, at least one of an assumed
    1/2/3/5/10/20 subcontractors fails about 5/9.75/
    14.263/22.622/40.126/64.151 percent of the time,
    so a wide chain is a wide failure surface even
    when each link looks sound. Clauses attenuate
    like margins: if each tier passes a requirement
    down with assumed probability 0.90, it reaches
    the bottom of an assumed 1/2/3/4 tiers only
    90/81/72.9/65.61 percent of the time (about
    51.2 percent at assumed 0.80 over three tiers),
    so flow-down is verified at the bottom, never
    asserted at the top. Payment delay stacks: an
    assumed lag of 30 days a tier over an assumed
    1/2/3/4 tiers pays the bottom after 30/60/90/120
    days, a financing cost at an assumed 2 percent a
    month of about 2/4.040/6.121/8.243 percent of the
    subcontract value, priced back into the bid or
    into the weakest firm's survival. Concentration
    is the worst case, not the average: an assumed
    share of 10/25/50/80/100 percent with one
    subcontractor at assumed failure probability
    0.05 expects only 0.5/1.25/2.5/4/5 percent loss
    but risks the whole share, and an assumed cap of
    10/20/25/50 percent a subcontractor forces at
    least 10/5/4/2 subcontractors. Replacement races
    tolerance: an assumed exponential substitute
    mobilisation of mean 60 days lands within an
    assumed 7/14/30/60/90/180 days only about 11.012/
    20.811/39.347/63.212/77.687/95.021 percent of the
    time. Undisclosed tiers compound: at assumed
    undisclosed probability 0.10 a tier, at least one
    undisclosed link exists in an assumed 1/2/3/4
    tiers about 10/19/27.1/34.39 percent of the time.
    Liability does not flow up whole: against an
    assumed loss of 50 percent caused in the chain,
    an assumed subcontractor cap of 0/5/10/25 percent
    recovers 0/5/10/25 percent and leaves a gap of
    50/45/40/25 percent with the prime. Effective
    control multiplies down: nominal 100 percent
    times assumed flow-down reach of 81 percent (0.90
    over two tiers) times assumed visibility of 80
    percent times assumed direct step-in reach of 90
    percent reads 58.32 percent effective. No value
    states any real chain, margin or failure.
    """
    import math as _math
    for m in assumed_margins_percent:
        if not 0.0 <= m < 100.0:
            raise ValueError("margin in [0, 100)")
    for t in assumed_tiers:
        if t < 1:
            raise ValueError("tiers must be >= 1")
    for p in assumed_failure_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("failure probability in [0, 1]")
    for n in assumed_subcontractor_counts:
        if n < 1:
            raise ValueError("count must be >= 1")
    for q in assumed_flow_down_probabilities:
        if not 0.0 <= q <= 1.0:
            raise ValueError("flow-down probability in [0, 1]")
    for lag in assumed_payment_lags_days:
        if lag < 0.0:
            raise ValueError("payment lag must be >= 0")
    for s in assumed_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("share in [0, 100]")
    for c in assumed_caps_percent:
        if not 0.0 < c <= 100.0:
            raise ValueError("cap in (0, 100]")
    for d in assumed_replacement_deadlines_days:
        if d < 0.0:
            raise ValueError("deadline must be >= 0")
    for u in assumed_undisclosed_probabilities:
        if not 0.0 <= u <= 1.0:
            raise ValueError("undisclosed probability in [0, 1]")
    for c in assumed_sub_caps_percent:
        if c < 0.0:
            raise ValueError("sub cap must be >= 0")
    for s in assumed_scope_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope share in [0, 100]")

    return {"subcontracting_chain": {
        "value_reaching_bottom_percent": {
            f"margin_{m:g}": {
                f"tiers_{t}": round(
                    100.0 * (1.0 - m / 100.0) ** t, 6)
                for t in assumed_tiers}
            for m in assumed_margins_percent},
        "margin_overhead_percent": {
            f"margin_{m:g}": {
                f"tiers_{t}": round(
                    100.0 * (1.0 - (1.0 - m / 100.0) ** t), 6)
                for t in assumed_tiers}
            for m in assumed_margins_percent},
        "any_subcontractor_failure_percent": {
            f"failure_probability_{p:g}": {
                f"subcontractors_{n}": round(
                    100.0 * (1.0 - (1.0 - p) ** n), 6)
                for n in assumed_subcontractor_counts}
            for p in assumed_failure_probabilities},
        "flow_down_reach_percent": {
            f"flow_down_{q:g}": {
                f"tiers_{t}": round(100.0 * q ** t, 6)
                for t in assumed_tiers if t <= 4}
            for q in assumed_flow_down_probabilities},
        "payment_delay_days": {
            f"lag_days_{lag:g}": {
                f"tiers_{t}": round(lag * t, 6)
                for t in assumed_tiers if t <= 4}
            for lag in assumed_payment_lags_days},
        "payment_financing_cost_percent": {
            f"lag_days_{lag:g}": {
                f"tiers_{t}": round(
                    100.0 * (1.02 ** (lag * t / 30.0) - 1.0), 6)
                for t in assumed_tiers if t <= 4}
            for lag in assumed_payment_lags_days},
        "concentration_expected_loss_percent": {
            f"share_{s:g}": round(s * 0.05, 6)
            for s in assumed_shares_percent},
        "concentration_worst_case_percent": {
            f"share_{s:g}": round(s, 6)
            for s in assumed_shares_percent},
        "minimum_subcontractors_for_cap": {
            f"cap_{c:g}": int(_math.ceil(100.0 / c))
            for c in assumed_caps_percent},
        "replacement_within_deadline_percent": {
            f"deadline_days_{d:g}": round(
                100.0 * (1.0 - _math.exp(-d / 60.0)), 6)
            for d in assumed_replacement_deadlines_days},
        "undisclosed_at_least_one_percent": {
            f"undisclosed_probability_{u:g}": {
                f"tiers_{t}": round(
                    100.0 * (1.0 - (1.0 - u) ** t), 6)
                for t in assumed_tiers if t <= 4}
            for u in assumed_undisclosed_probabilities},
        "liability_gap_percent": {
            f"sub_cap_{c:g}": round(50.0 - min(c, 50.0), 6)
            for c in assumed_sub_caps_percent},
        "effective_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.81 * 0.80 * 0.90 * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def warranty_defect_period_sensitivity(
    assumed_periods_months: tuple[float, ...] = (
        6.0, 12.0, 24.0, 36.0, 60.0),
    assumed_start_lags_months: tuple[float, ...] = (
        0.0, 3.0, 6.0, 12.0),
    assumed_repair_deadlines_days: tuple[float, ...] = (
        2.0, 7.0, 14.0, 30.0, 60.0),
    assumed_recurrence_probabilities: tuple[float, ...] = (
        0.05, 0.10, 0.20, 0.30),
    assumed_defect_probabilities: tuple[float, ...] = (
        0.02, 0.05, 0.10, 0.20),
    assumed_claim_caps: tuple[int, ...] = (2, 5, 10),
    assumed_failure_rates_per_year: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Warranty: a warranty period is not a defect-free
    life, and a repaired defect is not an available
    service.

    Exact arithmetic on assumed premises, not a claim
    about any real equipment or supplier. Latent
    defects surface over time: at an assumed
    exponential discovery mean of 24 months, an assumed
    warranty of 6/12/24/36/60 months catches only about
    22.120/39.347/63.212/77.687/91.792 percent of them,
    so the rest surface after the period at the buyer's
    cost. Wear-out is later still: an assumed Weibull
    shape 2 and scale 60 months fails only about
    3.921/14.786/30.232 percent by an assumed 12/24/36
    months but about 63.212 percent by 60. The clock
    start eats the period: an assumed start lag of
    3/6/12 months before acceptance leaves 87.5/75/50
    percent of an assumed 24-month period and catches
    only about 58.314/52.763/39.347 percent of latent
    defects. Acceptance multiplies down: nominal cover
    times assumed within-period 63.212 percent times
    assumed claim acceptance 0.80 times assumed
    non-exclusion 0.90 times assumed supplier solvency
    0.95 reads about 43.237 percent effective. Repair
    races tolerance: an assumed exponential repair of
    mean 14 days lands within an assumed 2/7/14/30/60
    days only about 13.312/39.347/63.212/88.268/98.624
    percent of the time. Recurrence compounds: at
    assumed recurrence probability 0.20 a repair expects
    1.25 repairs and needs a third about 4 percent of
    the time. Fleet claims are near-certain: an assumed
    100 units at assumed defect probability 0.05 expect
    5 claims (standard deviation about 2.179) and see at
    least one about 99.408 percent of the time. A claim
    cap truncates the tail: at an assumed Poisson mean
    of 3 claims, claims exceed an assumed cap of 2/5/10
    about 57.681/8.392/0.029 percent of the time.
    Warranty does not restore availability: an assumed
    0.5 failures a year at assumed mean repair 14 days
    still costs 7.0 downtime days a year, about 98.082
    percent availability, and an assumed 2 a year costs
    28.0 days, about 92.329 percent. Extension value is
    the increment: extending an assumed 24 to 36 months
    catches about 14.475 percent more latent defects,
    and 36 to 60 about 14.105 percent more. No value
    states any real defect rate, repair or supplier.
    """
    import math as _math
    for w in assumed_periods_months:
        if w <= 0.0:
            raise ValueError("period must be > 0")
    for lag in assumed_start_lags_months:
        if not 0.0 <= lag < 24.0:
            raise ValueError("start lag in [0, 24)")
    for d in assumed_repair_deadlines_days:
        if d < 0.0:
            raise ValueError("repair deadline must be >= 0")
    for p in assumed_recurrence_probabilities:
        if not 0.0 <= p < 1.0:
            raise ValueError("recurrence in [0, 1)")
    for p in assumed_defect_probabilities:
        if not 0.0 <= p <= 1.0:
            raise ValueError("defect probability in [0, 1]")
    for c in assumed_claim_caps:
        if c < 0:
            raise ValueError("claim cap must be >= 0")
    for f in assumed_failure_rates_per_year:
        if f < 0.0:
            raise ValueError("failure rate must be >= 0")
    for s in assumed_scope_shares_percent:
        if not 0.0 <= s <= 100.0:
            raise ValueError("scope share in [0, 100]")

    return {"warranty_defect_period": {
        "latent_defects_caught_percent": {
            f"period_months_{w:g}": round(
                100.0 * (1.0 - _math.exp(-w / 24.0)), 6)
            for w in assumed_periods_months},
        "wearout_failed_percent": {
            f"months_{w:g}": round(
                100.0 * (1.0 - _math.exp(-(w / 60.0) ** 2)), 6)
            for w in assumed_periods_months},
        "period_remaining_after_start_lag_percent": {
            f"lag_months_{lag:g}": round(
                100.0 * (24.0 - lag) / 24.0, 6)
            for lag in assumed_start_lags_months},
        "caught_after_start_lag_percent": {
            f"lag_months_{lag:g}": round(
                100.0 * (1.0 - _math.exp(
                    -(24.0 - lag) / 24.0)), 6)
            for lag in assumed_start_lags_months},
        "repair_within_deadline_percent": {
            f"deadline_days_{d:g}": round(
                100.0 * (1.0 - _math.exp(-d / 14.0)), 6)
            for d in assumed_repair_deadlines_days},
        "expected_repairs_per_defect": {
            f"recurrence_{p:g}": round(1.0 / (1.0 - p), 6)
            for p in assumed_recurrence_probabilities},
        "third_repair_percent": {
            f"recurrence_{p:g}": round(100.0 * p * p, 6)
            for p in assumed_recurrence_probabilities},
        "fleet_expected_claims_100_units": {
            f"defect_probability_{p:g}": round(100.0 * p, 6)
            for p in assumed_defect_probabilities},
        "fleet_at_least_one_claim_percent": {
            f"defect_probability_{p:g}": round(
                100.0 * (1.0 - (1.0 - p) ** 100), 6)
            for p in assumed_defect_probabilities},
        "fleet_claims_standard_deviation": {
            f"defect_probability_{p:g}": round(
                _math.sqrt(100.0 * p * (1.0 - p)), 6)
            for p in assumed_defect_probabilities},
        "claims_exceed_cap_percent": {
            f"cap_{c}": round(100.0 * (1.0 - sum(
                _math.exp(-3.0) * 3.0 ** k
                / _math.factorial(k)
                for k in range(c + 1))), 6)
            for c in assumed_claim_caps},
        "warranty_downtime_days_per_year": {
            f"failures_per_year_{f:g}": round(f * 14.0, 6)
            for f in assumed_failure_rates_per_year},
        "availability_during_warranty_percent": {
            f"failures_per_year_{f:g}": round(
                100.0 * (1.0 - f * 14.0 / 365.0), 6)
            for f in assumed_failure_rates_per_year},
        "extension_increment_percent": {
            "months_24_to_36": round(100.0 * (
                _math.exp(-24.0 / 24.0)
                - _math.exp(-36.0 / 24.0)), 6),
            "months_36_to_60": round(100.0 * (
                _math.exp(-36.0 / 24.0)
                - _math.exp(-60.0 / 24.0)), 6),
            "months_12_to_24": round(100.0 * (
                _math.exp(-12.0 / 24.0)
                - _math.exp(-24.0 / 24.0)), 6)},
        "effective_cover_percent": {
            f"scope_{scope:g}": round(
                100.0 * (1.0 - _math.exp(-1.0))
                * 0.80 * 0.90 * 0.95 * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def acceptance_testing_sensitivity(
    assumed_sample_sizes: tuple[int, ...] = (
        10, 30, 100, 300, 1000),
    assumed_defect_probabilities: tuple[float, ...] = (
        0.01, 0.02, 0.05, 0.10, 0.20),
    assumed_soak_hours: tuple[float, ...] = (
        720.0, 2160.0, 8760.0),
    assumed_true_mtbf_hours: tuple[float, ...] = (
        1000.0, 5000.0, 20000.0),
    assumed_retest_pass_probabilities: tuple[float, ...] = (
        0.5, 0.8),
    assumed_punch_deadlines_days: tuple[float, ...] = (
        30.0, 60.0, 90.0, 180.0),
    assumed_acceleration_factors: tuple[float, ...] = (
        2.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Acceptance testing: a passed test is not proven
    reliability, and zero failures is not zero defects.

    Exact arithmetic on assumed premises, not a claim
    about any real equipment or supplier. Zero failures
    only bounds the defect rate: with no defect in an
    assumed 10/30/100/300/1000 trials, the assumed 95
    percent upper bound on the defect rate is still
    about 25.887/9.503/2.951/0.994/0.299 percent, so a
    small clean sample proves almost nothing. Detection
    is the mirror: an assumed defect probability of
    0.01 surfaces in an assumed 10/30/100/300 trials
    only about 9.562/26.030/63.397/95.096 percent of
    the time, and even an assumed 0.05 needs an assumed
    59 trials for assumed 95 percent detection (299 at
    an assumed 0.01, 29 at an assumed 0.10). Soak time
    bounds mean time between failures the same way:
    zero failures in an assumed 720/2160/8760 unit-hours
    bounds it below only at about 240.3/721.0/2924.2
    hours at assumed 95 percent confidence, and an
    assumed 2160-hour soak still passes about
    11.533/64.921/89.763 percent of the time at an
    assumed true 1000/5000/20000 hours. The acceptance
    rule has two errors: accepting with at most an
    assumed 1 defect in 50 still accepts an assumed
    defect rate of 0.01/0.02/0.05/0.10 about
    91.056/73.577/27.943/3.379 percent of the time, so
    a bad lot passes and a good lot is rejected about
    8.944 percent of the time at an assumed 0.01.
    Retesting until pass manufactures acceptance: at an
    assumed pass probability of 0.5 an attempt, passing
    within an assumed 1/2/3/5 attempts reads
    50/75/87.5/96.875 percent, and at an assumed 0.8
    it reads 80/96/99.2/99.968 percent. Conditional
    acceptance defers the defect: an assumed
    exponential punch-item closure of mean 30 days
    closes within an assumed 30/60/90/180 days only
    about 63.212/86.466/95.021/99.752 percent of the
    time. Acceleration multiplies uncertainty too: an
    assumed 720 hours at an assumed factor of 2/5/10
    claims 1440/3600/7200 equivalent hours, but if the
    true factor is half the assumed one the claim
    halves with it. Effective assurance multiplies
    down: nominal 100 percent times assumed condition
    coverage of 70 percent times assumed sample
    representativeness of 80 percent times assumed
    tester independence of 90 percent reads 50.4
    percent effective. No value states any real defect
    rate, test or supplier.
    """
    import math as _math
    for n in assumed_sample_sizes:
        if n <= 0:
            raise ValueError("sample size must be > 0")
    for prob in assumed_defect_probabilities:
        if not 0.0 < prob < 1.0:
            raise ValueError("defect probability in (0, 1)")
    for h in assumed_soak_hours:
        if h <= 0.0:
            raise ValueError("soak hours must be > 0")
    for m in assumed_true_mtbf_hours:
        if m <= 0.0:
            raise ValueError("mtbf must be > 0")
    for q in assumed_retest_pass_probabilities:
        if not 0.0 < q <= 1.0:
            raise ValueError("pass probability in (0, 1]")
    for d in assumed_punch_deadlines_days:
        if d < 0.0:
            raise ValueError("punch deadline must be >= 0")
    for a in assumed_acceleration_factors:
        if a <= 0.0:
            raise ValueError("acceleration factor must be > 0")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    return {"acceptance_testing": {
        "zero_failure_defect_rate_upper95_percent": {
            f"trials_{n}": round(
                100.0 * (1.0 - 0.05 ** (1.0 / n)), 6)
            for n in assumed_sample_sizes},
        "detection_at_least_one_percent": {
            f"defect_probability_{prob:g}": {
                f"trials_{n}": round(
                    100.0 * (1.0 - (1.0 - prob) ** n), 6)
                for n in assumed_sample_sizes}
            for prob in assumed_defect_probabilities},
        "trials_for_95_percent_detection": {
            f"defect_probability_{prob:g}": _math.ceil(
                _math.log(0.05) / _math.log(1.0 - prob))
            for prob in assumed_defect_probabilities},
        "soak_zero_failure_mtbf_lower95_hours": {
            f"unit_hours_{h:g}": round(
                h / (-_math.log(0.05)), 6)
            for h in assumed_soak_hours},
        "soak_2160h_pass_percent": {
            f"true_mtbf_hours_{m:g}": round(
                100.0 * _math.exp(-2160.0 / m), 6)
            for m in assumed_true_mtbf_hours},
        "accept_at_most_1_in_50_percent": {
            f"defect_probability_{prob:g}": round(
                100.0 * ((1.0 - prob) ** 50
                         + 50.0 * prob
                         * (1.0 - prob) ** 49), 6)
            for prob in assumed_defect_probabilities},
        "pass_within_attempts_percent": {
            f"pass_probability_{q:g}": {
                f"attempts_{k}": round(
                    100.0 * (1.0 - (1.0 - q) ** k), 6)
                for k in (1, 2, 3, 5)}
            for q in assumed_retest_pass_probabilities},
        "expected_attempts_to_pass": {
            f"pass_probability_{q:g}": round(1.0 / q, 6)
            for q in assumed_retest_pass_probabilities},
        "punch_item_closed_percent": {
            f"deadline_days_{d:g}": round(
                100.0 * (1.0 - _math.exp(-d / 30.0)), 6)
            for d in assumed_punch_deadlines_days},
        "accelerated_equivalent_hours_720h": {
            f"factor_{a:g}": round(720.0 * a, 6)
            for a in assumed_acceleration_factors},
        "accelerated_if_true_factor_half_hours": {
            f"factor_{a:g}": round(360.0 * a, 6)
            for a in assumed_acceleration_factors},
        "effective_assurance_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.70 * 0.80 * 0.90
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def handover_documentation_sensitivity(
    assumed_item_counts: tuple[int, ...] = (
        20, 50, 100, 200),
    assumed_present_probabilities: tuple[float, ...] = (
        0.95, 0.99, 0.999),
    assumed_change_rates_per_month: tuple[float, ...] = (
        0.01, 0.05, 0.10),
    assumed_update_lags_months: tuple[float, ...] = (
        1.0, 3.0, 6.0, 12.0),
    assumed_retrieval_means_minutes: tuple[float, ...] = (
        5.0, 15.0, 60.0),
    assumed_copy_loss_probabilities: tuple[float, ...] = (
        0.05, 0.10, 0.20),
    assumed_format_survival_annual: tuple[float, ...] = (
        0.95, 0.98, 0.99),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Handover documentation: delivered documents are
    not operable knowledge, and a complete-looking set
    is not a correct, current, findable one.

    Exact arithmetic on assumed premises, not a claim
    about any real site or supplier. Completeness
    compounds against the set: with each item present
    with assumed probability 0.99, all of an assumed
    20/50/100/200 items are present only about
    81.791/60.501/36.603/13.398 percent of the time
    (expected missing 0.2/0.5/1/2 items), and at an
    assumed 0.95 an assumed 100-item set is complete
    only about 0.592 percent of the time. Present is
    not correct: assumed 95 percent present times
    assumed 90 percent correct reads 85.5 percent
    usable with 9.5 percent present-but-wrong, which
    misleads instead of merely missing. Currency
    decays with update lag: at an assumed change rate
    of 0.05 a month affecting an item, an assumed
    1/3/6/12-month lag leaves it stale about
    4.877/13.929/25.918/45.119 percent of the time
    (about 69.881 percent at an assumed 0.10 a month
    and 12 months). Findability is a race: retrieval
    with an assumed exponential mean of 5/15/60
    minutes succeeds within an assumed 10 minutes
    only about 86.466/48.658/15.352 percent of the
    time, and within an assumed 30 minutes about
    99.752/86.466/39.347 percent. Copies help only
    when independent: losing every copy at an assumed
    0.10 loss each falls from 10 to 1 to 0.1 percent
    at an assumed 1/2/3 copies, but an assumed 5
    percent common cause floors it near 5 percent
    however many copies share the same fate. Format
    survival compounds too: assumed annual readable
    probability of 0.95/0.98/0.99 leaves a document
    readable after an assumed 10 years only about
    59.874/81.707/90.438 percent of the time, and
    after an assumed 20 years about
    35.849/66.761/81.791 percent. Field verification
    is sampling: checking an assumed 20/30/50 items
    detects an assumed 5 percent discrepancy rate
    only about 64.151/78.536/92.306 percent of the
    time, and assumed 95 percent detection needs 59
    checked items (149 at an assumed 2 percent).
    Effective operability multiplies down: nominal
    100 percent times assumed completeness of 90
    percent times assumed correctness of 90 percent
    times assumed currency of 80 percent times
    assumed findability of 85 percent reads 55.08
    percent effective. No value states any real
    document set, site or supplier.
    """
    import math as _math
    for n in assumed_item_counts:
        if n <= 0:
            raise ValueError("item count must be > 0")
    for prob in assumed_present_probabilities:
        if not 0.0 < prob <= 1.0:
            raise ValueError("present probability in (0, 1]")
    for rate in assumed_change_rates_per_month:
        if rate < 0.0:
            raise ValueError("change rate must be >= 0")
    for lag in assumed_update_lags_months:
        if lag < 0.0:
            raise ValueError("update lag must be >= 0")
    for mean in assumed_retrieval_means_minutes:
        if mean <= 0.0:
            raise ValueError("retrieval mean must be > 0")
    for prob in assumed_copy_loss_probabilities:
        if not 0.0 <= prob <= 1.0:
            raise ValueError("copy loss probability in [0, 1]")
    for prob in assumed_format_survival_annual:
        if not 0.0 < prob <= 1.0:
            raise ValueError("format survival in (0, 1]")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    return {"handover_documentation": {
        "all_items_present_percent": {
            f"present_probability_{prob:g}": {
                f"items_{n}": round(
                    100.0 * prob ** n, 6)
                for n in assumed_item_counts}
            for prob in assumed_present_probabilities},
        "expected_missing_items": {
            f"present_probability_{prob:g}": {
                f"items_{n}": round(
                    n * (1.0 - prob), 6)
                for n in assumed_item_counts}
            for prob in assumed_present_probabilities},
        "usable_present_and_correct_percent": {
            "present_0.95_correct_0.90": round(
                100.0 * 0.95 * 0.90, 6),
            "present_0.99_correct_0.95": round(
                100.0 * 0.99 * 0.95, 6),
            "present_0.90_correct_0.90": round(
                100.0 * 0.90 * 0.90, 6)},
        "present_but_wrong_percent": {
            "present_0.95_correct_0.90": round(
                100.0 * 0.95 * 0.10, 6),
            "present_0.99_correct_0.95": round(
                100.0 * 0.99 * 0.05, 6),
            "present_0.90_correct_0.90": round(
                100.0 * 0.90 * 0.10, 6)},
        "stale_percent": {
            f"change_rate_{rate:g}": {
                f"lag_months_{lag:g}": round(
                    100.0 * (1.0 - _math.exp(
                        -rate * lag)), 6)
                for lag in assumed_update_lags_months}
            for rate in assumed_change_rates_per_month},
        "retrieval_within_minutes_percent": {
            f"mean_minutes_{mean:g}": {
                f"within_{deadline:g}": round(
                    100.0 * (1.0 - _math.exp(
                        -deadline / mean)), 6)
                for deadline in (10.0, 30.0, 60.0)}
            for mean in assumed_retrieval_means_minutes},
        "all_copies_lost_percent": {
            f"loss_probability_{prob:g}": {
                f"copies_{k}": round(
                    100.0 * prob ** k, 6)
                for k in (1, 2, 3)}
            for prob in assumed_copy_loss_probabilities},
        "all_copies_lost_common_cause_5_percent": {
            f"copies_{k}": round(
                100.0 * (0.05 + 0.95 * 0.10 ** k), 6)
            for k in (1, 2, 3, 5)},
        "format_readable_percent": {
            f"annual_survival_{prob:g}": {
                f"years_{years}": round(
                    100.0 * prob ** years, 6)
                for years in (5, 10, 20)}
            for prob in assumed_format_survival_annual},
        "field_check_detection_percent": {
            f"discrepancy_rate_{rate:g}": {
                f"checked_{n}": round(
                    100.0 * (1.0 - (1.0 - rate) ** n), 6)
                for n in (20, 30, 50)}
            for rate in (0.02, 0.05, 0.10)},
        "checked_for_95_percent_detection": {
            f"discrepancy_rate_{rate:g}": _math.ceil(
                _math.log(0.05) / _math.log(1.0 - rate))
            for rate in (0.02, 0.05, 0.10)},
        "effective_operability_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.90 * 0.80 * 0.85
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def calibration_traceability_sensitivity(
    assumed_link_uncertainties_ns: tuple[float, ...] = (
        5.0, 10.0, 25.0),
    assumed_chain_lengths: tuple[int, ...] = (
        1, 2, 3, 5, 10),
    assumed_drift_rates_ns_per_month: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0),
    assumed_intervals_months: tuple[float, ...] = (
        6.0, 12.0, 24.0),
    assumed_turnaround_days: tuple[float, ...] = (
        14.0, 30.0, 60.0),
    assumed_out_of_tolerance_probabilities: tuple[
        float, ...] = (0.02, 0.05),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Calibration traceability: a calibrated label is
    not a traceable measurement, and traceable time is
    only as good as the weakest link and the longest
    interval.

    Exact arithmetic on assumed premises, not a claim
    about any real laboratory or instrument. Chain
    uncertainty accumulates: with an assumed standard
    uncertainty of 10 ns a link, root-sum-square over
    an assumed 1/2/3/5/10 links reads about
    10/14.142/17.321/22.361/31.623 ns, against a
    worst-case linear sum of 10/20/30/50/100 ns, and
    an assumed coverage factor of 2 doubles the
    three-link figure to about 34.641 ns. One dominant
    link rules the chain: an assumed 30 ns link beside
    four assumed 10 ns links holds about 69.231
    percent of the variance (total about 36.056 ns);
    halving the four small links cuts the total only
    about 12.29 percent, halving the dominant link
    about 30.66 percent. Drift between calibrations is
    the silent term: at an assumed 2 ns a month, an
    assumed 6/12/24-month interval ends at 12/24/48 ns
    of drift (mean 6/12/24 ns over the interval), and
    against an assumed 20 ns tolerance the instrument
    spends 0/about 16.667/about 58.333 percent of the
    interval out of tolerance; holding end-of-interval
    drift within that tolerance caps the interval at
    an assumed 40/20/10/4 months for assumed drift
    rates of 0.5/1/2/5 ns a month. An out-of-tolerance
    finding recalls the whole interval: at an assumed
    1,000 measurements a day, assumed 90/180/365-day
    intervals put 90,000/180,000/365,000 past
    measurements under suspicion, about half of them
    expected affected if the failure time is uniform.
    Acceptance without a guard band passes the border:
    with an assumed tolerance of 100 units and assumed
    calibration uncertainty of 10 units, a unit truly
    at 110 is accepted about 15.866 percent of the
    time against the bare limit, about 2.275 percent
    with a one-uncertainty guard band and about 0.135
    percent with two, while a conforming unit truly at
    90 is then accepted only about 15.866 percent of
    the time under the two-uncertainty band -- the
    guard band trades false accepts for false rejects
    and must be declared, not improvised. A coarse
    calibration cannot guard at all: assumed
    uncertainty of 50 units against the assumed 100
    tolerance leaves a two-uncertainty guard band of
    zero acceptance width. Calibration itself takes
    the instrument away: assumed turnaround of
    14/30/60 days against an assumed 365-day interval
    is about 3.694/7.595/14.118 percent of the cycle
    unavailable without a spare or a staggered fleet.
    Fleet risk compounds: assumed out-of-tolerance
    probability of 0.02 a calibration over an assumed
    50/100 instruments leaves at least one out of
    tolerance about 63.583/86.738 percent of the time
    (about 92.306/99.408 percent at an assumed 0.05).
    Effective traceability multiplies down: nominal
    100 percent times assumed chain completeness of
    90 percent times assumed in-date share of 85
    percent times assumed within-tolerance share of
    80 percent reads 61.2 percent effective. No value
    states any real laboratory, instrument or interval.
    """
    import math as _math
    for unc in assumed_link_uncertainties_ns:
        if unc <= 0.0:
            raise ValueError("link uncertainty must be > 0")
    for n in assumed_chain_lengths:
        if n <= 0:
            raise ValueError("chain length must be > 0")
    for rate in assumed_drift_rates_ns_per_month:
        if rate < 0.0:
            raise ValueError("drift rate must be >= 0")
    for months in assumed_intervals_months:
        if months <= 0.0:
            raise ValueError("interval must be > 0")
    for days in assumed_turnaround_days:
        if days < 0.0:
            raise ValueError("turnaround must be >= 0")
    for prob in assumed_out_of_tolerance_probabilities:
        if not 0.0 <= prob <= 1.0:
            raise ValueError(
                "out-of-tolerance probability in [0, 1]")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    return {"calibration_traceability": {
        "chain_rss_ns": {
            f"link_uncertainty_{unc:g}": {
                f"links_{n}": round(
                    unc * _math.sqrt(n), 6)
                for n in assumed_chain_lengths}
            for unc in assumed_link_uncertainties_ns},
        "chain_worst_case_linear_ns": {
            f"link_uncertainty_{unc:g}": {
                f"links_{n}": round(unc * n, 6)
                for n in assumed_chain_lengths}
            for unc in assumed_link_uncertainties_ns},
        "chain_expanded_k2_ns": {
            f"link_uncertainty_{unc:g}": {
                f"links_{n}": round(
                    2.0 * unc * _math.sqrt(n), 6)
                for n in assumed_chain_lengths}
            for unc in assumed_link_uncertainties_ns},
        "dominant_link": {
            "total_ns": round(
                _math.sqrt(30.0 ** 2 + 4 * 10.0 ** 2), 6),
            "dominant_variance_share_percent": round(
                100.0 * 900.0 / 1300.0, 6),
            "halve_small_links_total_ns": round(
                _math.sqrt(900.0 + 4 * 25.0), 6),
            "halve_dominant_link_total_ns": round(
                _math.sqrt(225.0 + 400.0), 6)},
        "end_of_interval_drift_ns": {
            f"drift_rate_{rate:g}": {
                f"interval_months_{months:g}": round(
                    rate * months, 6)
                for months in assumed_intervals_months}
            for rate in assumed_drift_rates_ns_per_month},
        "interval_share_out_of_tolerance_percent": {
            f"drift_rate_{rate:g}": {
                f"interval_months_{months:g}": round(
                    100.0 * max(
                        0.0, 1.0 - 20.0 / (rate * months))
                    if rate * months > 0.0 else 0.0, 6)
                for months in assumed_intervals_months}
            for rate in assumed_drift_rates_ns_per_month},
        "max_interval_months_for_20ns": {
            f"drift_rate_{rate:g}": round(20.0 / rate, 6)
            if rate > 0.0 else None
            for rate in assumed_drift_rates_ns_per_month},
        "recall_scope_measurements": {
            f"interval_days_{days}": {
                "suspect": 1000 * days,
                "expected_affected_uniform_failure":
                    1000 * days // 2}
            for days in (90, 180, 365)},
        "acceptance_percent": {
            f"true_value_{true}": {
                f"accept_limit_{limit}": round(
                    100.0 * _phi((limit - true) / 10.0), 6)
                for limit in (100, 90, 80)}
            for true in (90, 100, 110, 120)},
        "guard_band_acceptance_width": {
            f"uncertainty_{unc:g}": round(
                100.0 - 2.0 * unc, 6)
            for unc in (5.0, 10.0, 25.0, 50.0)},
        "turnaround_unavailable_percent": {
            f"turnaround_days_{days:g}": round(
                100.0 * days / (365.0 + days), 6)
            for days in assumed_turnaround_days},
        "fleet_at_least_one_out_percent": {
            f"out_probability_{prob:g}": {
                f"instruments_{n}": round(
                    100.0 * (1.0 - (1.0 - prob) ** n), 6)
                for n in (20, 50, 100)}
            for prob in
            assumed_out_of_tolerance_probabilities},
        "effective_traceability_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.85 * 0.80
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def proficiency_testing_sensitivity(
    assumed_biases_sigma: tuple[float, ...] = (
        0.0, 0.5, 1.0, 1.5, 2.0, 3.0),
    assumed_participant_counts: tuple[int, ...] = (
        5, 10, 20, 50),
    assumed_contamination_shares: tuple[float, ...] = (
        0.05, 0.10, 0.20, 0.30),
    assumed_round_counts: tuple[int, ...] = (
        4, 12, 20),
    assumed_artefact_drifts_sigma: tuple[float, ...] = (
        0.5, 1.0, 2.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Proficiency testing: passing one round is not a
    competent laboratory, and a consensus value is not
    a reference value.

    Exact arithmetic on assumed premises, not a claim
    about any real laboratory or scheme. A single round
    has weak power: with an assumed warning limit of
    |z| above 2 and action limit above 3, an unbiased
    laboratory is warned about 4.550 percent and acted
    on about 0.270 percent of rounds by chance alone,
    while an assumed bias of 0.5/1/1.5/2 sigma is
    warned only about 7.302/16.001/30.877/50.003
    percent of rounds and acted on about
    0.644/2.278/6.681/15.866 percent, so passing once
    clears almost nothing. Detection is slow: at an
    assumed quarterly cadence, warning detection of an
    assumed 0.5/1/2 sigma bias takes an expected about
    13.695/6.250/2.000 rounds, about 41.086/18.749/
    6.000 months, and within an assumed 4 rounds it
    succeeds only about 26.161/50.214/93.752 percent
    of the time. Repetition also manufactures false
    flags: an unbiased laboratory collects at least
    one warning in an assumed 4/12/20 rounds about
    16.995/42.811/60.598 percent of the time, and at
    least one action about 1.076/3.192/5.263 percent,
    so a flag history needs its denominator. The
    consensus value itself is uncertain: with an
    assumed 5/10/20/50 participants its standard error
    is about 0.447/0.316/0.224/0.141 sigma, inflating
    the z spread to about 1.095/1.049/1.025/1.010 and
    the unbiased warning rate to about 6.789/5.653/
    5.096/4.767 percent. Contamination hides itself:
    an assumed share of 0.05/0.10/0.20/0.30 of results
    at an assumed +5 sigma shifts the plain mean by
    0.25/0.5/1/1.5 sigma and inflates the plain spread
    to about 1.479/1.803/2.236/2.5 sigma, so the
    outlying result reads z of about 3.212/2.496/
    1.789/1.4 -- at the assumed 0.20 share it no longer
    even warns, while a good laboratory reads about
    -0.447 -- and a robust estimator is a requirement,
    not a refinement. A common bias is invisible to
    consensus: if every laboratory shares an assumed
    +2 sigma bias, consensus z-scores still warn only
    about 4.550 percent, where an independent reference
    value warns about 50.003 percent. The yardstick
    width decides the verdict: an assumed sigma for
    proficiency assessment of 0.5/0.8/1.25/2 times the
    true spread warns an unbiased laboratory about
    31.731/10.960/1.242/0.006 percent of rounds, so
    who sets sigma sets the pass rate. En scores audit
    claimed uncertainty: with assumed true spread of
    1 unit and assumed reference expanded uncertainty
    of 0.2 units, claimed expanded uncertainty of
    2/1/0.5 units (honest, half, quarter) fails
    |En| at most 1 about 4.550/31.023/59.207 percent
    of rounds, while an assumed padded claim of 4
    fails only about 0.007 percent and proves nothing.
    The artefact moves too: assumed drift of 0.5/1/2
    sigma across a round, spread uniformly, inflates
    total spread to about 1.010/1.041/1.155 sigma
    before any laboratory is judged. Coverage
    compounds: with an assumed 20 laboratories each
    joining a round with assumed probability 0.8, all
    have joined at least once after an assumed 1/2/3/4
    rounds only about 1.153/44.200/85.160/96.848
    percent of the time. Effective proficiency
    multiplies down: nominal 100 percent times assumed
    participation of 90 percent times assumed timely
    corrective action of 80 percent times assumed
    independent reference share of 75 percent reads
    54 percent effective. No value states any real
    laboratory, scheme or artefact.
    """
    import math as _math
    for bias in assumed_biases_sigma:
        if bias < 0.0:
            raise ValueError("bias must be >= 0")
    for n in assumed_participant_counts:
        if n <= 0:
            raise ValueError("participants must be > 0")
    for share in assumed_contamination_shares:
        if not 0.0 <= share <= 1.0:
            raise ValueError("contamination share in [0, 1]")
    for rounds in assumed_round_counts:
        if rounds <= 0:
            raise ValueError("rounds must be > 0")
    for drift in assumed_artefact_drifts_sigma:
        if drift < 0.0:
            raise ValueError("artefact drift must be >= 0")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    def _flag(bias: float, limit: float) -> float:
        return round(100.0 * (1.0 - (
            _phi(limit - bias) - _phi(-limit - bias))), 6)

    warn_p = _flag(0.0, 2.0) / 100.0
    action_p = _flag(0.0, 3.0) / 100.0
    return {"proficiency_testing": {
        "flag_percent_by_bias": {
            f"bias_sigma_{bias:g}": {
                "warning_abs_z_gt_2": _flag(bias, 2.0),
                "action_abs_z_gt_3": _flag(bias, 3.0)}
            for bias in assumed_biases_sigma},
        "detection_delay": {
            f"bias_sigma_{bias:g}": {
                "expected_rounds_to_warning": round(
                    100.0 / _flag(bias, 2.0), 6),
                "expected_months_quarterly": round(
                    300.0 / _flag(bias, 2.0), 6),
                "detected_within_4_rounds_percent": round(
                    100.0 * (1.0 - (
                        1.0 - _flag(bias, 2.0) / 100.0) ** 4),
                    6)}
            for bias in (0.5, 1.0, 2.0)},
        "false_flag_at_least_once_percent": {
            f"rounds_{rounds}": {
                "warning": round(
                    100.0 * (1.0 - (1.0 - warn_p) ** rounds),
                    6),
                "action": round(
                    100.0 * (1.0 - (1.0 - action_p) ** rounds),
                    6)}
            for rounds in assumed_round_counts},
        "consensus_uncertainty": {
            f"participants_{n}": {
                "consensus_se_sigma": round(
                    1.0 / _math.sqrt(n), 6),
                "z_sd_inflation": round(
                    _math.sqrt(1.0 + 1.0 / n), 6),
                "warning_percent_unbiased": round(
                    100.0 * 2.0 * (1.0 - _phi(
                        2.0 / _math.sqrt(1.0 + 1.0 / n))), 6)}
            for n in assumed_participant_counts},
        "contamination": {
            f"share_{share:g}": {
                "mean_shift_sigma": round(5.0 * share, 6),
                "sd_sigma": round(_math.sqrt(
                    (1.0 - share) + share * 26.0
                    - (5.0 * share) ** 2), 6),
                "good_lab_z": round(
                    -5.0 * share / _math.sqrt(
                        (1.0 - share) + share * 26.0
                        - (5.0 * share) ** 2), 6),
                "outlier_z": round(
                    (5.0 - 5.0 * share) / _math.sqrt(
                        (1.0 - share) + share * 26.0
                        - (5.0 * share) ** 2), 6)}
            for share in assumed_contamination_shares},
        "common_bias_warning_percent": {
            "consensus_value": _flag(0.0, 2.0),
            "independent_reference_value": _flag(2.0, 2.0)},
        "sigma_pt_mismatch_warning_percent": {
            f"factor_{factor:g}": {
                "warning": round(
                    100.0 * 2.0 * (1.0 - _phi(2.0 * factor)),
                    6),
                "action": round(
                    100.0 * 2.0 * (1.0 - _phi(3.0 * factor)),
                    6)}
            for factor in (0.5, 0.8, 1.0, 1.25, 2.0)},
        "en_failure_percent": {
            f"claimed_expanded_uncertainty_{unc:g}": round(
                100.0 * 2.0 * (1.0 - _phi(
                    _math.sqrt(unc ** 2 + 0.2 ** 2)
                    / _math.sqrt(1.0 + 0.1 ** 2))), 6)
            for unc in (2.0, 1.0, 0.5, 4.0)},
        "artefact_drift_total_sd_sigma": {
            f"drift_sigma_{drift:g}": round(
                _math.sqrt(1.0 + drift ** 2 / 12.0), 6)
            for drift in assumed_artefact_drifts_sigma},
        "all_labs_covered_percent": {
            f"rounds_{rounds}": round(
                100.0 * (1.0 - 0.2 ** rounds) ** 20, 6)
            for rounds in (1, 2, 3, 4)},
        "effective_proficiency_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.80 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def measurement_system_sensitivity(
    assumed_operator_sigmas: tuple[float, ...] = (
        0.0, 0.5, 1.0, 2.0),
    assumed_repeat_counts: tuple[int, ...] = (
        1, 4, 16, 100),
    assumed_operator_counts: tuple[int, ...] = (
        1, 2, 4, 10),
    assumed_tolerance_widths: tuple[float, ...] = (
        20.0, 10.0, 6.0),
    assumed_part_sigmas: tuple[float, ...] = (
        2.0, 5.0, 10.0),
    assumed_degrees_of_freedom: tuple[int, ...] = (
        9, 29, 99, 299),
    assumed_resolution_steps: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Measurement system: repeatability is not
    reproducibility, and averaging repeats by one
    operator does not average away the operator.

    Exact arithmetic on assumed premises, not a claim
    about any real instrument, operator or site.
    Repeatability sigma is assumed to be 1 unit.
    Adding an assumed operator/site sigma of
    0/0.5/1/2 units makes total measurement sigma
    1/1.118/1.414/2.236 units, of which
    reproducibility is 0/20/50/80 percent of the
    variance, so a study that never changes operator
    or site can miss most of the spread it will meet
    in service. A nominal 95 percent interval built
    only on repeatability then covers only about
    95/92.041/83.422/61.925 percent. Averaging does
    not rescue a single operator: with assumed
    operator sigma of 1 unit, the mean of an assumed
    1/4/16/100 repeats by the same operator still has
    sigma about 1.414/1.118/1.031/1.005 units against
    a naive repeatability-only claim of
    1/0.5/0.25/0.1, floored at the operator sigma of
    1 unit; spreading an assumed 4 repeats each over
    an assumed 1/2/4/10 operators instead gives about
    1.118/0.791/0.559/0.354 units, so who repeats
    matters more than how often. Against an assumed
    tolerance width of 20/10/6 units, the assumed
    6-sigma measurement spread at total sigma
    1/1.414/2.236 units consumes 30/42.426/67.082,
    60/84.853/134.164 and 100/141.421/223.607 percent
    of tolerance -- above 100 percent the gauge alone
    is wider than the tolerance it judges. Distinct
    categories collapse the same way: with assumed
    part sigma of 5 units, 1.41 times part over gauge
    sigma reads about 7.05/4.985/3.153, truncated to
    7/4/3 categories, at gauge sigma
    1/1.414/2.236 units. The variance estimate itself
    is uncertain: at an assumed 9/29/99/299 degrees
    of freedom its relative standard error is about
    47.140/26.261/14.213/8.179 percent and the sigma
    estimate about 23.570/13.131/7.107/4.089 percent,
    so a small study quotes a noisy gauge. Operator
    differences are hard to prove: comparing two
    operators with an assumed 2/5/10/30 repeats each
    detects an assumed true difference of 1 unit at
    the assumed 5 percent level only about
    17.007/41.788/57.943/75.535 percent of the time.
    Resolution adds its own variance: an assumed
    rounding step of 0.1/0.5/1/2 units against
    repeatability sigma of 1 unit inflates total
    sigma to about 1.000/1.010/1.041/1.155 units and
    is about 0.083/2.041/7.692/25 percent of the
    variance. Measurement noise also attenuates what
    pilots can learn: with assumed part variance of
    25 square units, gauge variance of 1/2/5 square
    units shrinks a regression slope to about
    0.962/0.926/0.833 of its true value. Near a limit,
    an item truly 0/0.5/1/2 total sigma inside the
    limit is still measured outside about
    50/30.854/15.866/2.275 percent of the time.
    Effective measurement assurance multiplies down:
    nominal 100 percent times assumed crossed-design
    share of 70 percent times assumed independent-site
    share of 80 percent times assumed current-study
    share of 75 percent reads 42 percent effective.
    No value states any real instrument or site.
    """
    import math as _math
    for sigma in assumed_operator_sigmas:
        if sigma < 0.0:
            raise ValueError("operator sigma must be >= 0")
    for count in assumed_repeat_counts:
        if count <= 0:
            raise ValueError("repeats must be > 0")
    for count in assumed_operator_counts:
        if count <= 0:
            raise ValueError("operators must be > 0")
    for width in assumed_tolerance_widths:
        if width <= 0.0:
            raise ValueError("tolerance width must be > 0")
    for sigma in assumed_part_sigmas:
        if sigma <= 0.0:
            raise ValueError("part sigma must be > 0")
    for df in assumed_degrees_of_freedom:
        if df <= 0:
            raise ValueError("degrees of freedom must be > 0")
    for step in assumed_resolution_steps:
        if step < 0.0:
            raise ValueError("resolution step must be >= 0")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    z95 = 1.959963984540054
    totals = (1.0, _math.sqrt(2.0), _math.sqrt(5.0))
    return {"measurement_system": {
        "operator_component": {
            f"operator_sigma_{sigma:g}": {
                "total_sigma": round(
                    _math.sqrt(1.0 + sigma ** 2), 6),
                "reproducibility_variance_percent": round(
                    100.0 * sigma ** 2 / (1.0 + sigma ** 2),
                    6),
                "repeatability_only_95_coverage_percent":
                    round(100.0 * (2.0 * _phi(
                        z95 / _math.sqrt(1.0 + sigma ** 2))
                        - 1.0), 6)}
            for sigma in assumed_operator_sigmas},
        "same_operator_averaging": {
            f"repeats_{n}": {
                "mean_sigma": round(
                    _math.sqrt(1.0 + 1.0 / n), 6),
                "naive_repeatability_only_sigma": round(
                    1.0 / _math.sqrt(n), 6)}
            for n in assumed_repeat_counts},
        "crossed_operator_averaging": {
            f"operators_{k}": {
                "mean_sigma_4_repeats_each": round(
                    _math.sqrt(1.0 / k + 1.0 / (4 * k)), 6)}
            for k in assumed_operator_counts},
        "tolerance_consumed_percent": {
            f"tolerance_width_{width:g}": {
                f"total_sigma_{total:.3f}": round(
                    100.0 * 6.0 * total / width, 6)
                for total in totals}
            for width in assumed_tolerance_widths},
        "distinct_categories": {
            f"part_sigma_{part:g}": {
                f"gauge_sigma_{total:.3f}": {
                    "ndc": round(1.41 * part / total, 6),
                    "ndc_truncated": int(
                        1.41 * part / total)}
                for total in totals}
            for part in assumed_part_sigmas},
        "variance_estimate_uncertainty": {
            f"df_{df}": {
                "variance_relative_se_percent": round(
                    100.0 * _math.sqrt(2.0 / df), 6),
                "sigma_relative_se_percent": round(
                    100.0 / _math.sqrt(2.0 * df), 6)}
            for df in assumed_degrees_of_freedom},
        "operator_difference_power_percent": {
            f"repeats_each_{n}": round(
                100.0 * (1.0 - (
                    _phi(z95 * _math.sqrt(2.0 / n) - 1.0)
                    - _phi(-z95 * _math.sqrt(2.0 / n)
                           - 1.0))), 6)
            for n in (2, 5, 10, 30)},
        "resolution": {
            f"step_{step:g}": {
                "total_sigma": round(_math.sqrt(
                    1.0 + step ** 2 / 12.0), 6),
                "rounding_variance_percent": round(
                    100.0 * (step ** 2 / 12.0)
                    / (1.0 + step ** 2 / 12.0), 6)}
            for step in assumed_resolution_steps},
        "slope_attenuation": {
            f"gauge_variance_{var:g}": round(
                25.0 / (25.0 + var), 6)
            for var in (1.0, 2.0, 5.0)},
        "false_reject_near_limit_percent": {
            f"distance_sigma_{dist:g}": round(
                100.0 * (1.0 - _phi(dist)), 6)
            for dist in (0.0, 0.5, 1.0, 2.0)},
        "effective_measurement_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.70 * 0.80 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def control_chart_sensitivity(
    assumed_limit_sigmas: tuple[float, ...] = (
        2.0, 2.5, 3.0, 3.5),
    assumed_shift_sigmas: tuple[float, ...] = (
        0.5, 1.0, 1.5, 2.0, 3.0),
    assumed_subgroup_sizes: tuple[int, ...] = (
        1, 4, 9, 16),
    assumed_station_counts: tuple[int, ...] = (
        10, 50, 100),
    assumed_baseline_sizes: tuple[int, ...] = (
        20, 50, 100, 300),
    assumed_autocorrelations: tuple[float, ...] = (
        0.3, 0.5, 0.8, 0.9),
    assumed_ramp_rates: tuple[float, ...] = (
        0.05, 0.1, 0.25),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Control chart: in control is not in tolerance,
    and a quiet chart is not a healthy station.

    Exact arithmetic on assumed premises, not a claim
    about any real station or residual. An assumed
    3-sigma individuals chart false-alarms about
    0.270 percent of points, an average run length in
    control of about 370.4 points; assumed limits of
    2/2.5/3.5 sigma false-alarm about
    4.550/1.242/0.047 percent, run lengths about
    22.0/80.5/2149.3, so limit width trades false
    alarms against detection, never both free. The
    same chart is nearly blind to small shifts: an
    assumed sustained shift of 0.5/1/1.5/2/3 sigma is
    caught per point only about
    0.644/2.278/6.681/15.866/50 percent of the time,
    expected detection after about
    155.22/43.89/14.97/6.30/2 points, and within an
    assumed 24 points only about
    14.368/42.483/80.977/98.417/100 percent -- a day
    of hourly quiet clears almost nothing. Subgroup
    means help only by spending samples: assumed
    subgroups of 1/4/9/16 catch an assumed 1-sigma
    shift about 2.278/15.866/50/84.134 percent per
    subgroup. At fleet scale false alarms are
    routine: assumed 10/50/100 stations charted
    hourly expect about 0.648/3.240/6.480 false
    alarms a day, at least one on about
    47.734/96.100/99.848 percent of days, and assumed
    5/10/20 charts per station raise the any-chart
    false-alarm rate per point to about
    1.343/2.667/5.263 percent. Extra run rules each
    add their own per-window false rate -- 8 points
    one side about 0.781 percent, 2 of 3 beyond
    2 sigma one side about 0.306 percent, 4 of 5
    beyond 1 sigma one side about 0.553 percent --
    and overlapping windows make the union larger
    than the 3-sigma rate alone, never the naive sum.
    Estimated limits move the chart: if the baseline
    sigma estimate is an assumed 0.8/0.9/1.1/1.2
    times the true sigma, the false-alarm rate reads
    about 1.640/0.693/0.097/0.032 percent, run length
    about 61.0/144.2/1034.3/3142.5; an assumed
    baseline of 20/50/100/300 points underestimates
    sigma by more than an assumed 10 percent about
    26.880/16.110/7.970/0.723 percent of the time, so
    a short baseline manufactures either alarm floods
    or blindness. Charting means of consecutive
    correlated samples as if independent inflates
    the mean's variance by about (1+rho)/(1-rho):
    assumed autocorrelation 0.3/0.5/0.8/0.9 makes
    the false-alarm rate about
    2.771/8.326/31.731/49.130 percent instead of
    0.270. Slow drift hides longest: an assumed ramp
    of 0.05/0.1/0.25 sigma per point is detected
    after an expected about 30.45/18.43/9.31 points,
    by which time the shift already reads about
    1.523/1.843/2.328 sigma. In control is not in
    tolerance: a centred process whose tolerance
    half-width is an assumed 2/3/4/6 sigma still
    puts about 4.550/0.270/0.006/0.000 percent of
    output outside tolerance (centred capability
    about 0.667/1/1.333/2), and control limits say
    nothing about that share. Effective monitoring
    multiplies down: nominal 100 percent times
    assumed charted-station share of 85 percent
    times assumed adequate-baseline share of
    80 percent times assumed acted-on-alarm share of
    75 percent reads 51 percent effective. No value
    states any real station, residual or network.
    """
    import math as _math
    for limit in assumed_limit_sigmas:
        if limit <= 0.0:
            raise ValueError("limit sigma must be > 0")
    for shift in assumed_shift_sigmas:
        if shift < 0.0:
            raise ValueError("shift sigma must be >= 0")
    for size in assumed_subgroup_sizes:
        if size <= 0:
            raise ValueError("subgroup size must be > 0")
    for count in assumed_station_counts:
        if count <= 0:
            raise ValueError("stations must be > 0")
    for size in assumed_baseline_sizes:
        if size <= 1:
            raise ValueError("baseline size must be > 1")
    for rho in assumed_autocorrelations:
        if not -1.0 < rho < 1.0:
            raise ValueError("autocorrelation in (-1, 1)")
    for rate in assumed_ramp_rates:
        if rate <= 0.0:
            raise ValueError("ramp rate must be > 0")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    def _detect(shift: float, limit: float = 3.0) -> float:
        return (1.0 - _phi(limit - shift)
                + _phi(-limit - shift))

    false_alarm = _detect(0.0)
    ramps = {}
    for rate in assumed_ramp_rates:
        survival = 1.0
        expected = 0.0
        point = 0
        while survival > 1e-12 and point < 100000:
            point += 1
            expected += survival
            survival *= 1.0 - _detect(rate * point)
        ramps[f"ramp_sigma_per_point_{rate:g}"] = {
            "expected_points_to_detect": round(expected, 6),
            "shift_sigma_at_expected_detection": round(
                rate * expected, 6)}
    return {"control_chart": {
        "limit_width": {
            f"limit_sigma_{limit:g}": {
                "false_alarm_percent": round(
                    100.0 * _detect(0.0, limit), 6),
                "arl_in_control_points": round(
                    1.0 / _detect(0.0, limit), 6)}
            for limit in assumed_limit_sigmas},
        "shift_detection": {
            f"shift_sigma_{shift:g}": {
                "detect_per_point_percent": round(
                    100.0 * _detect(shift), 6),
                "expected_points_to_detect": round(
                    1.0 / _detect(shift), 6),
                "detect_within_24_points_percent": round(
                    100.0 * (1.0 - (1.0 - _detect(shift))
                             ** 24), 6)}
            for shift in assumed_shift_sigmas},
        "subgroup_mean_detection_percent": {
            f"subgroup_{size}": {
                f"shift_sigma_{shift:g}": round(
                    100.0 * _detect(
                        shift * _math.sqrt(size)), 6)
                for shift in (0.5, 1.0, 2.0)}
            for size in assumed_subgroup_sizes},
        "fleet_false_alarms_hourly": {
            f"stations_{count}": {
                "expected_per_day": round(
                    count * 24 * false_alarm, 6),
                "at_least_one_per_day_percent": round(
                    100.0 * (1.0 - (1.0 - false_alarm)
                             ** (count * 24)), 6)}
            for count in assumed_station_counts},
        "charts_per_station_any_false_alarm_percent": {
            f"charts_{charts}": round(
                100.0 * (1.0 - (1.0 - false_alarm)
                         ** charts), 6)
            for charts in (5, 10, 20)},
        "run_rule_per_window_false_percent": {
            "eight_one_side": round(
                100.0 * 2.0 * 0.5 ** 8, 6),
            "two_of_three_beyond_2sigma_one_side": round(
                100.0 * 2.0 * (
                    3.0 * (1.0 - _phi(2.0)) ** 2
                    * _phi(2.0)
                    + (1.0 - _phi(2.0)) ** 3), 6),
            "four_of_five_beyond_1sigma_one_side": round(
                100.0 * 2.0 * (
                    5.0 * (1.0 - _phi(1.0)) ** 4
                    * _phi(1.0)
                    + (1.0 - _phi(1.0)) ** 5), 6)},
        "estimated_sigma_ratio": {
            f"ratio_{ratio:g}": {
                "false_alarm_percent": round(
                    100.0 * _detect(0.0, 3.0 * ratio), 6),
                "arl_in_control_points": round(
                    1.0 / _detect(0.0, 3.0 * ratio), 6)}
            for ratio in (0.8, 0.9, 1.1, 1.2)},
        "baseline_underestimates_sigma_by_over_10_percent": {
            f"baseline_{size}": round(
                100.0 * _phi(
                    -0.1 * _math.sqrt(2.0 * (size - 1))), 6)
            for size in assumed_baseline_sizes},
        "correlated_mean_false_alarm_percent": {
            f"autocorrelation_{rho:g}": round(
                100.0 * _detect(
                    0.0, 3.0 / _math.sqrt(
                        (1.0 + rho) / (1.0 - rho))), 6)
            for rho in assumed_autocorrelations},
        "ramp_drift": ramps,
        "tolerance_capability": {
            f"half_width_sigma_{width:g}": {
                "outside_tolerance_percent": round(
                    100.0 * _detect(0.0, width), 6),
                "centred_capability": round(
                    width / 3.0, 6)}
            for width in (2.0, 3.0, 4.0, 6.0)},
        "effective_monitoring_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.85 * 0.80 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}




def ewma_cusum_sensitivity(
    assumed_lambdas: tuple[float, ...] = (
        0.05, 0.1, 0.2, 0.4, 1.0),
    assumed_shift_sigmas: tuple[float, ...] = (
        0.5, 1.0, 2.0),
    assumed_autocorrelations: tuple[float, ...] = (
        0.3, 0.5, 0.8, 0.9),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """EWMA/CUSUM: memory detects small shifts slowly,
    and tuning decides which shift is visible.

    Exact arithmetic on assumed premises (steady-state
    normal exceedance where stated), not a claim about
    any real station or residual. An EWMA with assumed
    weight lambda has steady sigma sqrt(lambda/(2-lambda))
    in units of the point sigma: assumed lambda of
    0.05/0.1/0.2/0.4/1 reads about
    0.160/0.229/0.333/0.500/1, mean data age about
    19/9/4/1.5/0 points, and its mean reaches 50/90
    percent of a step after about 13.51/44.89,
    6.58/21.85, 3.11/10.32, 1.36/4.51 points (1 for
    lambda 1, the Shewhart limit). Memory buys small-
    shift visibility only in steady state: at an assumed
    3-EWMA-sigma limit the steady exceedance for an
    assumed sustained 0.5-sigma shift reads about
    54.875/20.595/6.681/2.278/0.644 percent per point
    across those lambdas, and for an assumed 1-sigma
    shift about 99.941/91.291/50/15.866/2.278 percent;
    consecutive EWMA points are correlated, so these
    are not independent per-point detection chances
    and 1/p is not a run length. The mean itself may
    never cross: an assumed 0.5-sigma shift mean-crosses
    an assumed 3-sigma limit only at lambda 0.05, after
    about 63.13 points, and never at lambda 0.1 or
    above, where alarms rely on noise riding the shift;
    an assumed 1-sigma shift mean-crosses after about
    12.76/11.06 points at lambda 0.05/0.1 and never at
    0.2 or above. Start-up is not steady state: with
    assumed lambda 0.1 the EWMA sigma is only about
    43.59/58.64/80.70/93.72/99.26 percent of steady
    after an assumed 1/2/5/10/20 points, so steady
    limits applied from point one are wider than
    declared and early false alarms read about
    0/0/0.020/0.137/0.251 percent instead of 0.270.
    Autocorrelation inflates the memory: at assumed
    lambda 0.1, assumed autocorrelation of
    0.3/0.5/0.8/0.9 raises EWMA sigma to about
    0.303/0.373/0.569/0.708 and the steady false
    exceedance at nominal limits to about
    2.294/6.465/22.612/33.106 percent. Memory also
    lingers after the shift ends: at assumed lambda
    0.1 about 90/59.05/34.87/9.85/0.97 percent of the
    EWMA displacement remains an assumed 1/5/10/22/44
    points later, so post-repair alarms can be echo,
    not relapse. CUSUM tuning is a threshold on drift:
    with assumed reference k and decision interval h,
    noise-free drift crosses after h/(shift-k) points
    and never when the shift is at or below k -- at
    assumed k of 0.25 sigma and h of 4 sigma, assumed
    shifts of 0.5/1/2 sigma cross in 16/about 5.33/
    about 2.29 points, at assumed h of 5 in 20/about
    6.67/about 2.86, while at assumed k of 0.5 sigma
    an assumed 0.5-sigma shift never crosses by drift
    at all and assumed 1/2 sigma need 8/about 2.67
    points at h of 4; noise and the reflecting barrier
    move real crossings earlier or later, so drift
    crossing is a tuning bound, not a run length. A
    head start halves the distance: starting at an
    assumed h/2 halves every noise-free crossing time
    above, which is why restart state after an alarm
    is part of the design. Effective small-shift
    monitoring multiplies down: nominal 100 percent
    times assumed charted share of 90 percent times
    assumed tuned-to-the-shift share of 80 percent
    times assumed acted-on share of 75 percent reads
    54 percent effective. No value states any real
    station, residual or network.
    """
    import math as _math
    for lam in assumed_lambdas:
        if not 0.0 < lam <= 1.0:
            raise ValueError("lambda in (0, 1]")
    for shift in assumed_shift_sigmas:
        if shift < 0.0:
            raise ValueError("shift sigma must be >= 0")
    for rho in assumed_autocorrelations:
        if not -1.0 < rho < 1.0:
            raise ValueError("autocorrelation in (-1, 1)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    def _sd(lam: float) -> float:
        return _math.sqrt(lam / (2.0 - lam))

    def _exceed(lam: float, shift: float) -> float:
        sd = _sd(lam)
        return (1.0 - _phi((3.0 * sd - shift) / sd)
                + _phi((-3.0 * sd - shift) / sd))

    def _mean_cross(lam: float, shift: float):
        if shift <= 3.0 * _sd(lam) or lam >= 1.0:
            return None
        return round(_math.log(1.0 - 3.0 * _sd(lam) / shift)
                     / _math.log(1.0 - lam), 6)

    return {"ewma_cusum": {
        "ewma_by_lambda": {
            f"lambda_{lam:g}": {
                "steady_sigma": round(_sd(lam), 6),
                "mean_data_age_points": round(
                    (1.0 - lam) / lam, 6),
                "points_to_50_percent_of_step": round(
                    1.0 if lam >= 1.0 else
                    _math.log(0.5) / _math.log(1.0 - lam), 6),
                "points_to_90_percent_of_step": round(
                    1.0 if lam >= 1.0 else
                    _math.log(0.1) / _math.log(1.0 - lam), 6),
                "steady_exceedance_percent": {
                    f"shift_sigma_{shift:g}": round(
                        100.0 * _exceed(lam, shift), 6)
                    for shift in assumed_shift_sigmas},
                "mean_crossing_points_at_3sigma_limit": {
                    f"shift_sigma_{shift:g}":
                        _mean_cross(lam, shift)
                    for shift in assumed_shift_sigmas}}
            for lam in assumed_lambdas},
        "startup_lambda_0.1": {
            f"points_{t}": {
                "sigma_ratio_to_steady": round(
                    _math.sqrt(1.0 - 0.9 ** (2 * t)), 6),
                "false_exceedance_percent_steady_limits":
                    round(200.0 * (1.0 - _phi(
                        3.0 / _math.sqrt(
                            1.0 - 0.9 ** (2 * t)))), 6)}
            for t in (1, 2, 5, 10, 20)},
        "autocorrelated_lambda_0.1": {
            f"autocorrelation_{rho:g}": {
                "ewma_sigma": round(_math.sqrt(
                    0.1 / 1.9 * (1.0 + 0.9 * rho)
                    / (1.0 - 0.9 * rho)), 6),
                "false_exceedance_percent": round(
                    200.0 * (1.0 - _phi(
                        3.0 * _sd(0.1) / _math.sqrt(
                            0.1 / 1.9 * (1.0 + 0.9 * rho)
                            / (1.0 - 0.9 * rho)))), 6)}
            for rho in assumed_autocorrelations},
        "echo_after_shift_ends_lambda_0.1_percent": {
            f"points_later_{t}": round(100.0 * 0.9 ** t, 6)
            for t in (1, 5, 10, 22, 44)},
        "cusum_noise_free_crossing_points": {
            f"k_{k:g}_h_{h:g}": {
                f"shift_sigma_{shift:g}": (
                    None if shift <= k else round(
                        h / (shift - k), 6))
                for shift in (0.25, 0.5, 1.0, 2.0)}
            for k in (0.25, 0.5) for h in (4.0, 5.0)},
        "cusum_head_start_half_h_crossing_points": {
            f"k_{k:g}_h_{h:g}": {
                f"shift_sigma_{shift:g}": (
                    None if shift <= k else round(
                        0.5 * h / (shift - k), 6))
                for shift in (0.5, 1.0, 2.0)}
            for k in (0.25, 0.5) for h in (4.0, 5.0)},
        "effective_small_shift_monitoring_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.80 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def acceptance_sampling_sensitivity(
    assumed_plans: tuple[tuple[int, int], ...] = (
        (20, 0), (50, 1), (100, 2), (200, 5), (500, 10)),
    assumed_defect_percents: tuple[float, ...] = (
        0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Acceptance sampling: an accepted lot is not a
    good lot, and the plan is its operating curve.

    Exact binomial arithmetic on assumed premises,
    not a claim about any real lot, station or
    delivery. A single-sampling plan with assumed
    sample n and acceptance number c accepts a lot
    with assumed defect share p with probability
    Pa = sum_{k<=c} C(n,k) p^k (1-p)^(n-k). Assumed
    plans (n,c) of (20,0)/(50,1)/(100,2)/(200,5)/
    (500,10) accept an assumed 1-percent-defective
    lot about 81.791/91.056/92.063/98.398/98.676
    percent of the time and an assumed 5-percent-
    defective lot about 35.849/27.943/11.826/6.234/
    0.046 percent, so producer risk at an assumed
    1 percent and consumer risk at an assumed
    5 percent are read off the same curve and
    neither is zero. Bigger n steepens the curve
    only when c/n falls with it: at an assumed
    2 percent defective the same plans accept about
    66.761/73.577/67.669/78.672/58.304 percent, so
    the (200,5) plan is more lenient there than
    (100,2) despite double the sample. Zero
    acceptance is expensive proof: a c=0 plan needs
    an assumed n of 299/149/59/29 for Pa to fall to
    5 percent at assumed defect shares of
    1/2/5/10 percent, so a clean small sample
    absolves almost nothing. Rectifying inspection
    caps outgoing quality only by inspecting the
    rejected lots: with assumed lot size 1000 the
    average total inspected for (100,2) reads about
    171.4/893.6/998.2 units at assumed defect
    shares of 1/5/10 percent, and the large-lot
    average outgoing quality p*Pa peaks (AOQL) at
    about 1.795/1.670/1.369/1.587/1.308 percent for
    the five plans, again not monotone in n.
    Imperfect inspection rewrites p: at assumed
    5 percent defective, inspector sensitivity of
    an assumed 100/90/80/50 percent raises (100,2)
    acceptance from about 11.826 to 16.716/23.214/
    54.219 percent, while assumed false-positive
    rates of 0/0.5/1/2 percent on an assumed
    1-percent-defective lot at assumed 90 percent
    sensitivity cut acceptance to about 93.796/
    83.574/70.671/44.761 percent, so the inspector
    is part of the plan. Clustered defects break
    the binomial premise: a mixture half clean and
    half assumed 10-percent-defective (same assumed
    5 percent mean) is accepted by (100,2) about
    50.097 percent of the time against 11.826
    percent homogeneous, and an assumed 90/10
    mixture of 1/41 percent defective (same mean)
    about 82.856 percent, so sampling must be
    random across the lot or the curve is fiction.
    Effective lot screening multiplies down:
    nominal 100 percent times assumed sampled share
    of 90 percent times assumed truly-random share
    of 85 percent times assumed acted-on share of
    80 percent reads 61.2 percent effective. No
    value states any real lot or delivery.
    """
    import math as _math
    for n, c in assumed_plans:
        if n <= 0 or not 0 <= c <= n:
            raise ValueError("plan needs 0 <= c <= n, n > 0")
    for pct in assumed_defect_percents:
        if not 0.0 <= pct <= 100.0:
            raise ValueError("defect percent in [0, 100]")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _pa(n: int, c: int, p: float) -> float:
        return sum(_math.comb(n, k) * p ** k
                   * (1.0 - p) ** (n - k)
                   for k in range(c + 1))

    def _aoql(n: int, c: int) -> dict[str, float]:
        best_p, best = 0.0, 0.0
        for i in range(1, 3000):
            p = i / 10000.0
            value = p * _pa(n, c, p)
            if value > best:
                best, best_p = value, p
        return {"aoql_percent": round(100.0 * best, 6),
                "at_defect_percent": round(
                    100.0 * best_p, 6)}

    return {"acceptance_sampling": {
        "acceptance_percent_by_plan": {
            f"n_{n}_c_{c}": {
                f"defect_percent_{pct:g}": round(
                    100.0 * _pa(n, c, pct / 100.0), 6)
                for pct in assumed_defect_percents}
            for n, c in assumed_plans},
        "zero_acceptance_n_for_pa_5_percent": {
            f"defect_percent_{pct:g}": _math.ceil(
                _math.log(0.05)
                / _math.log(1.0 - pct / 100.0))
            for pct in (1.0, 2.0, 5.0, 10.0)},
        "rectifying_ati_lot_1000": {
            f"n_{n}_c_{c}": {
                f"defect_percent_{pct:g}": round(
                    n + (1.0 - _pa(n, c, pct / 100.0))
                    * (1000 - n), 6)
                for pct in (1.0, 5.0, 10.0)}
            for n, c in assumed_plans},
        "aoql_large_lot": {
            f"n_{n}_c_{c}": _aoql(n, c)
            for n, c in assumed_plans},
        "inspector_sensitivity_n_100_c_2_"
        "defect_5_percent": {
            f"sensitivity_{s:g}": round(
                100.0 * _pa(100, 2, 0.05 * s), 6)
            for s in (1.0, 0.9, 0.8, 0.5)},
        "false_positive_n_100_c_2_defect_1_percent_"
        "sensitivity_0.9": {
            f"false_positive_percent_{f:g}": round(
                100.0 * _pa(100, 2,
                            0.01 * 0.9 + 0.99 * f / 100.0),
                6)
            for f in (0.0, 0.5, 1.0, 2.0)},
        "clustered_defects_n_100_c_2_percent": {
            "homogeneous_defect_5_percent": round(
                100.0 * _pa(100, 2, 0.05), 6),
            "half_clean_half_10_percent": round(
                100.0 * 0.5 * (_pa(100, 2, 0.0)
                               + _pa(100, 2, 0.10)), 6),
            "mixture_90_at_1_10_at_41_percent": round(
                100.0 * (0.9 * _pa(100, 2, 0.01)
                         + 0.1 * _pa(100, 2, 0.41)), 6)},
        "effective_lot_screening_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.85 * 0.80
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def double_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.5, 1.0, 2.0, 3.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Double sampling: a smaller average sample is
    not the same plan, and the second sample is a
    second chance.

    Exact binomial arithmetic on assumed premises,
    not a claim about any real lot or delivery.
    Assumed double plan: first sample 50, accept at
    0 defects, reject at 3 or more, otherwise a
    second sample of 50 and accept at 2 or fewer
    defects in total; assumed single comparator
    (100,2). The double plan accepts assumed
    0.5/1/2/3/5/10-percent-defective lots about
    98.750/92.899/70.525/46.103/15.362/0.652
    percent of the time against about 98.590/
    92.063/67.669/41.978/11.826/0.194 percent for
    the single plan, so it is more lenient at every
    stated point and about 3.3 times as lenient at
    an assumed 10 percent: average-sample savings
    bought a different operating curve. Average
    sample number (ASN) reads about 60.98/69.06/
    77.87/79.64/73.18/55.33 units at those defect
    shares, saving about 39.02/30.94/22.13/20.36/
    26.82/44.67 units against 100, and peaks near
    79.70 units at an assumed 2.83 percent
    defective, so the saving is smallest exactly
    in the indifference zone where decisions are
    hardest. The second sample is taken about
    21.963/38.118/55.740/59.273/46.359/10.657
    percent of the time; at an assumed 7-day
    second-sample delay that is an expected delay
    of about 2.668/3.902/3.245 days at assumed
    1/2/5 percent defective, before any dispute.
    Curtailment (stop as soon as rejection is
    certain) cuts ASN further, to about 60.73/
    67.61/71.55/67.64/53.54/29.83, but only by
    inspecting bad lots least, so curtailed data
    cannot estimate the defect share. Where the
    second sample is drawn rewrites the plan: at
    an assumed 5 percent defective in the first
    sample, a second sample from a sublot with
    assumed 0/half/equal/double defect share
    accepts about 54.053/28.087/15.362/8.513
    percent of the time. Re-presenting a rejected
    lot is optional stopping: an assumed
    5-percent-defective lot accepted about
    15.362 percent once is accepted at least once
    in an assumed 2/3/5/10 independent
    re-presentations about 28.364/39.368/56.565/
    81.134 percent of the time. Effective staged
    screening multiplies down: nominal 100 percent
    times assumed sampled share of 90 percent
    times assumed pre-registered-plan share of
    85 percent times assumed acted-on share of
    75 percent reads 57.375 percent effective.
    No value states any real lot or delivery.
    """
    import math as _math
    for pct in assumed_defect_percents:
        if not 0.0 <= pct <= 100.0:
            raise ValueError("defect percent in [0, 100]")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _pmf(n: int, k: int, p: float) -> float:
        return (_math.comb(n, k) * p ** k
                * (1.0 - p) ** (n - k))

    def _cum(n: int, c: int, p: float) -> float:
        if c < 0:
            return 0.0
        return sum(_pmf(n, k, p) for k in range(c + 1))

    def _double(p: float, p2: float | None = None):
        q = p if p2 is None else p2
        pa = _cum(50, 0, p) + sum(
            _pmf(50, d, p) * _cum(50, 2 - d, q)
            for d in (1, 2))
        p_second = sum(_pmf(50, d, p) for d in (1, 2))
        return pa, p_second, 50.0 + 50.0 * p_second

    def _curtailed_asn(p: float) -> float:
        total = sum(_cum(t, 2, p) for t in range(50))
        for d1 in (1, 2):
            total += _pmf(50, d1, p) * sum(
                _cum(t, 2 - d1, p) for t in range(50))
        return total

    best_asn, best_pct = 0.0, 0.0
    for i in range(1, 2000):
        asn = _double(i / 10000.0)[2]
        if asn > best_asn:
            best_asn, best_pct = asn, i / 100.0
    pa5 = _double(0.05)[0]
    return {"double_sampling": {
        "acceptance_percent_by_defect": {
            f"defect_percent_{pct:g}": {
                "double_50_0_3_50_2": round(
                    100.0 * _double(pct / 100.0)[0], 6),
                "single_100_2": round(
                    100.0 * _cum(100, 2, pct / 100.0), 6),
                "second_sample_percent": round(
                    100.0 * _double(pct / 100.0)[1], 6),
                "average_sample_number": round(
                    _double(pct / 100.0)[2], 6),
                "asn_saving_vs_100": round(
                    100.0 - _double(pct / 100.0)[2], 6),
                "curtailed_asn": round(
                    _curtailed_asn(pct / 100.0), 6),
                "expected_delay_days_assumed_7": round(
                    7.0 * _double(pct / 100.0)[1], 6)}
            for pct in assumed_defect_percents},
        "maximum_asn": {
            "asn": round(best_asn, 6),
            "at_defect_percent": round(best_pct, 6)},
        "second_sample_bias_percent": {
            f"defect_percent_{pct:g}": {
                f"second_share_factor_{f:g}": round(
                    100.0 * _double(pct / 100.0,
                                    pct / 100.0 * f)[0], 6)
                for f in (0.0, 0.5, 1.0, 2.0)}
            for pct in (1.0, 2.0, 5.0)},
        "re_presented_lot_defect_5_percent": {
            f"attempts_{k}": round(
                100.0 * (1.0 - (1.0 - pa5) ** k), 6)
            for k in (1, 2, 3, 5, 10)},
        "effective_staged_screening_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.85 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def sequential_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.5, 1.0, 2.0, 3.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Sequential sampling: stopping when the data
    look convincing is not a fixed sample, and
    nominal error rates are not delivered ones.

    Exact dynamic-programming arithmetic on
    assumed premises, not a claim about any real
    lot or delivery. Assumed sequential
    probability ratio test between assumed
    1-percent and assumed 5-percent defective,
    nominal assumed producer and consumer risks
    of 5 percent each, so the log-likelihood
    boundaries sit at about +/-2.944, each defect
    adds about 1.609 and each good unit subtracts
    about 0.0412: acceptance alone needs 72 good
    units with no defect, while 2 defects inside
    the first 8 units already reject. Delivered
    acceptance at assumed 0.5/1/2/3/5/10 percent
    defective reads about 99.670/97.114/73.828/
    35.727/4.990/0.058 percent, so the delivered
    producer risk at an assumed 1 percent is
    about 2.886 percent, not the nominal 5,
    because the coarse defect step overshoots
    the rejection boundary (expected stopped
    log-likelihood about 3.420 there and about
    3.575 at an assumed 5 percent, against the
    2.944 boundary, while acceptance overshoot
    is only about -2.969): discrete steps make
    the two delivered risks asymmetric. Average
    sample number reads about 89.37/112.55/
    155.58/145.13/78.66/29.57 units at those
    defect shares and peaks near 158.80 units
    at an assumed 2.30 percent defective,
    against the smallest assumed fixed plan
    meeting both nominal risks, n=181 with
    acceptance number 4 (delivered risks about
    3.633 and 4.916 percent), so sequential
    sampling saves most where the lot is clearly
    good or bad and least in between. Truncation
    is a different test: stopped at an assumed
    100 units, about 49.373/63.431/27.875 percent
    of lots at assumed 1/2/5 percent defective
    are still undecided, and at an assumed 200
    units about 6.983/22.846/5.242 percent, so a
    forced decision at the cap needs its own
    declared rule and risks. Peeking without
    sequential boundaries destroys the nominal
    rate: rejecting as soon as the count crosses
    a naive one-sided 5-percent fixed-horizon
    threshold, checked after every unit up to an
    assumed 100, falsely rejects an assumed
    1-percent-defective lot about 26.876 percent
    of the time, and about 31.110 percent up to
    an assumed 200. Effective sequential
    screening multiplies down: nominal 100
    percent times assumed sampled share of 90
    percent times assumed pre-registered-boundary
    share of 80 percent times assumed acted-on
    share of 75 percent reads 54 percent
    effective. No value states any real lot or
    delivery.
    """
    import math as _math
    for pct in assumed_defect_percents:
        if not 0.0 <= pct <= 100.0:
            raise ValueError("defect percent in [0, 100]")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")
    p0, p1, alpha, beta = 0.01, 0.05, 0.05, 0.05
    upper = _math.log((1.0 - beta) / alpha)
    lower = _math.log(beta / (1.0 - alpha))
    step_defect = _math.log(p1 / p0)
    step_good = _math.log((1.0 - p1) / (1.0 - p0))

    def _sprt(p: float, n_max: int = 1000):
        states = {0: 1.0}
        accept = reject = asn = 0.0
        llr_accept = llr_reject = 0.0
        for n in range(1, n_max + 1):
            new: dict[int, float] = {}
            for d, prob in states.items():
                for dd, pp in ((d + 1, p), (d, 1.0 - p)):
                    llr = dd * step_defect + (n - dd) * step_good
                    w = prob * pp
                    if llr >= upper:
                        reject += w
                        asn += w * n
                        llr_reject += w * llr
                    elif llr <= lower:
                        accept += w
                        asn += w * n
                        llr_accept += w * llr
                    else:
                        new[dd] = new.get(dd, 0.0) + w
            states = new
            if not states:
                break
        undecided = sum(states.values())
        asn += undecided * n_max
        return accept, reject, asn, undecided, \
            llr_accept, llr_reject

    def _cum(n: int, c: int, p: float) -> float:
        return sum(_math.comb(n, k) * p ** k
                   * (1.0 - p) ** (n - k)
                   for k in range(c + 1))

    fixed = None
    for n in range(10, 400):
        for c in range(15):
            if (1.0 - _cum(n, c, p0) <= alpha
                    and _cum(n, c, p1) <= beta):
                fixed = (n, c)
                break
        if fixed:
            break
    best_asn, best_pct = 0.0, 0.0
    for i in range(10, 1000, 5):
        asn = _sprt(i / 10000.0)[2]
        if asn > best_asn:
            best_asn, best_pct = asn, i / 100.0

    def _peek(p: float, n_max: int) -> float:
        states = {0: 1.0}
        rejected = 0.0
        for n in range(1, n_max + 1):
            threshold = (n * p0 + 1.645
                         * _math.sqrt(n * p0 * (1.0 - p0)))
            new: dict[int, float] = {}
            for d, prob in states.items():
                for dd, pp in ((d + 1, p), (d, 1.0 - p)):
                    w = prob * pp
                    if dd > threshold:
                        rejected += w
                    else:
                        new[dd] = new.get(dd, 0.0) + w
            states = new
        return rejected

    rows = {}
    for pct in assumed_defect_percents:
        pa, pr, asn, _und, la, lr = _sprt(pct / 100.0)
        rows[f"defect_percent_{pct:g}"] = {
            "acceptance_percent": round(100.0 * pa, 6),
            "rejection_percent": round(100.0 * pr, 6),
            "average_sample_number": round(asn, 6),
            "expected_stopped_llr_accept": round(
                la / pa, 6) if pa else 0.0,
            "expected_stopped_llr_reject": round(
                lr / pr, 6) if pr else 0.0}
    return {"sequential_sampling": {
        "boundaries": {
            "upper_llr": round(upper, 6),
            "lower_llr": round(lower, 6),
            "step_defect": round(step_defect, 6),
            "step_good": round(step_good, 6),
            "good_units_to_accept_alone": int(
                _math.ceil(lower / step_good))},
        "acceptance_percent_by_defect": rows,
        "maximum_asn": {
            "asn": round(best_asn, 6),
            "at_defect_percent": round(best_pct, 6)},
        "smallest_fixed_plan": {
            "n": fixed[0], "acceptance_number": fixed[1],
            "producer_risk_percent": round(
                100.0 * (1.0 - _cum(fixed[0], fixed[1], p0)), 6),
            "consumer_risk_percent": round(
                100.0 * _cum(fixed[0], fixed[1], p1), 6)},
        "truncation_undecided_percent": {
            f"cap_{cap}": {
                f"defect_percent_{pct:g}": round(
                    100.0 * _sprt(pct / 100.0, cap)[3], 6)
                for pct in (1.0, 2.0, 5.0)}
            for cap in (100, 200)},
        "naive_peeking_false_reject_percent": {
            f"up_to_{cap}": round(
                100.0 * _peek(p0, cap), 6)
            for cap in (100, 200)},
        "effective_sequential_screening_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.80 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def variables_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.5, 1.0, 2.0, 3.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Variables sampling: measuring how far is
    cheaper than counting how many, until the
    sigma or the shape is wrong.

    Exact normal arithmetic plus deterministic
    quadrature on assumed premises, not a claim
    about any real lot or delivery. Assumed
    one-sided upper specification limit, assumed
    normal quality index Q = (limit - mean) /
    sigma, so assumed 1-percent and 5-percent
    defective lots sit at Q about 2.326 and
    1.645, and assumed producer and consumer
    risks of 5 percent each. With sigma assumed
    known, accept when the sample mean plus
    k sigma stays under the limit: k about
    1.986 and n about 23.30, so n=24 delivers
    risks about 4.753 and 4.753 percent,
    against the assumed attributes plan
    n=181, acceptance number 4 from the
    sequential round -- measuring is about
    7.5 times cheaper than counting, if sigma
    and shape are truly known. Estimating
    sigma from the same sample (accept when
    (limit - mean) / s reaches k) raises the
    smallest assumed plan to n=70 with k about
    1.990, about 2.9 times the known-sigma n
    and still about 2.6 times cheaper than
    attributes: s at n=24 would wander with
    coefficient of variation about 14.74
    percent and fall under 0.8 sigma about
    9.561 percent of the time, against about
    8.51 percent and 0.863 percent at n=70.
    The saving is bought with premises. If
    true sigma is an assumed 1.25 times the
    assumed sigma, a lot truly 5-percent
    defective is accepted about 60.879 percent
    of the time by the known-sigma plan, not
    about 4.753, and a lot at the nominal
    1-percent distance is really about 3.137
    percent defective yet accepted about
    90.914 percent; at an assumed 1.5 times,
    about 6.046 percent defective and about
    86.712 percent accepted. Same mean and
    sigma distance Q about 2.326 is not the
    same defect share under another assumed
    shape: about 1.000 percent normal, about
    1.449 logistic, about 1.499 t with 5
    degrees of freedom, about 1.863 Laplace
    and 0 uniform, all scaled to unit
    variance. Measurement error inflates the
    observed sigma and shrinks the effective
    Q: assumed measurement sigma of 0.3/0.5/1.0
    times process sigma cuts acceptance of an
    assumed 1-percent lot under the
    unknown-sigma plan from 95.000 to about
    88.122/68.368/4.992 percent, rejecting
    good lots for the gauge, not the process.
    Effective variables screening multiplies
    down: nominal 100 percent times assumed
    measured share of 90 percent times assumed
    sigma-and-shape-verified share of 70
    percent times assumed acted-on share of
    75 percent reads 47.25 percent effective.
    No value states any real lot or delivery.
    """
    import math as _math
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + _math.erf(x / _math.sqrt(2.0)))

    def _phi_inv(p: float) -> float:
        lo, hi = -10.0, 10.0
        for _ in range(100):
            mid = (lo + hi) / 2.0
            if _phi(mid) < p:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0

    q0, q1 = _phi_inv(0.99), _phi_inv(0.95)
    z95 = _phi_inv(0.95)
    k_known = (q0 + q1) / 2.0
    n_exact = (2.0 * z95 / (q0 - q1)) ** 2
    n_known = _math.ceil(n_exact)

    def _nodes(n: int, steps: int = 600, top: float = 3.0):
        nu = n - 1
        logc = (_math.log(2.0 * nu)
                - (nu / 2.0) * _math.log(2.0)
                - _math.lgamma(nu / 2.0)
                + (nu / 2.0 - 1.0) * _math.log(nu))
        h = top / steps
        out = []
        for i in range(steps + 1):
            u = i * h
            dens = 0.0 if u == 0.0 else _math.exp(
                logc + (nu - 1) * _math.log(u)
                - nu * u * u / 2.0)
            weight = h / 3.0 * (
                1 if i in (0, steps)
                else (4 if i % 2 else 2))
            out.append((u, weight * dens))
        return out

    def _pa_unknown(nodes, n: int, k: float,
                    q: float) -> float:
        root_n = _math.sqrt(n)
        return sum(w * _phi(root_n * (q - k * u))
                   for u, w in nodes)

    n_unknown = k_unknown = None
    nodes_unknown = None
    for n in range(n_known, 400):
        nodes = _nodes(n)
        lo, hi = 0.0, 4.0
        for _ in range(45):
            mid = (lo + hi) / 2.0
            if _pa_unknown(nodes, n, mid, q0) > 0.95:
                lo = mid
            else:
                hi = mid
        k_try = (lo + hi) / 2.0
        if _pa_unknown(nodes, n, k_try, q1) <= 0.05:
            n_unknown, k_unknown = n, k_try
            nodes_unknown = nodes
            break

    def _cum(n: int, c: int, p: float) -> float:
        return sum(_math.comb(n, i) * p ** i
                   * (1.0 - p) ** (n - i)
                   for i in range(c + 1))

    def _chi2_cdf(x: float, nu: int,
                  steps: int = 2000) -> float:
        logc = (-(nu / 2.0) * _math.log(2.0)
                - _math.lgamma(nu / 2.0))
        h = x / steps

        def _f(v: float) -> float:
            return 0.0 if v == 0.0 else _math.exp(
                logc + (nu / 2.0 - 1.0) * _math.log(v)
                - v / 2.0)
        total = _f(0.0) + _f(x)
        for i in range(1, steps):
            total += (4 if i % 2 else 2) * _f(i * h)
        return total * h / 3.0

    def _t5_tail_percent(q: float) -> float:
        df = 5
        start = q / _math.sqrt((df - 2) / df)
        const = (_math.gamma((df + 1) / 2.0)
                 / (_math.sqrt(df * _math.pi)
                    * _math.gamma(df / 2.0)))
        steps, top = 4000, 100.0
        h = (top - start) / steps

        def _f(t: float) -> float:
            return const * (1.0 + t * t / df) ** (
                -(df + 1) / 2.0)
        total = _f(start) + _f(top)
        for i in range(1, steps):
            total += (4 if i % 2 else 2) * _f(start + i * h)
        return 100.0 * total * h / 3.0

    rows = {}
    for pct in assumed_defect_percents:
        q = _phi_inv(1.0 - pct / 100.0)
        rows[f"defect_percent_{pct:g}"] = {
            "quality_index_q": round(q, 6),
            "known_sigma_acceptance_percent": round(
                100.0 * _phi(_math.sqrt(n_known)
                             * (q - k_known)), 6),
            "unknown_sigma_acceptance_percent": round(
                100.0 * _pa_unknown(
                    nodes_unknown, n_unknown,
                    k_unknown, q), 6),
            "attributes_181_4_acceptance_percent": round(
                100.0 * _cum(181, 4, pct / 100.0), 6)}
    return {"variables_sampling": {
        "quality_indices": {
            "q_at_1_percent": round(q0, 6),
            "q_at_5_percent": round(q1, 6)},
        "known_sigma_plan": {
            "k": round(k_known, 6),
            "n_exact": round(n_exact, 6),
            "n": n_known,
            "producer_risk_percent": round(
                100.0 * (1.0 - _phi(
                    _math.sqrt(n_known) * (q0 - k_known))), 6),
            "consumer_risk_percent": round(
                100.0 * _phi(
                    _math.sqrt(n_known) * (q1 - k_known)), 6)},
        "unknown_sigma_plan": {
            "k": round(k_unknown, 6),
            "n": n_unknown,
            "producer_risk_percent": round(
                100.0 * (1.0 - _pa_unknown(
                    nodes_unknown, n_unknown,
                    k_unknown, q0)), 6),
            "consumer_risk_percent": round(
                100.0 * _pa_unknown(
                    nodes_unknown, n_unknown,
                    k_unknown, q1), 6)},
        "sample_size_ratios": {
            "attributes_over_known_sigma": round(
                181.0 / n_known, 6),
            "attributes_over_unknown_sigma": round(
                181.0 / n_unknown, 6),
            "unknown_over_known_sigma": round(
                n_unknown / n_known, 6)},
        "acceptance_percent_by_defect": rows,
        "sigma_misspecification_known_plan": {
            f"true_sigma_ratio_{ratio:g}": {
                "true_defect_percent_at_nominal_distance":
                    round(100.0 * (1.0 - _phi(q0 / ratio)), 6),
                "acceptance_percent_at_nominal_distance":
                    round(100.0 * _phi(
                        _math.sqrt(n_known)
                        * (q0 - k_known) / ratio), 6),
                "acceptance_percent_truly_5_percent":
                    round(100.0 * _phi(
                        _math.sqrt(n_known)
                        * (ratio * q1 - k_known) / ratio), 6)}
            for ratio in (0.8, 1.0, 1.25, 1.5)},
        "defect_percent_same_q_by_shape": {
            "normal": round(100.0 * (1.0 - _phi(q0)), 6),
            "logistic": round(
                100.0 / (1.0 + _math.exp(
                    _math.pi * q0 / _math.sqrt(3.0))), 6),
            "t_5_degrees": round(_t5_tail_percent(q0), 6),
            "laplace": round(
                50.0 * _math.exp(-_math.sqrt(2.0) * q0), 6),
            "uniform": 0.0 if q0 > _math.sqrt(3.0) else round(
                100.0 * (0.5 - q0 / (2.0 * _math.sqrt(3.0))), 6)},
        "measurement_error_unknown_plan": {
            f"gauge_ratio_{ratio:g}": {
                "acceptance_percent_at_1_percent": round(
                    100.0 * _pa_unknown(
                        nodes_unknown, n_unknown, k_unknown,
                        q0 / _math.sqrt(1.0 + ratio ** 2)), 6),
                "acceptance_percent_at_5_percent": round(
                    100.0 * _pa_unknown(
                        nodes_unknown, n_unknown, k_unknown,
                        q1 / _math.sqrt(1.0 + ratio ** 2)), 6)}
            for ratio in (0.3, 0.5, 1.0)},
        "sample_sigma_wander": {
            f"n_{n}": {
                "coefficient_of_variation_percent": round(
                    100.0 / _math.sqrt(2.0 * (n - 1)), 6),
                "percent_below_0_8_sigma": round(
                    100.0 * _chi2_cdf(0.64 * (n - 1), n - 1), 6),
                "percent_above_1_2_sigma": round(
                    100.0 * (1.0 - _chi2_cdf(
                        1.44 * (n - 1), n - 1)), 6)}
            for n in (n_known, n_unknown)},
        "effective_variables_screening_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.90 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def skip_lot_inspection_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.5, 1.0, 2.0, 3.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Skip-lot inspection: inspecting fewer
    lots is not the same protection, and the
    saving itself depends on quality staying
    good.

    Exact binomial plus exact Markov-chain
    arithmetic on assumed premises, not a
    claim about any real lot or delivery.
    Assumed plan n=100 with acceptance number
    2 on every inspected lot; assumed
    qualification after 10 consecutive
    accepted lots; in the skip phase an
    assumed 1 lot in 4 is inspected at
    random, skipped lots pass unexamined,
    and any rejection returns to full
    inspection and requalification. Rejected
    lots are assumed rectified perfectly, so
    outgoing quality is the defect share
    times the share of lots passing
    unrectified. In steady state at assumed
    0.5/1/2/3/5/10 percent defective the
    inspected share reads about
    27.756/43.251/94.305/99.949/100/100
    percent: the nominal 1-in-4 saving is
    nearly delivered only at the best
    assumed quality, because at an assumed
    1 percent the plan itself rejects about
    7.937 percent of inspected lots and each
    rejection knocks the stream out of the
    skip phase for a fresh run of 10. Lot
    acceptance reads about 99.609/96.567/
    69.510/42.007/11.826/0.194 percent and
    outgoing quality about 0.498/0.966/
    1.390/1.260/0.591/0.019 percent, barely
    above full inspection in steady state,
    because bad quality almost never stays
    qualified: qualifying at all takes 10
    straight acceptances, about 86.759
    percent likely at an assumed 0.5 percent
    defective, 43.736 at 1, 2.013 at 2 and
    about 0.017 at 3. The exposure is the
    transition, not the steady state. If
    quality shifts while already in the skip
    phase to an assumed 2/3/5 percent
    defective, the mean wait for the
    rejection that ends skipping is about
    12.372/6.894/4.537 lots against about
    3.093/1.723/1.134 under full inspection,
    and the shift survives 10 lots uncaught
    about 43.049/20.863/8.289 percent of the
    time against about 2.013/0.017/0.000;
    at an assumed 1-in-10 inspection rate a
    shift to 5 percent survives 10 lots
    about 39.730 percent of the time.
    Clustering breaks the average: an
    assumed stream averaging 1 percent
    defective as 1 lot in 10 at 10 percent
    and the rest clean passes a bad lot
    about 0.194 percent of the time under
    full inspection but about 75.049 percent
    in the skip phase, where 3 lots in 4 are
    never looked at, for outgoing quality
    about 0.750 percent against about 0.002.
    If which lots will be inspected is
    predictable, a bad lot routed to a
    skipped slot passes 100 percent of the
    time, so selection must be random and
    unannounced. Effective skip-lot control
    multiplies down: nominal 100 percent
    times assumed verified-history share of
    80 percent times assumed random-
    unannounced-selection share of 70
    percent times assumed acted-on share of
    75 percent reads 42 percent effective.
    No value states any real lot or delivery.
    """
    import math as _math
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _pa(p: float, n: int = 100, c: int = 2) -> float:
        return sum(_math.comb(n, i) * p ** i
                   * (1.0 - p) ** (n - i)
                   for i in range(c + 1))

    def _steady(p: float, qualify: int = 10,
                fraction: float = 0.25) -> dict:
        accept = _pa(p)
        reject = 1.0 - accept
        states = qualify + 1
        trans = [[0.0] * states for _ in range(states)]
        for streak in range(qualify):
            trans[streak][0] += reject
            nxt = (streak + 1 if streak + 1 < qualify
                   else qualify)
            trans[streak][nxt] += accept
        trans[qualify][0] += fraction * reject
        trans[qualify][qualify] += 1.0 - fraction * reject
        rows = [[(1.0 if j == k else 0.0) - trans[k][j]
                 for k in range(states)]
                for j in range(states)]
        rhs = [0.0] * states
        rows[-1] = [1.0] * states
        rhs[-1] = 1.0
        for col in range(states):
            pivot = max(range(col, states),
                        key=lambda r: abs(rows[r][col]))
            rows[col], rows[pivot] = rows[pivot], rows[col]
            rhs[col], rhs[pivot] = rhs[pivot], rhs[col]
            for r in range(states):
                if r != col and rows[r][col]:
                    factor = rows[r][col] / rows[col][col]
                    for cc in range(col, states):
                        rows[r][cc] -= factor * rows[col][cc]
                    rhs[r] -= factor * rhs[col]
        pi = [rhs[r] / rows[r][r] for r in range(states)]
        inspected = sum(pi[:qualify]) + fraction * pi[qualify]
        lot_acceptance = 1.0 - inspected * reject
        return {
            "plan_acceptance_percent": round(
                100.0 * accept, 6),
            "skip_phase_share_percent": round(
                100.0 * pi[qualify], 6),
            "inspected_share_percent": round(
                100.0 * inspected, 6),
            "lot_acceptance_percent": round(
                100.0 * lot_acceptance, 6),
            "outgoing_defect_percent": round(
                100.0 * p * lot_acceptance, 6),
            "full_inspection_outgoing_defect_percent":
                round(100.0 * p * accept, 6),
            "qualification_run_percent": round(
                100.0 * accept ** qualify, 6)}

    def _shift(p: float, fraction: float) -> dict:
        per_lot = fraction * (1.0 - _pa(p))
        return {
            "mean_lots_to_rejection": round(
                1.0 / per_lot, 6),
            "expected_lots_passed_before_rejection": round(
                (1.0 - per_lot) / per_lot, 6),
            "percent_surviving_10_lots": round(
                100.0 * (1.0 - per_lot) ** 10, 6),
            "percent_surviving_20_lots": round(
                100.0 * (1.0 - per_lot) ** 20, 6)}

    bad_lot_acceptance = _pa(0.10)
    return {"skip_lot_inspection": {
        "assumed_rule": {
            "plan_n": 100,
            "acceptance_number": 2,
            "qualification_consecutive_acceptances": 10,
            "skip_phase_inspected_fraction": 0.25},
        "steady_state_by_defect": {
            f"defect_percent_{pct:g}": _steady(pct / 100.0)
            for pct in assumed_defect_percents},
        "inspected_fraction_variants": {
            f"fraction_{fraction:g}": {
                f"defect_percent_{pct:g}": _steady(
                    pct / 100.0, fraction=fraction)
                for pct in (1.0, 2.0, 5.0)}
            for fraction in (0.5, 0.25, 0.1)},
        "qualification_length_variants": {
            f"qualify_{qualify}": {
                f"defect_percent_{pct:g}": _steady(
                    pct / 100.0, qualify=qualify)
                for pct in (1.0, 5.0)}
            for qualify in (5, 10, 20)},
        "shift_from_skip_phase": {
            f"defect_percent_{pct:g}": {
                f"fraction_{fraction:g}": _shift(
                    pct / 100.0, fraction)
                for fraction in (1.0, 0.25, 0.1)}
            for pct in (2.0, 3.0, 5.0, 10.0)},
        "clustered_stream": {
            "assumed_bad_lot_share_percent": 10.0,
            "assumed_bad_lot_defect_percent": 10.0,
            "assumed_mean_defect_percent": 1.0,
            "bad_lot_pass_percent_full_inspection": round(
                100.0 * bad_lot_acceptance, 6),
            "bad_lot_pass_percent_skip_phase": round(
                100.0 * (0.75 + 0.25 * bad_lot_acceptance), 6),
            "outgoing_defect_percent_full_inspection": round(
                10.0 * 0.1 * bad_lot_acceptance, 6),
            "outgoing_defect_percent_skip_phase": round(
                10.0 * 0.1 * (0.75
                              + 0.25 * bad_lot_acceptance), 6),
            "bad_lot_pass_percent_predictable_selection":
                100.0},
        "effective_skip_lot_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def continuous_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0, 5.0, 10.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Continuous sampling: inspecting a
    stream at a fraction is not inspecting
    it, and the fraction is not the average
    inspected either.

    Exact Markov-chain arithmetic on assumed
    premises, not a claim about any real
    stream, line or delivery. Assumed
    CSP-1-style rule: inspect 100 percent
    until an assumed clearance number of 50
    consecutive units show no defect, then
    inspect an assumed fraction 0.1 of units
    at random; any sampled defect returns
    the stream to 100 percent inspection and
    a fresh clearance run. Found defects are
    assumed removed. In steady state at
    assumed 0.1/0.5/1/2/5/10 percent
    defective the average fraction inspected
    reads about 10.459/12.492/15.516/23.378/
    59.084/95.567 percent, never the nominal
    10, because every sampled defect buys a
    fresh 100-percent clearance run whose
    expected length grows from about 51.3
    units at an assumed 0.1 percent to about
    65.3 at 1, 87.3 at 2 and 239.9 at 5.
    Outgoing quality reads about 0.090/
    0.438/0.845/1.532/2.046/0.443 percent:
    at an assumed 1 percent defective about
    84.5 percent of defects pass, because in
    the sampling phase 9 units in 10 are
    never looked at, and the outgoing curve
    peaks at an AOQL of about 2.157 percent
    near an assumed 4.075 percent incoming,
    so the plan bounds the worst average,
    not the defect share at good quality.
    Clearance length trades the two: at an
    assumed 1 percent, clearance 10/50/200
    gives average inspected about 10.942/
    15.516/45.335 percent and outgoing about
    0.891/0.845/0.547 percent, while a
    clearance run itself succeeds only about
    77.831/60.501/36.417/7.694 percent of
    the time at assumed 0.5/1/2/5 percent.
    Fraction trades harder: at an assumed
    1 percent, fraction 0.5/0.1/0.02 gives
    average inspected about 62.305/15.516/
    3.263 percent and outgoing about 0.377/
    0.845/0.967 percent, and the expected
    defects passed before one is sampled is
    (1-f)/f, about 1/3/9/19/49 at assumed
    fraction 0.5/0.25/0.1/0.05/0.02 whatever
    the defect share. A shift while already
    sampling is the exposure: at assumed
    fraction 0.1 a shift to an assumed 2/5/
    10 percent defective waits on average
    about 500/200/100 units for the sampled
    defect that ends sampling, against about
    50/20/10 under 100 percent inspection,
    and survives 100 units uncaught about
    81.857/60.577/36.603 percent of the time.
    Bursts break the average: an assumed
    burst of 20 consecutive defects in the
    sampling phase escapes sampling entirely
    about 12.158 percent of the time at
    assumed fraction 0.1 and about 0.317
    percent at 0.25. Imperfect detection
    flatters the plan: at an assumed 1
    percent defective, inspector sensitivity
    of an assumed 90/50 percent lowers the
    average inspected to about 14.866/12.492
    percent while outgoing rises to about
    0.866/0.938 percent, because missed
    defects count toward clearance. Effective
    continuous-sampling control multiplies
    down: nominal 100 percent times assumed
    random-selection share of 80 percent
    times assumed burst-monitoring share of
    70 percent times assumed acted-on share
    of 75 percent reads 42 percent effective.
    No value states any real stream or line.
    """
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _steady(p: float, clearance: int = 50,
                fraction: float = 0.1,
                sensitivity: float = 1.0) -> dict:
        q = 1.0 - p * sensitivity
        weights = [q ** k for k in range(clearance)]
        weights.append(
            weights[-1] * q / (fraction * p * sensitivity))
        total = sum(weights)
        pi = [w / total for w in weights]
        full_share = sum(pi[:clearance])
        inspected = full_share + fraction * pi[clearance]
        outgoing = p * ((1.0 - sensitivity) * full_share
                        + (1.0 - fraction * sensitivity)
                        * pi[clearance])
        return {
            "average_fraction_inspected_percent": round(
                100.0 * inspected, 6),
            "sampling_phase_share_percent": round(
                100.0 * pi[clearance], 6),
            "outgoing_defect_percent": round(
                100.0 * outgoing, 6),
            "defects_passing_percent": round(
                100.0 * outgoing / p, 6),
            "clearance_run_success_percent": round(
                100.0 * q ** clearance, 6),
            "expected_units_to_clear": round(
                (1.0 - q ** clearance)
                / (p * sensitivity * q ** clearance), 6)}

    def _shift(p: float, fraction: float) -> dict:
        per_unit = fraction * p
        return {
            "mean_units_to_sampled_defect": round(
                1.0 / per_unit, 6),
            "percent_surviving_100_units": round(
                100.0 * (1.0 - per_unit) ** 100, 6),
            "percent_surviving_500_units": round(
                100.0 * (1.0 - per_unit) ** 500, 6)}

    aoql_p = max(
        (k / 100000.0 for k in range(10, 20000)),
        key=lambda p: _steady(p)["outgoing_defect_percent"])
    return {"continuous_sampling": {
        "assumed_rule": {
            "clearance_consecutive_good": 50,
            "sampling_fraction": 0.1},
        "steady_state_by_defect": {
            f"defect_percent_{pct:g}": _steady(pct / 100.0)
            for pct in assumed_defect_percents},
        "aoql": {
            "outgoing_defect_percent": _steady(
                aoql_p)["outgoing_defect_percent"],
            "at_incoming_defect_percent": round(
                100.0 * aoql_p, 6)},
        "clearance_variants_at_1_percent": {
            f"clearance_{clearance}": _steady(
                0.01, clearance=clearance)
            for clearance in (10, 25, 50, 100, 200)},
        "fraction_variants_at_1_percent": {
            f"fraction_{fraction:g}": _steady(
                0.01, fraction=fraction)
            for fraction in (0.5, 0.25, 0.1, 0.05, 0.02)},
        "expected_defects_passed_before_sampled": {
            f"fraction_{fraction:g}": round(
                (1.0 - fraction) / fraction, 6)
            for fraction in (0.5, 0.25, 0.1, 0.05, 0.02)},
        "shift_from_sampling_phase": {
            f"defect_percent_{pct:g}": {
                f"fraction_{fraction:g}": _shift(
                    pct / 100.0, fraction)
                for fraction in (1.0, 0.25, 0.1, 0.05)}
            for pct in (1.0, 2.0, 5.0, 10.0)},
        "burst_escape_percent": {
            f"burst_{burst}": {
                f"fraction_{fraction:g}": round(
                    100.0 * (1.0 - fraction) ** burst, 6)
                for fraction in (0.25, 0.1, 0.05)}
            for burst in (5, 10, 20, 50)},
        "sensitivity_variants_at_1_percent": {
            f"sensitivity_{sens:g}": _steady(
                0.01, sensitivity=sens)
            for sens in (1.0, 0.9, 0.8, 0.5)},
        "effective_continuous_sampling_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def chain_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Chain sampling: borrowing clean history
    is not the same as a larger sample.

    Exact binomial arithmetic on assumed
    premises, not a claim about any real lot,
    supplier or delivery. Assumed ChSP-1-style
    rule: sample an assumed n=5 units from each
    lot; accept on zero defects, reject on two
    or more, and accept on exactly one only if
    the previous assumed i=3 samples showed no
    defect. Acceptance is therefore
    P0 + P1 * P0**i, with P0=(1-p)**5 and
    P1=5p(1-p)**4. At assumed 0.1/0.5/1/2/5/
    10/20 percent defective acceptance reads
    about 99.992/99.798/99.230/97.204/86.812/
    65.803/34.209 percent, between the c=0 plan
    (about 99.501/97.525/95.099/90.392/77.378/
    59.049/32.768) and the c=1 plan (about
    99.999/99.975/99.902/99.616/97.741/91.854/
    73.728) on the same assumed n=5, but much
    closer to c=1 at good quality and to c=0 at
    bad quality only because clean history
    becomes rare. With rectification of rejected
    lots in an assumed lot of 1,000, outgoing
    quality reads about 0.099/0.496/0.987/
    1.934/4.319/6.547/6.808 percent and peaks
    at an AOQL of about 7.169 percent near an
    assumed 15.169 percent incoming: five units
    plus history bound almost nothing. Chain
    length trades producer against consumer
    risk: at an assumed 1 percent defective,
    i=0/1/3/10 accepts about 99.902/99.667/
    99.230/98.005 percent, and at an assumed
    5 percent about 97.741/93.134/86.812/
    78.945. Sample size is the real lever: at
    an assumed 5 percent, n=3/5/10/20 accepts
    about 94.270/86.812/66.637/37.587 percent.
    History is the exposure: the first lot after
    a shift to an assumed 5/10 percent defective,
    arriving with clean history, is accepted
    about 97.741/91.854 percent of the time,
    against about 77.378/59.049 once history is
    broken; a stream averaging an assumed
    1 percent as 1 lot in 10 at 10 percent and
    the rest clean passes a bad lot about
    91.854 percent of the time on clean history
    against 59.049 under c=0. Lots without
    recorded history have no chain to borrow:
    treating missing history as clean silently
    converts the plan to c=1. Imperfect
    detection flatters the plan: at an assumed
    1 percent defective, inspector sensitivity
    of an assumed 90/50 percent raises
    acceptance to about 99.370/99.798 percent.
    Effective chain-sampling control multiplies
    down: nominal 100 percent times assumed
    recorded-history share of 80 percent times
    assumed same-process share of 70 percent
    times assumed acted-on share of 75 percent
    reads 42 percent effective. No value states
    any real lot or supplier.
    """
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    def _plan(p: float, n: int = 5, chain: int = 3,
              sensitivity: float = 1.0) -> dict:
        q = p * sensitivity
        p0 = (1.0 - q) ** n
        p1 = n * q * (1.0 - q) ** (n - 1)
        accept = p0 + p1 * p0 ** chain
        return {
            "acceptance_percent": round(100.0 * accept, 6),
            "c0_acceptance_percent": round(100.0 * p0, 6),
            "c1_acceptance_percent": round(
                100.0 * (p0 + p1), 6),
            "clean_history_acceptance_percent": round(
                100.0 * (p0 + p1), 6),
            "broken_history_acceptance_percent": round(
                100.0 * p0, 6),
            "outgoing_defect_percent_lot_1000": round(
                100.0 * p * accept * 995.0 / 1000.0, 6),
            "mean_lots_to_rejection": round(
                1.0 / (1.0 - accept), 6)}

    aoql_p = max(
        (k / 100000.0 for k in range(10, 50000)),
        key=lambda p: p * _plan(p)["acceptance_percent"])
    return {"chain_sampling": {
        "assumed_rule": {
            "sample_size": 5, "chain_length": 3,
            "accept_on_one_if_previous_clean": True},
        "acceptance_by_defect": {
            f"defect_percent_{pct:g}": _plan(pct / 100.0)
            for pct in assumed_defect_percents},
        "aoql": {
            "outgoing_defect_percent": round(
                100.0 * aoql_p
                * _plan(aoql_p)["acceptance_percent"]
                / 100.0, 6),
            "at_incoming_defect_percent": round(
                100.0 * aoql_p, 6)},
        "chain_variants": {
            f"defect_percent_{pct:g}": {
                f"chain_{chain}": _plan(
                    pct / 100.0, chain=chain)
                for chain in (0, 1, 2, 3, 5, 10)}
            for pct in (1.0, 5.0)},
        "sample_variants_at_5_percent": {
            f"sample_{n}": _plan(0.05, n=n)
            for n in (3, 5, 10, 20)},
        "sensitivity_variants_at_1_percent": {
            f"sensitivity_{sens:g}": _plan(
                0.01, sensitivity=sens)
            for sens in (1.0, 0.9, 0.5)},
        "effective_chain_sampling_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def switching_rules_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Switching rules: the inspection severity
    a supplier has earned is not the severity
    the next lot needs.

    Exact binomial acceptance per mode plus a
    finite Markov chain over modes, on assumed
    premises, not a claim about any real lot,
    supplier or delivery. Assumed simplified
    switching scheme: normal plan n=50, c=2;
    tightened plan n=50, c=1; reduced plan
    n=20, c=1. Normal switches to tightened
    when 2 of the last 5 lots are rejected, to
    reduced after 10 consecutive accepted lots;
    tightened returns to normal after 5
    consecutive accepted lots, and 10 lots in
    tightened without returning count as
    discontinuation, modelled as a restart to
    normal after corrective action; reduced
    returns to normal on any rejection. Mode
    shares are the long-run (Cesaro-averaged)
    Markov distribution. At assumed 0.1/0.5/1/
    2/5/10/20 percent defective, acceptance by
    mode reads normal about 99.998/99.794/
    98.618/92.157/54.053/11.173/0.129 percent,
    tightened about 99.881/97.387/91.056/
    73.577/27.943/3.379/0.019 and reduced about
    99.981/99.553/98.314/94.010/73.584/39.175/
    6.918, so reduced is more lenient than
    normal at every quality, not only in
    sample size. Long-run overall acceptance
    reads about 99.981/99.563/98.356/91.821/
    36.171/4.811/0.037 percent with average
    sample size about 20.056/21.299/24.640/
    35.731/49.965/50/50 units: good quality
    earns reduced inspection and roughly halves
    the sample, bad quality is pushed into
    tightened and acceptance falls well below
    the normal plan alone. The middle is the
    exposure: at an assumed 2 percent
    defective the long-run shares read about
    45.885 percent normal, 6.551 tightened and
    47.564 reduced, because 10 consecutive
    normal acceptances still occur about
    44.187 percent of the time from a given
    start (87.011 at an assumed 1 percent,
    0.213 at 5), so reduced status is weak
    evidence of good quality. Triggers lag: a
    specific 5-lot normal window contains 2 or
    more rejections about 0.186/5.242/75.774
    percent of the time at assumed 1/2/5
    percent defective, and a supplier already
    in reduced inspection whose quality shifts
    to an assumed 5 percent still has lots
    accepted about 73.584 percent of the time
    and remains in reduced after 5 such lots
    about 21.573 percent of the time (4.654
    after 10); shifted to an assumed 10
    percent the first lot is accepted about
    39.175 percent of the time. Return from
    tightened is also slow: 5 consecutive
    tightened acceptances occur about 62.597/
    21.563/0.170 percent of the time from a
    given start at assumed 1/2/5 percent, and
    failing to return within 10 tightened lots
    (discontinuation) reads about 9.411/
    49.949/99.216 percent, so at an assumed
    2 percent about half of tightened episodes
    end in discontinuation rather than return.
    Clustered defects break the binomial
    premise inside every mode: a mixture half
    clean and half assumed 10-percent
    defective, same assumed 5 percent mean, is
    accepted about 55.586 percent of the time
    under normal against 54.053 homogeneous
    and about 51.689 under tightened against
    27.943, and an assumed 90/10 mixture of
    1/41 percent defective about 88.756 under
    normal. Imperfect detection flatters the
    scheme: at an assumed 1 percent defective,
    inspector sensitivity of an assumed 90/50
    percent raises long-run acceptance to
    about 98.659/99.563 percent and lowers the
    average sample to about 23.84/21.299 units,
    because missed defects earn reduced
    status. Effective switching control
    multiplies down: nominal 100 percent times
    assumed recorded-history share of 80
    percent times assumed same-process share
    of 70 percent times assumed acted-on share
    of 75 percent reads 42 percent effective.
    No value states any real lot or supplier.
    """
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    plans = {"normal": (50, 2), "tightened": (50, 1),
             "reduced": (20, 1)}

    def _pa(p: float, mode: str,
            sensitivity: float = 1.0) -> float:
        n, c = plans[mode]
        q = p * sensitivity
        return sum(
            math.comb(n, k) * q ** k * (1.0 - q) ** (n - k)
            for k in range(c + 1))

    def _steady(p: float,
                sensitivity: float = 1.0) -> dict:
        pas = {m: _pa(p, m, sensitivity) for m in plans}
        dist = {("normal", 0, ()): 1.0}
        totals = {m: 0.0 for m in plans}
        counted = 0
        for step in range(6000):
            if step >= 2000:
                for state, weight in dist.items():
                    totals[state[0]] += weight
                counted += 1
            nxt: dict = {}

            def _add(state, weight):
                if weight > 0.0:
                    nxt[state] = nxt.get(state, 0.0) + weight

            for state, weight in dist.items():
                mode = state[0]
                accept = pas[mode]
                for accepted, prob in (
                        (True, accept), (False, 1.0 - accept)):
                    w = weight * prob
                    if mode == "normal":
                        _, consec, window = state
                        window2 = (
                            window + (not accepted,))[-4:]
                        if accepted:
                            _add(("reduced", 0, ())
                                 if consec + 1 >= 10 else
                                 ("normal", consec + 1,
                                  window2), w)
                        elif sum(window + (True,)) >= 2:
                            _add(("tightened", 0, 0), w)
                        else:
                            _add(("normal", 0, window2), w)
                    elif mode == "tightened":
                        _, consec, lots = state
                        if accepted and consec + 1 >= 5:
                            _add(("normal", 0, ()), w)
                        elif lots + 1 >= 10:
                            _add(("normal", 0, ()), w)
                        else:
                            _add(("tightened",
                                  consec + 1 if accepted
                                  else 0, lots + 1), w)
                    elif accepted:
                        _add(("reduced", 0, ()), w)
                    else:
                        _add(("normal", 0, ()), w)
            dist = nxt
        shares = {m: totals[m] / counted for m in plans}
        return {
            "acceptance_percent_by_mode": {
                m: round(100.0 * pas[m], 6) for m in plans},
            "long_run_share_percent_by_mode": {
                m: round(100.0 * shares[m], 6)
                for m in plans},
            "overall_acceptance_percent": round(
                100.0 * sum(shares[m] * pas[m]
                            for m in plans), 6),
            "average_sample_size": round(
                sum(shares[m] * plans[m][0]
                    for m in plans), 6)}

    def _discontinuation(p: float) -> float:
        accept = _pa(p, "tightened")
        dist = {0: 1.0}
        returned = 0.0
        for _lot in range(10):
            nxt: dict = {}
            for consec, weight in dist.items():
                if consec + 1 >= 5:
                    returned += weight * accept
                else:
                    nxt[consec + 1] = nxt.get(
                        consec + 1, 0.0) + weight * accept
                nxt[0] = nxt.get(0, 0.0) + weight * (
                    1.0 - accept)
            dist = nxt
        return 100.0 * (1.0 - returned)

    def _triggers(p: float) -> dict:
        accept_n = _pa(p, "normal")
        reject_n = 1.0 - accept_n
        accept_t = _pa(p, "tightened")
        accept_r = _pa(p, "reduced")
        return {
            "two_rejections_in_5_normal_lots_percent":
                round(100.0 * sum(
                    math.comb(5, k) * reject_n ** k
                    * accept_n ** (5 - k)
                    for k in range(2, 6)), 6),
            "earn_reduced_10_consecutive_percent": round(
                100.0 * accept_n ** 10, 6),
            "expected_lots_to_earn_reduced": round(
                (1.0 - accept_n ** 10)
                / (reject_n * accept_n ** 10), 6),
            "return_from_tightened_5_consecutive_percent":
                round(100.0 * accept_t ** 5, 6),
            "discontinuation_within_10_tightened_percent":
                round(_discontinuation(p), 6),
            "still_reduced_after_5_lots_percent": round(
                100.0 * accept_r ** 5, 6),
            "still_reduced_after_10_lots_percent": round(
                100.0 * accept_r ** 10, 6)}

    return {"switching_rules": {
        "assumed_scheme": {
            "normal": {"sample_size": 50,
                       "acceptance_number": 2},
            "tightened": {"sample_size": 50,
                          "acceptance_number": 1},
            "reduced": {"sample_size": 20,
                        "acceptance_number": 1},
            "normal_to_tightened":
                "2 of last 5 lots rejected",
            "normal_to_reduced":
                "10 consecutive lots accepted",
            "tightened_to_normal":
                "5 consecutive lots accepted",
            "discontinuation":
                "10 tightened lots without return, "
                "modelled as restart to normal",
            "reduced_to_normal": "any rejection"},
        "by_defect": {
            f"defect_percent_{pct:g}": _steady(pct / 100.0)
            for pct in assumed_defect_percents},
        "triggers": {
            f"defect_percent_{pct:g}": _triggers(
                pct / 100.0)
            for pct in (1.0, 2.0, 5.0, 10.0)},
        "clustered_at_mean_5_percent": {
            "normal_homogeneous_percent": round(
                100.0 * _pa(0.05, "normal"), 6),
            "normal_half_clean_half_10_percent": round(
                100.0 * (0.5 + 0.5 * _pa(0.10, "normal")),
                6),
            "normal_90_10_mixture_1_41_percent": round(
                100.0 * (0.9 * _pa(0.01, "normal")
                         + 0.1 * _pa(0.41, "normal")), 6),
            "tightened_homogeneous_percent": round(
                100.0 * _pa(0.05, "tightened"), 6),
            "tightened_half_clean_half_10_percent": round(
                100.0 * (0.5
                         + 0.5 * _pa(0.10, "tightened")),
                6)},
        "sensitivity_variants_at_1_percent": {
            f"sensitivity_{sens:g}": _steady(
                0.01, sensitivity=sens)
            for sens in (0.9, 0.5)},
        "effective_switching_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def finite_lot_sampling_sensitivity(
    assumed_defect_percents: tuple[float, ...] = (
        0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0),
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Finite-lot sampling: the binomial premise
    is not the lot.

    Exact hypergeometric acceptance (sampling
    without replacement from a finite lot) beside
    the binomial approximation used in the earlier
    sampling rounds, on assumed premises, not a
    claim about any real lot, supplier or
    delivery. Assumed plan n=50, c=2 and assumed
    lot sizes N=100/200/500/1000/10000, with the
    defective count D the nearest integer to the
    assumed percent of N. At assumed 0.1/0.5/1/
    2/5/10/20 percent defective the binomial
    acceptance reads about 99.998/99.794/98.618/
    92.157/54.053/11.173/0.129 percent, while the
    exact finite-lot acceptance at an assumed
    N=100 reads 100/100/100/100/50.000/4.582/
    0.004, at N=200 about 100/100/100/95.099/
    52.367/8.001/0.037, at N=500 about 100/100/
    99.183/93.173/53.431/9.942/0.083 and at
    N=1000 about 100/99.890/98.898/92.642/
    53.750/10.564/0.105. Two opposite errors hide
    in one approximation: at good quality the
    binomial understates acceptance, because a
    small lot cannot hold a fractional defect --
    at an assumed N=100 and 2 percent defective
    D=2 equals the acceptance number, so the lot
    is accepted with certainty, not the binomial
    92.157 percent; at bad quality it overstates
    acceptance, because sampling half the lot
    without replacement leaves nowhere for
    defects to hide -- at an assumed 10 percent
    defective and N=100 exact acceptance is
    about 4.582 percent against the binomial
    11.173, roughly 2.4 times lower. The
    finite-population correction on the standard
    deviation, sqrt((N-n)/(N-1)), reads about
    0.412/0.711/0.868/0.950/0.975 at assumed
    N=60/100/200/500/1000 with n=50, so the
    binomial spread is only honest once the
    sample is a small fraction of the lot.
    Granularity is its own risk: at an assumed
    N=100, n=50, c=2, acceptance steps through
    100/100/100/87.879/69.135/50.000/33.887/
    21.802/13.433/7.975/4.582 percent as D runs
    0 to 10, so one defective unit moves
    acceptance by up to about 19.1 percentage
    points and a percent-defective specification
    finer than 1/N names no possible lot.
    Rectification inherits the finiteness: with
    rejected lots screened completely, average
    total inspection at an assumed N=500 reads
    about 53.7/80.7/259.6/455.3/499.6 units at
    assumed 1/2/5/10/20 percent defective and
    average outgoing quality about 0.893/1.677/
    2.404/0.895/0.015 percent, peaking at an
    AOQL of about 1.383 percent at D=4 for
    N=100, 2.041 at D=8 for N=200 and 2.594 at
    D=44 for N=1000 -- the same plan bounds
    outgoing quality more tightly on a smaller
    lot only because screening covers more of
    it, at an inspection bill that approaches
    the whole lot. Sampling with replacement, or
    resampling units already inspected, wastes
    the finiteness: 50 draws with replacement
    from an assumed N=60/100/200/500 cover only
    about 34.11/39.50/44.34/47.63 distinct units
    in expectation. Imperfect detection still
    flatters the plan: at an assumed N=200,
    D=10 (5 percent), inspector sensitivity of
    an assumed 90/50 percent raises exact
    acceptance from about 52.367 to about
    60.142/88.261 percent, and even a census of
    an assumed N=100 with D=5 accepts on c=2
    about 0.856/50.000 percent of the time at
    assumed 90/50 percent sensitivity, so
    inspecting everything is not finding
    everything. Effective finite-lot control
    multiplies down: nominal 100 percent times
    assumed recorded-lot-size share of 80
    percent times assumed without-replacement
    share of 70 percent times assumed acted-on
    share of 75 percent reads 42 percent
    effective. No value states any real lot or
    supplier.
    """
    for pct in assumed_defect_percents:
        if not 0.0 < pct < 100.0:
            raise ValueError("defect percent in (0, 100)")
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import comb, sqrt

    def _binom_pa(p: float, n: int, c: int) -> float:
        return sum(comb(n, k) * p ** k * (1.0 - p) ** (n - k)
                   for k in range(c + 1))

    def _hyper_pmf(lot: int, defects: int, n: int,
                   k: int) -> float:
        if k < 0 or k > defects or n - k < 0 \
                or n - k > lot - defects:
            return 0.0
        return (comb(defects, k)
                * comb(lot - defects, n - k)
                / comb(lot, n))

    def _hyper_pa(lot: int, defects: int, n: int,
                  c: int) -> float:
        return sum(_hyper_pmf(lot, defects, n, k)
                   for k in range(c + 1))

    def _by_defect(pct: float) -> dict[str, object]:
        p = pct / 100.0
        entry: dict[str, object] = {
            "binomial_acceptance_percent": round(
                100.0 * _binom_pa(p, 50, 2), 6),
            "exact_acceptance_percent_by_lot_size": {}}
        exact = entry[
            "exact_acceptance_percent_by_lot_size"]
        for lot in (100, 200, 500, 1000, 10000):
            defects = round(lot * p)
            exact[f"lot_{lot}"] = {
                "defective_units": defects,
                "acceptance_percent": round(
                    100.0 * _hyper_pa(lot, defects, 50, 2),
                    6)}
        return entry

    def _rectification(lot: int) -> dict[str, object]:
        rows = {}
        for pct in (1.0, 2.0, 5.0, 10.0, 20.0):
            defects = round(lot * pct / 100.0)
            pa = _hyper_pa(lot, defects, 50, 2)
            rows[f"defect_percent_{pct:g}"] = {
                "acceptance_percent": round(100.0 * pa, 6),
                "average_total_inspection_units": round(
                    50.0 + (1.0 - pa) * (lot - 50), 6),
                "average_outgoing_quality_percent": round(
                    100.0 * (defects / lot) * pa
                    * (lot - 50) / lot, 6)}
        aoql, aoql_defects = max(
            ((d / lot) * _hyper_pa(lot, d, 50, 2)
             * (lot - 50) / lot, d)
            for d in range(lot + 1))
        rows["aoql"] = {
            "aoql_percent": round(100.0 * aoql, 6),
            "at_defective_units": aoql_defects,
            "at_defect_percent": round(
                100.0 * aoql_defects / lot, 6)}
        return rows

    def _sensitivity_pa(lot: int, defects: int, n: int,
                        c: int, sens: float) -> float:
        total = 0.0
        for k in range(min(defects, n) + 1):
            found = sum(
                comb(k, j) * sens ** j
                * (1.0 - sens) ** (k - j)
                for j in range(min(c, k) + 1))
            total += _hyper_pmf(lot, defects, n, k) * found
        return total

    return {"finite_lot_sampling": {
        "assumed_plan": {"sample_size": 50,
                         "acceptance_number": 2,
                         "lot_sizes": [100, 200, 500,
                                       1000, 10000]},
        "by_defect": {
            f"defect_percent_{pct:g}": _by_defect(pct)
            for pct in assumed_defect_percents},
        "finite_population_correction": {
            f"lot_{lot}": round(
                sqrt((lot - 50) / (lot - 1)), 6)
            for lot in (60, 100, 200, 500, 1000)},
        "granularity_lot_100": {
            f"defective_units_{d}": round(
                100.0 * _hyper_pa(100, d, 50, 2), 6)
            for d in range(11)},
        "rectification_by_lot_size": {
            f"lot_{lot}": _rectification(lot)
            for lot in (100, 200, 500, 1000)},
        "distinct_units_with_replacement": {
            f"lot_{lot}": round(
                lot * (1.0 - (1.0 - 1.0 / lot) ** 50), 6)
            for lot in (60, 100, 200, 500)},
        "sensitivity_variants": {
            "lot_200_defects_10": {
                f"sensitivity_{sens:g}": round(
                    100.0 * _sensitivity_pa(
                        200, 10, 50, 2, sens), 6)
                for sens in (1.0, 0.9, 0.5)},
            "census_lot_100_defects_5": {
                f"sensitivity_{sens:g}": round(
                    100.0 * _sensitivity_pa(
                        100, 5, 100, 2, sens), 6)
                for sens in (1.0, 0.9, 0.5)}},
        "effective_finite_lot_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def stratified_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Stratified sampling: strata are not weights.

    Exact design-variance arithmetic for a
    stratified estimate of an overall defect
    rate (normal approximation only where a
    threshold-crossing probability is stated),
    on assumed premises, not a claim about any
    real lot, supplier, region or delivery.
    Assumed four strata with population weights
    50/30/15/5 percent and assumed defect rates
    1/2/5/20 percent, so the true overall rate
    is 2.85 percent, and an assumed total sample
    of 100 units. Simple random sampling reads a
    standard error of about 1.664 percentage
    points; proportional allocation (50/30/15/5
    units) reads about 1.611, a variance about
    93.742 percent of simple random; Neyman
    allocation (about 34.44/29.08/22.63/13.85
    units) reads about 1.444, variance about
    75.352 percent; equal allocation (25 units
    per stratum) with correct weights reads
    about 1.511, variance about 82.459 percent,
    beating proportional because it oversamples
    the small bad stratum -- but the same equal
    sample averaged without weights reads 7
    percent against the true 2.85, so the
    allocation is only as good as the weights
    applied to it. The gain is bought with
    heterogeneity, not with the word stratified:
    with all strata at the same assumed rate
    proportional stratification gains exactly
    nothing, with mild assumed rates 2/3/4/5
    percent its variance is about 99.706
    percent of simple random, and only in an
    extreme assumed case (1/1/1/80 percent,
    overall 4.95) does it fall to about 36.993
    percent, Neyman about 27.876. Neyman's gain
    also assumes equal unit cost: at assumed
    per-unit costs 1/1/2/4 the proportional
    sample costs 130 units of budget, Neyman
    about 164.173 and equal 200, and Neyman
    scaled back to the proportional budget has
    variance about 101.512 percent of
    proportional -- the optimal allocation is
    optimal only for the cost model declared.
    Weights are a failure mode of their own:
    dropping the smallest stratum (5 percent of
    the population, 20 percent defective) and
    renormalising reads about 1.947 percent, a
    bias of about -0.903 percentage points no
    sample size repairs; stale assumed weights
    40/30/20/10 read 4 percent; equal weights
    read 7 percent. The smallest stratum is
    nearly unmeasured under proportional
    allocation: 5 units at an assumed 20
    percent defective show zero defects about
    32.768 percent of the time and carry a
    standard error of about 17.889 percentage
    points, against about 0.378 percent and 8
    points at 25 units, so an overall estimate
    can look precise while the worst stratum
    says almost nothing. Threshold decisions
    inherit all of it: at the assumed true
    2.85 percent, the estimate exceeds an
    assumed 5 percent limit about 9.816/9.102/
    6.831/7.738 percent of the time under
    simple random/proportional/Neyman/equal
    (normal approximation), and if every rate
    doubles to an overall 5.7 percent the
    estimate still falls below 5 about 38.135/
    37.316/36.216 percent of the time under
    simple random/proportional/Neyman.
    Misclassified stratum labels erode the
    gain: shuffling an assumed 10/30/50 percent
    of labels toward the overall rate moves
    proportional variance to about 94.931/
    96.933/98.435 percent of simple random.
    Imperfect detection scales every stratum
    down together: inspector sensitivity of an
    assumed 90/50 percent reads an overall
    about 2.565/1.425 percent against the true
    2.85, and no allocation repairs a detector
    that misses half the defects. Effective
    stratified control multiplies down: nominal
    100 percent times assumed recorded-strata
    share of 80 percent times assumed
    within-stratum-random share of 70 percent
    times assumed acted-on share of 75 percent
    reads 42 percent effective. No value states
    any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import erf, prod, sqrt

    weights = (0.50, 0.30, 0.15, 0.05)
    rates = (0.01, 0.02, 0.05, 0.20)
    total_n = 100
    overall = sum(w * p for w, p in zip(weights, rates))

    def _var(alloc: tuple[float, ...],
             rs: tuple[float, ...] = rates) -> float:
        return sum(w * w * p * (1.0 - p) / a
                   for w, p, a in zip(weights, rs, alloc))

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + erf(x / sqrt(2.0)))

    srs_var = overall * (1.0 - overall) / total_n
    prop_alloc = tuple(total_n * w for w in weights)
    sigmas = tuple(sqrt(p * (1.0 - p)) for p in rates)
    neyman_denom = sum(w * s
                       for w, s in zip(weights, sigmas))
    neyman_alloc = tuple(
        total_n * w * s / neyman_denom
        for w, s in zip(weights, sigmas))
    equal_alloc = (25.0, 25.0, 25.0, 25.0)
    designs = {
        "simple_random": None,
        "proportional": prop_alloc,
        "neyman": neyman_alloc,
        "equal_weighted": equal_alloc,
    }
    design_rows = {}
    for name, alloc in designs.items():
        var = srs_var if alloc is None else _var(alloc)
        design_rows[name] = {
            "allocation_units": (
                None if alloc is None else
                [round(a, 6) for a in alloc]),
            "standard_error_percentage_points": round(
                100.0 * sqrt(var), 6),
            "variance_percent_of_simple_random": round(
                100.0 * var / srs_var, 6),
            "effective_sample_units": round(
                total_n * srs_var / var, 6),
            "estimate_above_5_percent_probability_percent":
                round(100.0 * (1.0 - _phi(
                    (0.05 - overall) / sqrt(var))), 6),
        }

    doubled = tuple(2.0 * p for p in rates)
    doubled_overall = sum(
        w * p for w, p in zip(weights, doubled))
    doubled_rows = {}
    for name, alloc in designs.items():
        if name == "equal_weighted":
            continue
        var = (doubled_overall * (1.0 - doubled_overall)
               / total_n if alloc is None
               else _var(alloc, doubled))
        doubled_rows[name] = round(
            100.0 * _phi((0.05 - doubled_overall)
                         / sqrt(var)), 6)

    def _heterogeneity(rs: tuple[float, ...]) -> dict:
        mean = sum(w * p for w, p in zip(weights, rs))
        srs = mean * (1.0 - mean) / total_n
        prop = _var(prop_alloc, rs)
        ney = (sum(w * sqrt(p * (1.0 - p))
                   for w, p in zip(weights, rs)) ** 2
               / total_n)
        return {
            "overall_percent": round(100.0 * mean, 6),
            "proportional_variance_percent_of_simple_random":
                round(100.0 * prop / srs, 6),
            "neyman_variance_percent_of_simple_random":
                round(100.0 * ney / srs, 6),
        }

    costs = (1.0, 1.0, 2.0, 4.0)
    prop_cost = sum(a * c
                    for a, c in zip(prop_alloc, costs))
    neyman_cost = sum(a * c
                      for a, c in zip(neyman_alloc, costs))
    equal_cost = sum(a * c
                     for a, c in zip(equal_alloc, costs))
    neyman_at_prop_budget_var = (
        _var(neyman_alloc) * neyman_cost / prop_cost)

    return {"stratified_sampling": {
        "assumed_strata": {
            "weights_percent": [100.0 * w for w in weights],
            "defect_rates_percent": [100.0 * p for p in rates],
            "overall_defect_percent": round(
                100.0 * overall, 6),
            "total_sample_units": total_n},
        "designs": design_rows,
        "unweighted_equal_allocation_estimate_percent":
            round(100.0 * sum(rates) / len(rates), 6),
        "heterogeneity_variants": {
            "homogeneous": _heterogeneity(
                (overall,) * 4),
            "mild_2_3_4_5": _heterogeneity(
                (0.02, 0.03, 0.04, 0.05)),
            "extreme_1_1_1_80": _heterogeneity(
                (0.01, 0.01, 0.01, 0.80)),
        },
        "cost_variants": {
            "assumed_unit_costs": list(costs),
            "proportional_cost_units": round(prop_cost, 6),
            "neyman_cost_units": round(neyman_cost, 6),
            "equal_cost_units": round(equal_cost, 6),
            "neyman_variance_at_proportional_budget_"
            "percent_of_proportional": round(
                100.0 * neyman_at_prop_budget_var
                / _var(prop_alloc), 6),
        },
        "weight_failure_variants": {
            "smallest_stratum_dropped_estimate_percent":
                round(100.0 * sum(
                    w * p for w, p
                    in zip(weights[:3], rates[:3]))
                    / sum(weights[:3]), 6),
            "largest_stratum_dropped_estimate_percent":
                round(100.0 * sum(
                    w * p for w, p
                    in zip(weights[1:], rates[1:]))
                    / sum(weights[1:]), 6),
            "stale_weights_40_30_20_10_estimate_percent":
                round(100.0 * sum(
                    w * p for w, p in zip(
                        (0.40, 0.30, 0.20, 0.10), rates)), 6),
            "equal_weights_estimate_percent": round(
                100.0 * sum(rates) / len(rates), 6),
        },
        "smallest_stratum_variants": {
            f"sample_{n:g}": {
                "zero_defects_probability_percent": round(
                    100.0 * (1.0 - rates[3]) ** n, 6),
                "standard_error_percentage_points": round(
                    100.0 * sqrt(
                        rates[3] * (1.0 - rates[3]) / n), 6),
            }
            for n in (5.0, 25.0)},
        "zero_defects_overall_percent": {
            "proportional": round(100.0 * prod(
                (1.0 - p) ** a
                for p, a in zip(rates, prop_alloc)), 6),
            "simple_random_approximation": round(
                100.0 * (1.0 - overall) ** total_n, 6),
        },
        "doubled_rates_estimate_below_5_percent_"
        "probability_percent": doubled_rows,
        "misclassification_variants": {
            f"shuffled_{m:g}": round(100.0 * _var(
                prop_alloc,
                tuple((1.0 - m) * p + m * overall
                      for p in rates)) / srs_var, 6)
            for m in (0.1, 0.3, 0.5)},
        "sensitivity_variants": {
            f"sensitivity_{sens:g}": round(
                100.0 * sens * overall, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_stratified_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def cluster_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Cluster sampling: units are not observations.

    Exact design-effect arithmetic for a cluster
    sample of an overall defect rate (normal
    approximation only where a threshold-crossing
    probability is stated, exact binomial where a
    two-point cluster model is stated), on assumed
    premises, not a claim about any real lot,
    supplier, site, region or delivery. Assumed
    true defect rate 5 percent and an assumed
    sample of 200 units, so simple random sampling
    reads a standard error of about 1.541
    percentage points. The same 200 units taken as
    clusters of assumed size m with assumed
    intracluster correlation rho carry design
    effect 1 + (m - 1) rho: at assumed m=10 and
    rho=0.1 the design effect is 1.9, the standard
    error about 2.124 points and the effective
    sample about 105.3 units, not 200; at assumed
    m=20 and rho=0.2 the design effect is 4.8,
    the standard error about 3.376 points and the
    effective sample about 41.7 units; at assumed
    m=50 and rho=0.2 only 4 clusters carry the
    whole estimate, design effect 10.8, standard
    error about 5.065 points, effective sample
    about 18.5 units. Even a small assumed
    rho=0.01 is not free at large m: m=50 reads
    design effect 1.49. At the assumed extreme
    rho=1, where each cluster is homogeneous, the
    effective sample is exactly the number of
    clusters -- 10 clusters of 20 read a standard
    error of about 6.892 points however many units
    each cluster holds. Threshold decisions
    inherit the inflation: at the assumed true 5
    percent, the estimate exceeds an assumed 8
    percent limit about 2.579 percent of the time
    under simple random sampling, about 7.894 at
    assumed m=10/rho=0.1, about 18.713 at assumed
    m=20/rho=0.2 and about 27.681 at assumed
    m=50/rho=0.2 (normal approximation); if the
    true rate is an assumed 10 percent the
    estimate still falls below 8 about 17.289
    percent of the time under simple random
    sampling and about 33.348 at assumed
    m=20/rho=0.2. Precision targets price the
    clustering: a standard error of an assumed 1
    percentage point needs an effective sample of
    475 units, which is a raw sample of about
    902.5 units at assumed m=10/rho=0.1, about
    2,280 at m=20/rho=0.2 and about 5,130 at
    m=50/rho=0.2. Clustering is bought for cost,
    and the optimum is a cost statement: at an
    assumed budget of 1,000 cost units, an assumed
    20 units to reach a cluster and 1 per unit
    inspected, and assumed rho=0.1, sampling one
    unit per cluster reaches about 47.6 clusters
    and an effective sample of about 47.6 units,
    m=5 reads effective about 142.9, m=10 about
    175.4, m=13 about 179.1 (near the assumed
    optimum of about 13.416 units per cluster),
    m=20 about 172.4 and m=100 about 76.5 -- the
    cheapest unit is not the cheapest
    information, and past the optimum more units
    per cluster buy less precision at the same
    budget. The optimum moves with rho: at
    assumed rho=0.01/0.05/0.1/0.2/0.5 it reads
    about 44.497/19.494/13.416/8.944/4.472 units
    per cluster under the same assumed costs, so
    a cluster size chosen without a declared rho
    and cost ratio is a guess wearing a design.
    A two-point assumed cluster model shows the
    granularity: half of clusters at an assumed 0
    percent defective and half at an assumed 10
    percent (overall 5 percent, implied
    intracluster correlation about 0.053), sampled
    as 10 whole clusters of 20, the estimate moves
    in steps of exactly 1 percentage point, shows
    zero defects about 0.098 percent of the time
    against about 0.004 percent under simple
    random sampling of 200 units, and reads at or
    below 2 percent, and at or above 8 percent,
    about 5.469 percent of the time each, against
    about 2.645 and about 4.436 percent under
    simple random sampling. Unequal cluster sizes
    are a weighting failure of their own: assumed
    clusters of 10 units at 20 percent defective
    and 90 units at 2 percent, equally numerous,
    hold a true overall rate of 3.8 percent, but
    the unweighted mean of cluster rates reads 11
    percent. Few clusters also mean the precision
    itself is poorly measured: the relative
    standard deviation of a variance estimate
    from an assumed 4/10/20/40 clusters reads
    about 81.6/47.1/32.4/22.6 percent, so a design
    effect quoted from 4 clusters is itself a
    wide estimate. Losing one cluster is not
    losing one unit: with an assumed 10 clusters,
    nine at 1 percent defective and one at 41
    percent (overall 5 percent), dropping the
    worst cluster reads 1 percent and dropping a
    good one reads about 5.444 percent.
    Imperfect detection scales the whole design
    down together: inspector sensitivity of an
    assumed 90/50 percent reads an overall about
    4.5/2.5 percent against the true 5, and no
    cluster count repairs a detector that misses
    half the defects. Effective cluster control
    multiplies down: nominal 100 percent times
    assumed recorded-cluster share of 80 percent
    times assumed random-cluster-selection share
    of 70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import comb, erf, sqrt

    rate = 0.05
    total_n = 200

    def _phi(x: float) -> float:
        return 0.5 * (1.0 + erf(x / sqrt(2.0)))

    def _deff(m: float, rho: float) -> float:
        return 1.0 + (m - 1.0) * rho

    def _se_pp(true_rate: float, m: float,
               rho: float) -> float:
        return 100.0 * sqrt(
            true_rate * (1.0 - true_rate)
            * _deff(m, rho) / total_n)

    design_rows = {}
    for m in (5, 10, 20, 50):
        design_rows[f"cluster_size_{m}"] = {
            "clusters": total_n // m,
            "by_rho": {
                f"rho_{rho:g}": {
                    "design_effect": round(_deff(m, rho), 6),
                    "standard_error_percentage_points":
                        round(_se_pp(rate, m, rho), 6),
                    "effective_sample_units": round(
                        total_n / _deff(m, rho), 6),
                }
                for rho in (0.01, 0.05, 0.1, 0.2, 0.5, 1.0)},
        }

    def _exceeds(m: float, rho: float) -> float:
        se = _se_pp(rate, m, rho) / 100.0
        return round(100.0 * (1.0 - _phi(
            (0.08 - rate) / se)), 6)

    budget = 1000.0
    visit_cost = 20.0
    budget_rows = {}
    for m in (1, 5, 10, 13, 20, 100):
        clusters = budget / (visit_cost + m)
        raw = clusters * m
        budget_rows[f"cluster_size_{m}"] = {
            "clusters": round(clusters, 6),
            "raw_units": round(raw, 6),
            "effective_sample_units": round(
                raw / _deff(m, 0.1), 6),
        }

    def _binom_cdf(n: int, p: float, upto: int) -> float:
        return sum(comb(n, i) * p ** i * (1.0 - p) ** (n - i)
                   for i in range(upto + 1))

    return {"cluster_sampling": {
        "assumed_design": {
            "true_defect_percent": 100.0 * rate,
            "total_sample_units": total_n,
            "simple_random_standard_error_"
            "percentage_points": round(
                _se_pp(rate, 1, 0.0), 6)},
        "designs": design_rows,
        "estimate_above_8_percent_probability_percent": {
            "simple_random": _exceeds(1, 0.0),
            "m10_rho_0.1": _exceeds(10, 0.1),
            "m20_rho_0.2": _exceeds(20, 0.2),
            "m50_rho_0.2": _exceeds(50, 0.2),
        },
        "true_10_percent_estimate_below_8_percent_"
        "probability_percent": {
            "simple_random": round(100.0 * _phi(
                (0.08 - 0.10)
                / (_se_pp(0.10, 1, 0.0) / 100.0)), 6),
            "m20_rho_0.2": round(100.0 * _phi(
                (0.08 - 0.10)
                / (_se_pp(0.10, 20, 0.2) / 100.0)), 6),
        },
        "raw_units_for_1_point_standard_error": {
            "effective_units_needed": round(
                rate * (1.0 - rate) / 0.01 ** 2, 6),
            "m10_rho_0.1": round(
                475.0 * _deff(10, 0.1), 6),
            "m20_rho_0.2": round(
                475.0 * _deff(20, 0.2), 6),
            "m50_rho_0.2": round(
                475.0 * _deff(50, 0.2), 6),
        },
        "budget_variants_rho_0.1": budget_rows,
        "optimal_cluster_size_by_rho": {
            f"rho_{rho:g}": round(
                sqrt(visit_cost * (1.0 - rho) / rho), 6)
            for rho in (0.01, 0.05, 0.1, 0.2, 0.5)},
        "two_point_cluster_variants": {
            "implied_intracluster_correlation": round(
                0.0025 / (rate * (1.0 - rate)), 6),
            "zero_defects_probability_percent": {
                "clusters_10_of_20": round(
                    100.0 * 0.5 ** 10, 6),
                "simple_random_200": round(
                    100.0 * (1.0 - rate) ** total_n, 6)},
            "estimate_at_or_below_2_percent_"
            "probability_percent": {
                "clusters_10_of_20": round(100.0 * sum(
                    comb(10, i) for i in range(3)) / 1024, 6),
                "simple_random_200": round(
                    100.0 * _binom_cdf(200, rate, 4), 6)},
            "estimate_at_or_above_8_percent_"
            "probability_percent": {
                "clusters_10_of_20": round(100.0 * sum(
                    comb(10, i)
                    for i in range(8, 11)) / 1024, 6),
                "simple_random_200": round(
                    100.0 * (1.0 - _binom_cdf(
                        200, rate, 15)), 6)},
        },
        "unequal_cluster_size_variants": {
            "true_overall_percent": round(
                100.0 * (10 * 0.20 + 90 * 0.02) / 100, 6),
            "unweighted_cluster_mean_percent": round(
                100.0 * (0.20 + 0.02) / 2, 6),
        },
        "variance_estimate_relative_sd_percent": {
            f"clusters_{k}": round(
                100.0 * sqrt(2.0 / (k - 1)), 6)
            for k in (4, 10, 20, 40)},
        "dropped_cluster_variants": {
            "worst_cluster_dropped_percent": 1.0,
            "good_cluster_dropped_percent": round(
                (8 * 1.0 + 41.0) / 9, 6),
        },
        "sensitivity_variants": {
            f"sensitivity_{sens:g}": round(
                100.0 * sens * rate, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_cluster_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def systematic_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Systematic sampling: the interval is a hypothesis.

    Exact enumeration over every random start of an
    assumed ordered list (exact binomial where a
    jittered block sample is stated), on assumed
    premises, not a claim about any real lot,
    supplier, site, region or delivery. Assumed
    list of 1,000 units, assumed sample of 100,
    interval 10, start uniform over the first 10
    positions. If the list hides a period equal to
    the interval -- assumed one defective in every
    10, true rate 10 percent -- the sample is all
    defective for 1 start in 10 and all clean for
    the other 9: the estimate reads 100 or 0
    percent, standard deviation over starts exactly
    30 percentage points, variance 100 times simple
    random sampling's assumed 3-point standard
    error, and against an assumed 8 percent limit
    a truly 10 percent list passes 90 percent of
    starts, where simple random sampling of 100
    passes only about 32.087 percent (exact
    binomial). Shorter periods alias the same way:
    assumed one defective in every 5 (true 20
    percent) reads 100 for 2 starts in 10 and 0
    otherwise, standard deviation 40 points; an
    assumed period of 20 with 2 adjacent defectives
    (true 10 percent) reads 50 for 2 starts and 0
    for 8, standard deviation 20 points; an assumed
    period of 15 (true 6.7 percent) reads 34 or 33
    for 2 starts and 0 for 8, standard deviation
    about 13.402 points. Periods coprime to the
    interval behave oppositely: assumed one
    defective in every 9 (true 11.2 percent) reads
    11 or 12 percent for every start, standard
    deviation 0.4 points, and every 11 (true 9.1
    percent) reads 9 or 10, standard deviation 0.3
    points -- the same design is 100 times worse
    or about 62 times better in variance than
    simple random sampling depending only on a
    period nobody declared. A smooth trend is the
    favourable extreme: assumed values rising
    evenly from 0 to about 1 across the list read
    a systematic mean between 0.495 and 0.504 for
    every start, standard deviation about 0.002872
    against simple random sampling's about
    0.028867, and an assumed first half clean and
    second half defective reads exactly 50 percent
    for every start. None of this is visible from
    inside one sample: under the period-10 pattern
    the realised sample is homogeneous, so any
    within-sample variance estimate reads 0 while
    the true standard deviation over starts is 30
    points, and a single systematic sample carries
    no design-based variance estimate at all. A
    fixed or predictable start is worse than a
    random one: inclusion probability is 100
    percent for the chosen phase and 0 for the
    other nine tenths of the list against a nominal
    10 percent, and whoever knows the start can
    place defectives in an unsampled phase and read
    exactly 0. Replicated starts repair the
    variance estimate and only part of the damage:
    splitting into an assumed 5 independent
    systematic subsamples under the period-10
    pattern cuts the standard deviation to about
    13.416 points and 10 subsamples to about 9.487,
    but the estimate still reads exactly 0 about
    59.049 and about 34.868 percent of the time.
    Jittering the position inside each block of 10
    removes the alias: one uniform random unit per
    block under the same period-10 pattern is
    exactly binomial with 100 trials at 10 percent,
    standard error 3 points, zero defectives about
    0.003 percent of the time and at most 5 percent
    defective about 5.758 percent. A list length
    not divisible by the interval changes the
    sample size by start: assumed 1,025 units at
    interval 10 read 103 units for 5 starts and 102
    for the other 5, so totals scaled by a nominal
    size misstate by about 1 percent before any
    defect is counted. Imperfect detection scales
    the whole design down together: inspector
    sensitivity of an assumed 90/50 percent reads
    an overall about 9/5 percent against the true
    10, and no interval repairs a detector that
    misses half the defects. Effective systematic
    control multiplies down: nominal 100 percent
    times assumed recorded-order share of 80
    percent times assumed random-start share of 70
    percent times assumed acted-on share of 75
    percent reads 42 percent effective. No value
    states any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import comb, sqrt

    total = 1000
    interval = 10
    sample_n = total // interval

    def _enumerate(defective) -> dict[str, object]:
        true_rate = 100.0 * sum(
            1 for i in range(total) if defective(i)) / total
        estimates = []
        for start in range(interval):
            idx = range(start, total, interval)
            estimates.append(100.0 * sum(
                1 for i in idx if defective(i)) / sample_n)
        mean = sum(estimates) / interval
        variance = sum(
            (e - mean) ** 2 for e in estimates) / interval
        srs_se = 100.0 * sqrt(
            (true_rate / 100.0)
            * (1.0 - true_rate / 100.0) / sample_n)
        return {
            "true_percent": round(true_rate, 6),
            "estimates_by_start_percent": [
                round(e, 6) for e in estimates],
            "mean_estimate_percent": round(mean, 6),
            "sd_over_starts_percentage_points": round(
                sqrt(variance), 6),
            "simple_random_standard_error_"
            "percentage_points": round(srs_se, 6),
            "variance_ratio_vs_simple_random": round(
                variance / srs_se ** 2, 6) if srs_se else 0.0,
        }

    def _binom_cdf(n: int, p: float, upto: int) -> float:
        return sum(comb(n, i) * p ** i * (1.0 - p) ** (n - i)
                   for i in range(upto + 1))

    trend_values = [i / total for i in range(total)]
    trend_estimates = [
        sum(trend_values[s::interval]) / sample_n
        for s in range(interval)]
    trend_mean = sum(trend_estimates) / interval
    trend_var = sum(
        (e - trend_mean) ** 2 for e in trend_estimates) / interval
    pop_mean = sum(trend_values) / total
    pop_var = sum(
        (v - pop_mean) ** 2 for v in trend_values) / total

    return {"systematic_sampling": {
        "assumed_design": {
            "list_units": total,
            "sample_units": sample_n,
            "interval": interval,
            "starts": interval},
        "period_variants": {
            "period_10_one_defective": _enumerate(
                lambda i: i % 10 == 0),
            "period_5_one_defective": _enumerate(
                lambda i: i % 5 == 0),
            "period_20_two_adjacent": _enumerate(
                lambda i: i % 20 < 2),
            "period_15_one_defective": _enumerate(
                lambda i: i % 15 == 0),
            "period_9_one_defective": _enumerate(
                lambda i: i % 9 == 0),
            "period_11_one_defective": _enumerate(
                lambda i: i % 11 == 0),
            "first_half_clean_second_half_defective":
                _enumerate(lambda i: i >= 500),
        },
        "period_10_against_8_percent_limit": {
            "systematic_pass_percent_of_starts": 90.0,
            "simple_random_pass_probability_percent": round(
                100.0 * _binom_cdf(100, 0.10, 8), 6),
            "within_sample_variance_estimate_percent": 0.0,
            "true_sd_over_starts_percentage_points": 30.0,
        },
        "trend_variant": {
            "true_mean": round(pop_mean, 6),
            "estimate_range": [
                round(min(trend_estimates), 6),
                round(max(trend_estimates), 6)],
            "sd_over_starts": round(sqrt(trend_var), 6),
            "simple_random_standard_error": round(
                sqrt(pop_var / sample_n), 6),
        },
        "fixed_start_inclusion_percent": {
            "chosen_phase": 100.0,
            "other_phases": 0.0,
            "nominal": 10.0},
        "replicated_start_variants_period_10": {
            f"subsamples_{r}": {
                "sd_percentage_points": round(
                    30.0 / sqrt(r), 6),
                "zero_estimate_probability_percent": round(
                    100.0 * 0.9 ** r, 6)}
            for r in (2, 5, 10, 20)},
        "jittered_block_variant_period_10": {
            "standard_error_percentage_points": 3.0,
            "zero_defectives_probability_percent": round(
                100.0 * 0.9 ** 100, 6),
            "at_most_5_percent_probability_percent": round(
                100.0 * _binom_cdf(100, 0.10, 5), 6),
            "at_least_15_percent_probability_percent": round(
                100.0 * (1.0 - _binom_cdf(100, 0.10, 14)), 6),
        },
        "nondivisible_list_variant": {
            "list_units": 1025,
            "interval": 10,
            "sample_sizes_by_start": [
                len(range(s, 1025, 10)) for s in range(10)]},
        "sensitivity_variants": {
            f"sensitivity_{sens:g}": round(
                100.0 * sens * 0.10, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_systematic_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def quota_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Quota sampling: margins are not probabilities.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed two-by-two
    population with both margins 50/50 but joint
    cells 40/10/10/40 percent and assumed cell
    defect rates 2/20/20/2 percent: the true
    rate is 5.6 percent. A quota that matches
    only the two margins can fill the cells
    25/25/25/25 -- both margins perfect -- and
    read 11 percent, about double; the extreme
    margin-perfect fills read 2 percent
    (diagonal cells only) and 20 percent
    (off-diagonal only), so perfect margins are
    compatible with readings from 2 to 20
    percent around a 5.6 percent truth.
    Interlocking the quota to the true joint
    cells repairs that term and no other: random
    selection inside the cells (stratified
    sampling, assumed n = 100 proportional)
    reads 5.6 percent with standard error about
    2.184 points, while the margin-only bias of
    5.4 points is about 2.473 such standard
    errors; but convenience selection inside
    correct cells at an assumed half or quarter
    of each cell rate reads 2.8 or 1.4 percent,
    and weighting or raking back to the margins
    changes nothing when the margins already
    match -- the 11 percent reading stays 11.
    Availability selection is the same mechanism
    in one number: with an assumed true rate of
    10 percent, defective units assumed
    relatively available at ratio 0.1/0.25/0.5/
    2/4 against clean units read about 1.099/
    2.703/5.263/18.182/30.769 percent from the
    available pool. That bias does not shrink
    with sample size: at relative availability
    0.2 assumed the reading is about 2.174
    percent at assumed n = 100, 400 or 10,000
    alike, while the nominal binomial standard
    error at n = 400 is about 0.729 points, so
    the 10 percent truth sits about 10.733
    nominal standard errors away and a nominal
    confidence interval excludes it with near
    certainty -- larger quota samples make the
    wrong number more precise. Filling a quota
    from the easy part of a cell is worse:
    assumed cell rate 10 percent concentrated
    in a hard 20 percent of the cell at 50
    percent, with the easy 80 percent clean,
    reads exactly 0 percent for any quota up to
    80 percent of the cell, about 5.556 percent
    at a 90 percent fill and the true 10 only
    at a complete census of the cell.
    Substitution when a quota is hard to fill
    moves the reading toward the easy group:
    assumed groups 50/50 at 2 and 18 percent
    (true 10) read 8/6/2 percent when an assumed
    25/50/100 percent of the hard group's quota
    is substituted from the easy group. Units
    with zero inclusion chance bound what any
    quota can say: an assumed inaccessible
    20 percent at 30 percent defective with the
    accessible 80 percent at 2.5 percent is a
    true 8 percent that reads 2.5, and knowing
    only the inaccessible share bounds the truth
    between 2 and 22 percent -- bound width
    equals the inaccessible share, 5/10/20/40
    points at assumed shares of 5/10/20/40
    percent, whatever the sample size. Who
    fills the quota is a variance term no
    binomial formula carries: two assumed
    inspector types reading 2 and 18 percent
    (mean 10) give a between-inspector standard
    deviation of 8 points against a nominal
    3-point binomial standard error at assumed
    n = 100, about 7.111 times the variance,
    when one inspector fills the whole sample.
    Imperfect detection scales the reading down
    together: inspector sensitivity of an
    assumed 90/50 percent reads about 5.04/2.8
    percent against the true 5.6. Effective
    quota control multiplies down: nominal
    100 percent times assumed interlocked-joint
    share of 80 percent times assumed
    random-within-cell share of 70 percent
    times assumed acted-on share of 75 percent
    reads 42 percent effective. No value states
    any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import sqrt

    cells = {  # joint share, defect rate (assumed)
        "ax": (0.40, 0.02), "ay": (0.10, 0.20),
        "bx": (0.10, 0.20), "by": (0.40, 0.02)}
    true_rate = sum(w * p for w, p in cells.values())

    def _reading(allocation: dict[str, float]) -> float:
        return round(100.0 * sum(
            allocation[k] * cells[k][1] for k in cells), 6)

    stratified_variance = sum(
        w * w * p * (1.0 - p) / (100.0 * w)
        for w, p in cells.values())
    stratified_se = 100.0 * sqrt(stratified_variance)

    def _availability(ratio: float) -> float:
        p = 0.10
        return round(100.0 * p * ratio
                     / (p * ratio + (1.0 - p)), 6)

    observed = 0.10 * 0.2 / (0.10 * 0.2 + 0.90)
    nominal_se_400 = sqrt(observed * (1.0 - observed) / 400.0)

    return {"quota_sampling": {
        "assumed_design": {
            "joint_cell_shares_percent": {
                k: 100.0 * w for k, (w, p) in cells.items()},
            "cell_defect_rates_percent": {
                k: 100.0 * p for k, (w, p) in cells.items()},
            "margins_percent": [50.0, 50.0],
            "true_percent": round(100.0 * true_rate, 6)},
        "margin_only_fills_percent": {
            "equal_cells_25_each": _reading(
                {k: 0.25 for k in cells}),
            "diagonal_only": _reading(
                {"ax": 0.5, "ay": 0.0, "bx": 0.0, "by": 0.5}),
            "off_diagonal_only": _reading(
                {"ax": 0.0, "ay": 0.5, "bx": 0.5, "by": 0.0}),
            "true_joint_interlocked": _reading(
                {k: w for k, (w, p) in cells.items()}),
            "raking_equal_cells_to_margins": _reading(
                {k: 0.25 for k in cells})},
        "stratified_random_within_cells": {
            "sample_units": 100,
            "standard_error_percentage_points": round(
                stratified_se, 6),
            "margin_only_bias_percentage_points": round(
                11.0 - 100.0 * true_rate, 6),
            "bias_in_stratified_standard_errors": round(
                (11.0 - 100.0 * true_rate) / stratified_se, 6)},
        "within_cell_convenience_percent": {
            f"rate_factor_{factor:g}": round(
                100.0 * true_rate * factor, 6)
            for factor in (1.0, 0.5, 0.25)},
        "availability_selection_percent": {
            f"relative_availability_{ratio:g}":
                _availability(ratio)
            for ratio in (0.1, 0.2, 0.25, 0.5, 1.0, 2.0, 4.0)},
        "bias_does_not_shrink_with_n": {
            "observed_percent": round(100.0 * observed, 6),
            "true_percent": 10.0,
            "nominal_standard_error_percentage_points": {
                f"n_{n}": round(100.0 * sqrt(
                    observed * (1.0 - observed) / n), 6)
                for n in (100, 400, 10000)},
            "truth_in_nominal_standard_errors_n_400": round(
                (0.10 - observed) / nominal_se_400, 6)},
        "easy_part_fill_percent": {
            f"fill_fraction_{fill:g}": round(
                0.0 if fill <= 0.8
                else 100.0 * (fill - 0.8) * 0.5 / fill, 6)
            for fill in (0.1, 0.5, 0.8, 0.9, 0.95, 1.0)},
        "substitution_percent": {
            f"hard_quota_substituted_{share:g}": round(
                (0.5 + 0.5 * share) * 2.0
                + (0.5 - 0.5 * share) * 18.0, 6)
            for share in (0.0, 0.25, 0.5, 1.0)},
        "zero_inclusion_bound": {
            "inaccessible_share_percent": 20.0,
            "accessible_reading_percent": 2.5,
            "true_percent": round(
                0.8 * 2.5 + 0.2 * 30.0, 6),
            "bound_percent": [2.0, 22.0],
            "bound_width_percentage_points": {
                f"inaccessible_{share:g}": round(
                    100.0 * share, 6)
                for share in (0.05, 0.10, 0.20, 0.40)}},
        "inspector_discretion": {
            "readings_percent": [2.0, 18.0],
            "between_inspector_sd_percentage_points": 8.0,
            "nominal_binomial_se_percentage_points": 3.0,
            "variance_ratio": round((8.0 / 3.0) ** 2, 6)},
        "sensitivity_variants_percent": {
            f"sensitivity_{sens:g}": round(
                100.0 * sens * true_rate, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_quota_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def pps_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """PPS sampling: size is a prediction.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed 100 clusters:
    80 small of assumed size 25 units at an
    assumed 20 percent defect rate (5 defective
    each) and 20 large of assumed size 400 at
    an assumed 2.5 percent rate (10 defective
    each): 10,000 units, 600 defective, true
    rate 6 percent, while the unweighted mean
    of cluster rates reads 16.5 percent.
    Probability-proportional-to-size selection
    with replacement, assumed n = 20 draws,
    gives each small cluster an assumed 0.25
    percent draw probability and each large
    one 4 percent (group shares 20/80), and
    the Hansen-Hurwitz estimator is unbiased,
    but its standard error is about 1.565
    points against about 0.447 points for
    equal-probability cluster selection with
    expansion weighting -- about 3.5 times
    worse -- because defect count barely
    follows size here (5 against 10 while size
    differs 16-fold). Reverse the premise and
    the verdict reverses: at an assumed
    constant 6 percent rate in every cluster,
    defective count proportional to size, PPS
    Hansen-Hurwitz variance is exactly zero
    while equal-probability selection reads a
    standard error of about 2.012 points. PPS
    is a bet that size predicts the total, and
    the bet is declared, not assumed. The
    self-weighting second stage is equally
    conditional: an assumed fixed take of 10
    units per selected cluster makes every
    unit's inclusion probability exactly 2
    percent, but an assumed fixed fraction of
    10 percent per cluster instead gives units
    in small clusters about 0.5 percent and in
    large ones about 8 percent inclusion -- a
    16-fold ratio -- and the unweighted unit
    sample reads about 2.769 percent against
    the 6 percent truth. A stale size measure
    rewrites the design silently: large
    clusters recorded at an assumed 200 instead
    of 400 move the group draw share to about
    66.7 percent and an unweighted mean of
    cluster rates reads about 8.333 percent,
    while correct weighting by the actual
    selection probabilities stays unbiased
    with standard error about 0.949 points --
    here the error helps, because it moves
    selection toward equal probability where
    size mispredicts. A minimum recorded size
    does the opposite damage: flooring small
    clusters at an assumed recorded 100 makes
    the group draw shares 50/50 and the
    unweighted reading 11.25 percent. With
    replacement, duplicates spend the sample:
    assumed 20 PPS draws visit only about
    15.066 distinct clusters in expectation
    (about 3.906 small and 11.160 large)
    against about 18.209 under equal
    probability; a given small cluster is
    never drawn about 95.117 percent of the
    time, a given large one about 44.200
    percent, and about 1.153 percent of
    samples contain no small cluster at all.
    A cluster holding an assumed 40 percent of
    all units breaks the without-replacement
    formula outright: n times its share is 8,
    above any inclusion probability, it is hit
    an expected 8 times in 20 with-replacement
    draws, and it must be taken as a certainty
    stratum with the rest sampled separately.
    Clusters recorded with size zero are never
    selected at all: an assumed 10 percent of
    units in zero-recorded clusters at 30
    percent defective with the rest reading
    3 percent is a true 5.7 percent, and
    knowing only the zero-recorded share
    bounds the truth between 2.7 and 12.7
    percent, width equal to the share.
    Unequal weights shrink the sample that
    counts: at the expected composition the
    Hansen-Hurwitz weights (20 for small,
    1.25 for large) give a Kish design effect
    of 3.25, an effective sample of about
    6.154 of the assumed 20 draws. Imperfect
    detection scales the reading down together:
    inspector sensitivity of an assumed 90/50
    percent reads 5.4/3.0 percent against the
    true 6. Effective PPS control multiplies
    down: nominal 100 percent times assumed
    current-size-measure share of 80 percent
    times assumed correct-weighting share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import sqrt

    # (clusters, size, defect rate) assumed
    groups = ((80, 25, 0.20), (20, 400, 0.025))
    total_units = sum(c * s for c, s, p in groups)
    total_defects = sum(c * s * p for c, s, p in groups)
    n_draws = 20

    def _hh_se_pp(rates: tuple[float, float]) -> float:
        var_per_draw = 0.0
        for (count, size, _), rate in zip(groups, rates):
            p_draw = size / total_units
            z = size * rate / p_draw
            var_per_draw += count * p_draw * (
                z - sum(c * s * r for (c, s, _), r
                        in zip(groups, rates))) ** 2
        return 100.0 * sqrt(var_per_draw / n_draws) / total_units

    def _epsem_se_pp(rates: tuple[float, float]) -> float:
        ys = [size * rate for (_, size, _), rate
              in zip(groups, rates)]
        mean_y = sum(c * y for (c, _, _), y
                     in zip(groups, ys)) / 100.0
        var_y = sum(c * (y - mean_y) ** 2
                    for (c, _, _), y in zip(groups, ys)) / 100.0
        return 100.0 * 100.0 * sqrt(var_y / n_draws) / total_units

    rates = (0.20, 0.025)
    distinct = {
        label: round(count * (1.0 - (1.0 - size / total_units)
                              ** n_draws), 6)
        for label, (count, size, _) in
        zip(("small", "large"), groups)}
    weights = [20.0] * 4 + [1.25] * 16
    kish = (len(weights) * sum(w * w for w in weights)
            / sum(weights) ** 2)

    return {"pps_sampling": {
        "assumed_design": {
            "small_clusters": 80, "small_size": 25,
            "small_rate_percent": 20.0,
            "large_clusters": 20, "large_size": 400,
            "large_rate_percent": 2.5,
            "total_units": total_units,
            "true_percent": round(
                100.0 * total_defects / total_units, 6),
            "unweighted_cluster_mean_percent": round(
                100.0 * (80 * 0.20 + 20 * 0.025) / 100.0, 6)},
        "draw_probabilities_percent": {
            "each_small": 0.25, "each_large": 4.0,
            "small_group": 20.0, "large_group": 80.0},
        "standard_errors_percentage_points": {
            "pps_hansen_hurwitz": round(_hh_se_pp(rates), 6),
            "equal_probability_expansion": round(
                _epsem_se_pp(rates), 6),
            "pps_to_equal_probability_ratio": round(
                _hh_se_pp(rates) / _epsem_se_pp(rates), 6),
            "pps_constant_rate_6_percent": round(
                _hh_se_pp((0.06, 0.06)), 6),
            "equal_probability_constant_rate": round(
                _epsem_se_pp((0.06, 0.06)), 6)},
        "second_stage": {
            "fixed_take_units_per_cluster": 10,
            "unit_inclusion_percent_fixed_take": round(
                100.0 * n_draws * 10 / total_units, 6),
            "unit_inclusion_percent_fixed_fraction_10": {
                "small": round(100.0 * n_draws * 0.0025 * 0.10, 6),
                "large": round(100.0 * n_draws * 0.04 * 0.10, 6)},
            "unweighted_reading_fixed_fraction_percent": round(
                100.0 * (0.2 * 2.5 * 0.20 + 0.8 * 40 * 0.025)
                / (0.2 * 2.5 + 0.8 * 40), 6)},
        "stale_size_measure": {
            "large_recorded_size": 200,
            "large_group_draw_share_percent": round(
                100.0 * 4000 / 6000, 6),
            "unweighted_cluster_mean_reading_percent": round(
                (2.0 / 3.0) * 2.5 + (1.0 / 3.0) * 20.0, 6),
            "correctly_weighted_se_percentage_points": round(
                100.0 * sqrt(((1.0 / 3.0) * 600.0 ** 2
                              + (2.0 / 3.0) * 300.0 ** 2)
                             / n_draws) / total_units, 6),
            "small_floored_at_recorded_100_reading_percent":
                11.25},
        "duplicates_with_replacement": {
            "expected_distinct_clusters": round(
                sum(distinct.values()), 6),
            "expected_distinct_by_group": distinct,
            "expected_distinct_equal_probability": round(
                100.0 * (1.0 - 0.99 ** n_draws), 6),
            "given_small_never_drawn_percent": round(
                100.0 * (1.0 - 0.0025) ** n_draws, 6),
            "given_large_never_drawn_percent": round(
                100.0 * (1.0 - 0.04) ** n_draws, 6),
            "no_small_cluster_percent": round(
                100.0 * 0.8 ** n_draws, 6)},
        "certainty_cluster": {
            "share_of_units_percent": 40.0,
            "n_times_share": round(n_draws * 0.40, 6),
            "expected_hits_with_replacement": round(
                n_draws * 0.40, 6)},
        "zero_recorded_size_bound": {
            "zero_recorded_share_percent": 10.0,
            "accessible_reading_percent": 3.0,
            "true_percent": round(0.10 * 30.0 + 0.90 * 3.0, 6),
            "bound_percent": [2.7, 12.7]},
        "weight_variation": {
            "kish_design_effect_expected_composition": round(
                kish, 6),
            "effective_draws_of_20": round(n_draws / kish, 6)},
        "sensitivity_variants_percent": {
            f"sensitivity_{sens:g}": round(6.0 * sens, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_pps_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def two_phase_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Two-phase sampling: the screen is a stratifier.

    Exact arithmetic on assumed premises, not a
    claim about any real lot, supplier, site,
    region or delivery. Assumed true defect rate
    5 percent and an assumed cheap proxy screen
    with assumed sensitivity 80 percent and
    specificity 90 percent: the proxy-positive
    share is 13.5 percent, of which about 29.630
    percent are truly defective, while the
    proxy-negative stratum still carries about
    1.156 percent defective -- the screen sorts,
    it does not diagnose. Assumed budget 12,000
    cost units, proxy cost 1 and gold-standard
    verification cost 20 assumed: gold-standard
    only buys 600 verifications and a standard
    error of about 0.890 points. Two-phase --
    assumed 4,000 screened, then 400 verified
    with optimal allocation about 40/60 across
    proxy-positive and proxy-negative strata --
    reads a standard error of about 0.786 points
    including phase-one weight estimation,
    because the cheap screen concentrates
    verification where defects are. The gain is
    a bet on the screen: an assumed useless
    proxy (sensitivity and specificity 50
    percent) leaves both strata at 5 percent and
    the same budget reads about 1.090 points,
    worse than gold-standard only, the screening
    third of the budget spent for nothing.
    Allocation is the second bet: equal
    allocation across strata reads about 0.786
    points in phase two alone and proportional
    allocation about 0.975, against about 0.771
    optimal, because the small positive stratum
    carries most of the variance. Verifying only
    proxy-positives, the common shortcut, assumes
    the negative stratum clean and reads exactly
    4 percent against the 5 percent truth at
    assumed sensitivity 80, and 2.5 percent at
    assumed sensitivity 50 -- every missed defect
    is a silent subtraction. Pooling the verified
    sample unweighted is the mirror error: at
    40/60 allocation it reads about 12.545
    percent, because verification deliberately
    oversamples the positive stratum and only
    phase-one weights undo that. Differential
    phase-two nonresponse reopens the bias:
    defective units assumed to respond at 50
    percent against 90 for clean units read
    about 3.118 percent weighted, with no
    warning in the response count alone. A
    drifting screen breaks old calibration:
    sensitivity assumed to fall to 50 percent
    moves the positive share to 12 percent and
    applying the old stratum rates reads about
    4.573 percent, while re-estimating both
    strata in phase two stays unbiased -- the
    calibration is perishable, the design is
    not. Cost ratio moves the verdict only at
    the margins here: at assumed gold cost 5 the
    two-phase standard error is about 0.415
    points against about 0.445 gold-only, and at
    assumed gold cost 100 about 1.730 against
    about 1.990. Imperfect verification scales
    the reading down together: gold-standard
    sensitivity of an assumed 90/50 percent
    reads 4.5/2.5 percent against the true 5.
    Effective two-phase control multiplies down:
    nominal 100 percent times assumed
    both-strata-verified share of 80 percent
    times assumed correctly-weighted share of
    70 percent times assumed acted-on share of
    75 percent reads 42 percent effective. No
    value states any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import sqrt

    p, sens, spec = 0.05, 0.80, 0.90
    w_pos = p * sens + (1 - p) * (1 - spec)
    rate_pos = p * sens / w_pos
    rate_neg = p * (1 - sens) / (1 - w_pos)
    var_pos = rate_pos * (1 - rate_pos)
    var_neg = rate_neg * (1 - rate_neg)
    n_phase1, n_phase2, budget = 4000, 400, 12000.0

    def _two_phase_se_pp(gold_cost: float) -> float:
        n2 = (budget - n_phase1) / gold_cost
        s = (w_pos * sqrt(var_pos)
             + (1 - w_pos) * sqrt(var_neg))
        var = (s * s / n2 + (rate_pos - rate_neg) ** 2
               * w_pos * (1 - w_pos) / n_phase1)
        return 100.0 * sqrt(var)

    def _gold_only_se_pp(gold_cost: float) -> float:
        return 100.0 * sqrt(p * (1 - p) / (budget / gold_cost))

    def _alloc_se_pp(n_pos: float, n_neg: float) -> float:
        return 100.0 * sqrt(w_pos ** 2 * var_pos / n_pos
                            + (1 - w_pos) ** 2 * var_neg / n_neg)

    s_opt = w_pos * sqrt(var_pos) + (1 - w_pos) * sqrt(var_neg)
    resp_pos = (rate_pos * 0.5
                / (rate_pos * 0.5 + (1 - rate_pos) * 0.9))
    resp_neg = (rate_neg * 0.5
                / (rate_neg * 0.5 + (1 - rate_neg) * 0.9))
    w_drift = p * 0.5 + (1 - p) * 0.1

    return {"two_phase_sampling": {
        "assumed_design": {
            "true_percent": 5.0,
            "proxy_sensitivity_percent": 80.0,
            "proxy_specificity_percent": 90.0,
            "proxy_positive_share_percent": round(
                100.0 * w_pos, 6),
            "defect_rate_proxy_positive_percent": round(
                100.0 * rate_pos, 6),
            "defect_rate_proxy_negative_percent": round(
                100.0 * rate_neg, 6),
            "budget_cost_units": budget,
            "phase1_screened": n_phase1,
            "phase2_verified": n_phase2},
        "standard_errors_percentage_points": {
            "two_phase_optimal_allocation": round(
                _two_phase_se_pp(20.0), 6),
            "gold_standard_only": round(
                _gold_only_se_pp(20.0), 6),
            "useless_proxy_50_50": round(
                100.0 * sqrt(p * (1 - p) / n_phase2), 6),
            "phase2_optimal": round(
                _alloc_se_pp(0.4 * n_phase2, 0.6 * n_phase2), 6),
            "phase2_equal_allocation": round(
                _alloc_se_pp(200.0, 200.0), 6),
            "phase2_proportional_allocation": round(
                _alloc_se_pp(w_pos * n_phase2,
                             (1 - w_pos) * n_phase2), 6),
            "optimal_allocation_positive_share_percent": round(
                100.0 * w_pos * sqrt(var_pos) / s_opt, 6)},
        "shortcut_readings_percent": {
            "verify_positives_only_sensitivity_80": round(
                100.0 * p * sens, 6),
            "verify_positives_only_sensitivity_50": round(
                100.0 * p * 0.5, 6),
            "pooled_verified_unweighted": round(
                100.0 * (0.4 * rate_pos + 0.6 * rate_neg), 6),
            "differential_nonresponse_weighted": round(
                100.0 * (w_pos * resp_pos
                         + (1 - w_pos) * resp_neg), 6),
            "drifted_sensitivity_50_old_calibration": round(
                100.0 * (w_drift * rate_pos
                         + (1 - w_drift) * rate_neg), 6)},
        "cost_ratio_sensitivity": {
            f"gold_cost_{cost:g}": {
                "two_phase_se_pp": round(
                    _two_phase_se_pp(cost), 6),
                "gold_only_se_pp": round(
                    _gold_only_se_pp(cost), 6)}
            for cost in (5.0, 20.0, 100.0)},
        "sensitivity_variants_percent": {
            f"sensitivity_{sens:g}": round(5.0 * sens, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_two_phase_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}

def capture_recapture_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Capture-recapture (dual-system) estimation:
the overlap is the assumption.

Exact arithmetic on assumed premises, not a
claim about any real lot, supplier, site,
region or delivery. Assumed true total 1,000
defective or missing units and two assumed
independent lists capturing 40 and 30 percent:
the lists hold 400 and 300, the overlap is
120, the union seen is 580 and 420 are seen
by neither -- two lists that together see
most of the total still leave over two fifths
unseen. Lincoln-Petersen (400 x 300 / 120)
reads exactly 1,000 and Chapman about 996.529
with standard error about 58.359, about 5.836
percent, so even the textbook case carries
roughly plus or minus 11 percent at two
standard errors. Small overlap breaks it:
assumed capture 5 percent in each list gives
lists of 50 and expected overlap 2.5, the
chance of zero overlap is about 7.198 percent
and of at most two about 53.750 percent;
overlap 0 makes Lincoln-Petersen infinite
(Chapman 2,600), overlap 1 reads 2,500 and
overlap 3 reads about 833.333 -- one matched
pair moves the estimate by hundreds. Positive
dependence is the silent failure: at assumed
odds ratio 2 between lists the overlap rises
to about 155.378 and the estimate falls to
about 772.311, about 22.769 percent low, and
at odds ratio 4 to about 632.768; negative
dependence at odds ratio 0.5 inflates it to
about 1,386.546 and at 0.25 to about
2,073.610. Two lists alone cannot estimate
that dependence: without an independence
argument the data bound the total only below,
at the 580 seen, with no upper bound.
Heterogeneity acts like positive dependence
even when lists are independent within each
group: assumed half easy units captured at
70 percent in each list and half hard at 10
percent keep the same 400 and 300 list sizes
but overlap 250, reading 640, about 36
percent low; estimating per stratum recovers
500 plus 500, but the hard stratum alone
carries standard error about 144.571 against
about 9.533 for the easy one, so the repair
is paid for in variance where capture is
rare. Matching errors divide straight
through: inflating the overlap by assumed
10/25/50 percent false matches reads about
909.091/800/666.667, missing assumed
10/25/50 percent of true matches reads about
1,111.111/1,333.333/2,000, and assumed 10
percent false positives in each list read
1,210. The population must stay closed:
assumed 10 percent turnover between lists
reads about 1,111.111, and capture changing
behaviour -- marked units recaptured at
assumed 45 percent against 30 unmarked --
reads 800, while marked units avoiding
recapture at assumed 15 percent read 1,600.
Equal sensitivity loss in both lists does not
bias the ratio under independence (assumed
90/50 percent sensitivity still reads 1,000)
but the union seen falls from 580 to about
532.8/320, so a correct total can hide a
shrinking seen set. Effective capture-
recapture control multiplies down: nominal
100 percent times assumed independence-
defended share of 80 percent times assumed
matching-audited share of 70 percent times
assumed acted-on share of 75 percent reads
42 percent effective. No value states any
real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import comb, sqrt

    total, p1, p2 = 1000.0, 0.40, 0.30
    n1, n2 = total * p1, total * p2
    overlap = total * p1 * p2

    def _chapman(a: float, b: float, m: float) -> float:
        return (a + 1.0) * (b + 1.0) / (m + 1.0) - 1.0

    def _chapman_se(a: float, b: float, m: float) -> float:
        var = ((a + 1.0) * (b + 1.0) * (a - m) * (b - m)
               / ((m + 1.0) ** 2 * (m + 2.0)))
        return sqrt(var)

    def _p11(odds_ratio: float) -> float:
        lo = max(0.0, p1 + p2 - 1.0) + 1e-12
        hi = min(p1, p2) - 1e-12
        for _ in range(200):
            mid = (lo + hi) / 2.0
            ratio = (mid * (1.0 - p1 - p2 + mid)
                     / ((p1 - mid) * (p2 - mid)))
            if ratio < odds_ratio:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0

    def _hypergeom(k: int) -> float:
        return (comb(50, k) * comb(950, 50 - k)
                / comb(1000, 50))

    return {"capture_recapture": {
        "assumed_design": {
            "true_total": total,
            "list1_capture_percent": 40.0,
            "list2_capture_percent": 30.0,
            "list1_size": n1,
            "list2_size": n2,
            "overlap": overlap,
            "union_seen": n1 + n2 - overlap,
            "seen_by_neither": total - (n1 + n2 - overlap)},
        "estimators": {
            "lincoln_petersen": round(n1 * n2 / overlap, 6),
            "chapman": round(_chapman(n1, n2, overlap), 6),
            "chapman_standard_error": round(
                _chapman_se(n1, n2, overlap), 6),
            "chapman_cv_percent": round(
                100.0 * _chapman_se(n1, n2, overlap) / total, 6)},
        "small_overlap": {
            "list_sizes": [50, 50],
            "expected_overlap": 2.5,
            "zero_overlap_percent": round(
                100.0 * _hypergeom(0), 6),
            "at_most_two_percent": round(
                100.0 * sum(_hypergeom(k) for k in range(3)), 6),
            "lincoln_petersen_by_overlap": {
                f"overlap_{m}": round(2500.0 / m, 6)
                for m in (1, 2, 3, 5)},
            "chapman_by_overlap": {
                f"overlap_{m}": round(
                    _chapman(50.0, 50.0, float(m)), 6)
                for m in (0, 1, 2, 3, 5)}},
        "dependence_odds_ratio": {
            f"odds_ratio_{theta:g}": {
                "overlap": round(total * _p11(theta), 6),
                "estimate": round(
                    n1 * n2 / (total * _p11(theta)), 6)}
            for theta in (0.25, 0.5, 1.0, 2.0, 4.0)},
        "heterogeneity": {
            "overlap": 250.0,
            "pooled_estimate": round(400.0 * 400.0 / 250.0, 6),
            "easy_stratum_estimate": round(
                350.0 * 350.0 / 245.0, 6),
            "hard_stratum_estimate": round(
                50.0 * 50.0 / 5.0, 6),
            "easy_standard_error": round(
                _chapman_se(350.0, 350.0, 245.0), 6),
            "hard_standard_error": round(
                _chapman_se(50.0, 50.0, 5.0), 6)},
        "matching_and_list_errors": {
            "false_match_inflation_percent": {
                f"inflation_{f:g}": round(total / (1.0 + f), 6)
                for f in (0.10, 0.25, 0.50)},
            "missed_match_percent": {
                f"missed_{f:g}": round(total / (1.0 - f), 6)
                for f in (0.10, 0.25, 0.50)},
            "false_positives_10_percent_each_list": round(
                total * 1.10 * 1.10, 6)},
        "open_population_and_behaviour": {
            "turnover_10_percent_estimate": round(
                400.0 * 300.0 / 108.0, 6),
            "trap_happy_estimate": round(
                400.0 * 360.0 / 180.0, 6),
            "trap_shy_estimate": round(
                400.0 * 240.0 / 60.0, 6)},
        "sensitivity_variants": {
            f"sensitivity_{sens:g}": {
                "union_seen": round(
                    total * (p1 * sens + p2 * sens
                             - p1 * p2 * sens * sens), 6),
                "estimate": round(total, 6)}
            for sens in (1.0, 0.9, 0.5)},
        "lower_bound_without_independence": n1 + n2 - overlap,
        "effective_capture_recapture_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def snowball_rds_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Snowball / respondent-driven sampling: the
network is the assumption.

Exact arithmetic on assumed premises, not a
claim about any real lot, supplier, site,
region or delivery. Assumed true share of
group A (say, sites with a hidden defect)
20 percent, assumed mean network degree 10
in A against 5 in B, and assumed recruitment
A-to-A 80 percent and B-to-A 10 percent
(homophily indices about 0.750 and 0.500):
the referral pool and the long-run chain
composition both sit at about 33.333 percent
A, not 20, because better-connected A
members are recruited at twice the rate --
the naive sample share overstates A by about
13.333 points with no one lying.
Inverse-degree weighting and the equilibrium
(RDS-I) estimator both recover exactly 20
percent under these premises, but they spend
the degree reports: if A underreports degree
by half (5 instead of 10) the weighted
reading is about 33.333 percent, the naive
bias back in full, and if A overreports
twofold (20) it reads about 11.111 percent.
Seeds are not forgotten quickly: from assumed
all-A seeds the A share by wave is
100/80/66/56.2/44.538 percent at waves
0/1/2/3/5 and still about 35.217 percent at
wave 10, converging to 33.333 percent by a
factor 0.7 per wave; under an assumed
bottleneck (cross-recruitment 2 percent
each way) all-A seeds still read about
83.242 percent at wave 10 and about 72.1
percent at wave 20 against a 50 percent
stationary share, so a short chain reports
its seeds and its bottleneck, not the
population. The chain must also survive:
assumed 3 coupons with 50 percent redemption
branch at 1.5 per participant and 5 seeds
reach about 374.434 expected participants by
wave 8, but assumed 30 percent redemption
branches at 0.9, below the one-third
survival threshold, and the whole forest
expects only 50 participants ever -- a dying
chain is a convenience sample with extra
steps. Differential redemption reopens bias
inside the estimator premises: coupons
landing in A assumed redeemed at 80 percent
against 40 percent in B move the stationary
composition to about 62.069 percent A.
Duplicates do the same quietly: assumed 10
percent extra duplicate participations, all
from A, move a 33.333 percent reading to
about 35.484 percent. Precision is not the
nominal n: under an assumed chain
autocorrelation of 0.7 the design effect is
about 5.667, so 400 participants carry the
information of about 70.588 independent draws
and the standard error at 20 percent is
about 4.761 points against 2 points naive.
Imperfect classification scales the reading
down together: inspector sensitivity of an
assumed 90/50 percent reads 18/10 percent
against the true 20 percent after weighting.
Effective snowball control multiplies down:
nominal 100 percent times assumed
seed-and-wave-documented share of 80 percent
times assumed degree-validated share of 70
percent times assumed acted-on share of 75
percent reads 42 percent effective. No value
states any real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import sqrt

    true_a = 0.20
    deg_a, deg_b = 10.0, 5.0
    a_to_a, b_to_a = 0.80, 0.10

    def _stationary(from_a: float, from_b: float) -> float:
        return from_b / ((1.0 - from_a) + from_b)

    def _wave(p0: float, from_a: float, from_b: float,
              waves: int) -> float:
        p = p0
        for _ in range(waves):
            p = from_a * p + from_b * (1.0 - p)
        return p

    pool_a = (true_a * deg_a
              / (true_a * deg_a + (1.0 - true_a) * deg_b))

    def _inverse_degree(reported_deg_a: float) -> float:
        wa = pool_a / reported_deg_a
        wb = (1.0 - pool_a) / deg_b
        return wa / (wa + wb)

    rds1 = ((b_to_a * deg_b)
            / ((1.0 - a_to_a) * deg_a + b_to_a * deg_b))

    # Differential redemption: coupons landing in A
    # redeemed 80 percent, in B 40 percent.
    eff_from_a = (a_to_a * 0.80
                  / (a_to_a * 0.80 + (1.0 - a_to_a) * 0.40))
    eff_from_b = (b_to_a * 0.80
                  / (b_to_a * 0.80 + (1.0 - b_to_a) * 0.40))

    total_branching = 5.0
    current = 5.0
    for _ in range(8):
        current *= 1.5
        total_branching += current

    deff = (1.0 + 0.7) / (1.0 - 0.7)
    se_naive = sqrt(true_a * (1.0 - true_a) / 400.0)

    return {"snowball_rds": {
        "assumed_design": {
            "true_share_a_percent": 20.0,
            "mean_degree_a": deg_a,
            "mean_degree_b": deg_b,
            "recruitment_a_to_a_percent": 80.0,
            "recruitment_b_to_a_percent": 10.0,
            "homophily_a": round(
                (a_to_a - true_a) / (1.0 - true_a), 6),
            "homophily_b": round(
                ((1.0 - b_to_a) - (1.0 - true_a)) / true_a, 6),
        },
        "naive_pool_share_a_percent": round(pool_a * 100.0, 6),
        "stationary_share_a_percent": round(
            _stationary(a_to_a, b_to_a) * 100.0, 6),
        "inverse_degree_estimate_percent": round(
            _inverse_degree(deg_a) * 100.0, 6),
        "equilibrium_rds1_estimate_percent": round(
            rds1 * 100.0, 6),
        "degree_misreport_percent": {
            "a_reports_half": round(
                _inverse_degree(5.0) * 100.0, 6),
            "a_reports_double": round(
                _inverse_degree(20.0) * 100.0, 6),
        },
        "seed_dependence_all_a_seeds_percent": {
            f"wave_{w}": round(
                _wave(1.0, a_to_a, b_to_a, w) * 100.0, 6)
            for w in (0, 1, 2, 3, 5, 10)},
        "bottleneck_cross_2_percent": {
            "stationary_percent": round(
                _stationary(0.98, 0.02) * 100.0, 6),
            "all_a_seeds_wave_10_percent": round(
                _wave(1.0, 0.98, 0.02, 10) * 100.0, 6),
            "all_a_seeds_wave_20_percent": round(
                _wave(1.0, 0.98, 0.02, 20) * 100.0, 6),
        },
        "chain_survival": {
            "branching_50_percent_redemption": 1.5,
            "expected_participants_5_seeds_by_wave_8":
                round(total_branching, 6),
            "branching_30_percent_redemption": 0.9,
            "survival_redemption_threshold_percent": round(
                100.0 / 3.0, 6),
            "expected_participants_ever_30_percent":
                round(5.0 / (1.0 - 0.9), 6),
        },
        "differential_redemption_stationary_percent": round(
            _stationary(eff_from_a, eff_from_b) * 100.0, 6),
        "duplicates_10_percent_all_a_percent": round(
            pool_a * 1.10 / (1.0 + pool_a * 0.10) * 100.0, 6),
        "precision": {
            "assumed_chain_autocorrelation": 0.7,
            "design_effect": round(deff, 6),
            "effective_n_of_400": round(400.0 / deff, 6),
            "standard_error_naive_points": round(
                se_naive * 100.0, 6),
            "standard_error_adjusted_points": round(
                se_naive * sqrt(deff) * 100.0, 6),
        },
        "inspector_sensitivity_percent": {
            f"sensitivity_{sens:g}": round(
                true_a * sens * 100.0, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_snowball_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def adaptive_cluster_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Adaptive cluster sampling: the cluster is
the assumption.

Exact arithmetic on assumed premises, not a
claim about any real lot, supplier, site,
region or delivery. Assumed population of
1,000 units with 50 defective (5 percent)
grouped in 5 networks of 10 defective units
each, the other 950 units clean singletons,
and an assumed initial simple random sample
of 100 units that expands to the whole
network whenever it touches a defective
unit. A network of 10 is touched with
probability about 65.307 percent, so about
3.265 networks are expected to trigger,
about 32.654 defective units are expected
to be observed, and the expected final
sample is about 127.654 units before edge
units. The naive mean of that final sample
reads about 25.580 percent defective, a
total of about 255.799 against the true
50 -- expansion deliberately oversamples
defect, so the final sample cannot be read
as if it were random. The Horvitz-Thompson
estimator over triggered networks (network
total divided by its touch probability) is
unbiased here with standard error about
16.101 against about 20.686 for plain
simple random sampling of 100, a variance
cut of about 39.4 percent bought with about
27.654 percent more expected units; but
assumed edge units of 14 per triggered
network add about 45.715 expected units,
taking the expected final sample to about
173.369, and variance times expected cost
then reads about 44,946 against about
42,793 for simple random sampling -- the
perimeter can eat the whole gain. The
modified Hansen-Hurwitz estimator gains
nothing in this extreme: with homogeneous
networks its transformed value equals the
unit value, so its variance equals simple
random sampling while the field cost is
higher. Everything rides on how clustered
the defect really is: the same 50 defective
as 10 networks of 5 (touch probability
about 41.017 percent) give standard error
about 18.614 at expected final sample about
115.508; as one network of 50 (touch
probability about 99.552 percent) standard
error falls to about 3.353 and a hit reads
about 50.225, but the assumed 0.448 percent
miss reads 0; as 50 isolated singletons
adaptive sampling is simple random sampling
with extra paperwork. If defect is in fact
dispersed, assumed expansion to 4 neighbours
per defective unit found adds about 20
units to find about 0.981 extra defective
units. Neighbourhood definition is a design
choice with teeth: counting diagonals merges
two networks into one of 20, whose touch
probability is about 88.100 percent, raising
both precision and expected cost. False
triggers tax the budget: assumed 2 percent
of clean units falsely triggering expansion
to 4 neighbours adds about 7.6 expected
units for no information. A budget cap that
truncates expansion so only 30 of the 50
defective units are observed reads 40
percent low if the estimator is not adjusted
for the truncation, and all 5 networks
trigger together with probability about
11.501 percent, so the expensive tail is
not rare. Imperfect classification scales
the reading down together: inspector
sensitivity of an assumed 90/50 percent
recognises 45/25 of the 50 defective units.
Effective adaptive control multiplies down:
nominal 100 percent times assumed
cluster-evidence share of 80 percent times
assumed neighbourhood-and-edge-documented
share of 70 percent times assumed acted-on
share of 75 percent reads 42 percent
effective. No value states any real lot or
supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import comb, sqrt

    pop, initial_n, defective = 1000, 100, 50

    def _touch(network_size: int) -> float:
        return 1.0 - (comb(pop - network_size, initial_n)
                      / comb(pop, initial_n))

    def _ht_variance(networks: int, size: int) -> float:
        pi = _touch(size)
        total = float(size)
        var = networks * (1.0 - pi) / pi * total ** 2
        if networks > 1:
            pi_pair = (1.0
                       - 2.0 * comb(pop - size, initial_n)
                       / comb(pop, initial_n)
                       + comb(pop - 2 * size, initial_n)
                       / comb(pop, initial_n))
            var += (networks * (networks - 1)
                    * (pi_pair - pi ** 2) / pi ** 2
                    * total ** 2)
        return var

    share = defective / pop
    s2 = pop / (pop - 1.0) * share * (1.0 - share)
    var_srs = (pop ** 2 * (1.0 - initial_n / pop)
               / initial_n * s2)
    pi10 = _touch(10)
    var_ht = _ht_variance(5, 10)
    defective_observed = defective * pi10
    final_n = (pop - defective) * initial_n / pop \
        + defective_observed
    edge_units = 5.0 * pi10 * 14.0
    p_all_five = sum(
        (-1) ** r * comb(5, r)
        * comb(pop - 10 * r, initial_n) / comb(pop, initial_n)
        for r in range(6))

    return {"adaptive_cluster_sampling": {
        "assumed_design": {
            "population_units": pop,
            "defective_units": defective,
            "networks": 5,
            "network_size": 10,
            "initial_sample_units": initial_n,
            "assumed_edge_units_per_network": 14,
        },
        "touch_probability_percent": {
            f"network_{m}": round(_touch(m) * 100.0, 6)
            for m in (1, 5, 10, 20, 50)},
        "expected_networks_triggered": round(5.0 * pi10, 6),
        "expected_defective_observed": round(
            defective_observed, 6),
        "expected_final_sample_units": round(final_n, 6),
        "expected_edge_units": round(edge_units, 6),
        "expected_final_sample_with_edge_units": round(
            final_n + edge_units, 6),
        "naive_final_sample_reading": {
            "share_percent": round(
                defective_observed / final_n * 100.0, 6),
            "total_estimate": round(
                pop * defective_observed / final_n, 6),
        },
        "simple_random_sampling": {
            "variance_of_total": round(var_srs, 6),
            "standard_error_of_total": round(sqrt(var_srs), 6),
        },
        "horvitz_thompson_5_networks_of_10": {
            "variance_of_total": round(var_ht, 6),
            "standard_error_of_total": round(sqrt(var_ht), 6),
            "variance_cut_percent": round(
                (1.0 - var_ht / var_srs) * 100.0, 6),
            "variance_times_expected_cost": round(
                var_ht * final_n, 6),
            "variance_times_expected_cost_with_edge": round(
                var_ht * (final_n + edge_units), 6),
        },
        "variance_times_cost_simple_random": round(
            var_srs * initial_n, 6),
        "clustering_sensitivity": {
            "10_networks_of_5": {
                "standard_error_of_total": round(
                    sqrt(_ht_variance(10, 5)), 6),
                "expected_final_sample_units": round(
                    95.0 + defective * _touch(5), 6),
            },
            "1_network_of_50": {
                "standard_error_of_total": round(
                    sqrt(_ht_variance(1, 50)), 6),
                "estimate_if_touched": round(
                    defective / _touch(50), 6),
                "miss_probability_percent": round(
                    (1.0 - _touch(50)) * 100.0, 6),
            },
        },
        "probability_all_5_networks_trigger_percent": round(
            p_all_five * 100.0, 6),
        "dispersed_defect_expansion": {
            "extra_units": 20.0,
            "extra_defective_found": round(
                5.0 * 4.0 * 49.0 / 999.0, 6),
        },
        "false_triggers": {
            "expected_false_triggers": round(95.0 * 0.02, 6),
            "expected_extra_units": round(95.0 * 0.02 * 4.0, 6),
        },
        "budget_cap_truncation": {
            "defective_observed_of_50": 30,
            "unadjusted_bias_percent": -40.0,
        },
        "inspector_sensitivity_recognised_of_50": {
            f"sensitivity_{sens:g}": round(
                defective * sens, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_adaptive_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def ranked_set_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Ranked set sampling: the ranking is
the assumption.

Exact arithmetic on assumed premises, not a
claim about any real lot, supplier, site,
region or delivery. Assumed quality score
uniform on [0, 1] (mean 0.5, variance
1/12, about 0.083333), assumed set size
m = 3 and assumed r = 10 cycles: 90 units
are screened by judgment ranking inside
each set of 3, but only 30 are measured,
one per rank per cycle. The rank means are
0.25, 0.5 and 0.75, and the balanced
ranked-set mean has standard error about
0.037268 against about 0.052705 for simple
random sampling of the same 30 measured
units -- variance halved, relative precision
2, bought entirely with ranking. Bigger sets
buy more on paper: m = 2 (60 screened)
standard error about 0.043033, relative
precision 1.5; m = 5 (150 screened) about
0.030429, relative precision 3; m = 10
(300 screened) about 0.022473, relative
precision 5.5 -- but the screening burden
grows with m squared per cycle, and ranking
10 units by eye is a different promise from
ranking 3. Imperfect ranking rents the gain
back: under an assumed concomitant model
where the judgment rank means shrink toward
the overall mean by an assumed ranking
correlation rho, the variance factor against
simple random sampling is 1 - 0.5 rho
squared here, so rho = 0.9/0.8/0.5 reads
variance factor about 0.595/0.680/0.875 and
standard error about 0.040654/0.043461/
0.049301, and rho = 0 is simple random
sampling with extra paperwork; balanced
ranked set sampling stays unbiased at any
rho, so bad ranking wastes effort before it
lies. Screening is not free: if screening
one unit costs an assumed s of measuring
one, the m = 3 design costs 30 + 90 s, and
simple random sampling on the same budget
reads standard error about 0.046225 at
s = 0.1 (ranked set still wins), breaks
even at s = 1/3, and wins outright at
s = 0.5 (budget 75, standard error about
0.033333 against 0.037268); break-even
screening cost is s = 0.25 for m = 2 and
s = 0.4 for m = 5. Which ranks get measured
is a design choice with teeth: measuring
only rank 1 reads 0.25, 50 percent low, and
only rank 3 reads 0.75; median-only ranked
set sampling (30 sets of 3, only the median
measured) reads standard error about
0.040825, worse than balanced; extremes-only
(alternating ranks 1 and 3) reads about
0.035355 here, better than balanced, but
only because the assumed distribution is
symmetric -- under an assumed exponential
score the extremes average about 1.083
against a true mean of 1, an 8.333 percent
bias. Distribution shape sets the ceiling:
perfect-ranking variance factor about 0.5
for the assumed uniform, about 0.523 for an
assumed normal score, about 0.611 for an
assumed exponential score. Ties dissolve
ranking: with an assumed three-level score
in equal thirds, about 11.111 percent of
sets of 3 are all tied and the judgment rank
inside them is arbitrary. A target standard
error of an assumed 0.02 needs about 34.722
cycles (35 whole cycles, 105 measured, 315
screened) against about 208.333 simple
random units (209 whole). Imperfect
classification scales the reading down
together: inspector sensitivity of an
assumed 90/50 percent recognises 45/25 of
an assumed 50 defective units in scope.
Effective ranked-set control multiplies
down: nominal 100 percent times assumed
ranking-evidence share of 80 percent times
assumed set-formation-and-ranking-protocol
documented share of 70 percent times
assumed acted-on share of 75 percent reads
42 percent effective. No value states any
real lot or supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import ceil, sqrt

    sigma2 = 1.0 / 12.0
    measured = 30

    def _design(m: int, r: int) -> dict[str, float]:
        rank_means = [i / (m + 1.0)
                      for i in range(1, m + 1)]
        dev2 = sum((x - 0.5) ** 2 for x in rank_means)
        ratio = dev2 / (m * sigma2)
        var_rss = sigma2 / (m * r) * (1.0 - ratio)
        screened = m * m * r
        breakeven_s = (sigma2 / var_rss - m * r) / screened
        return {
            "set_size": m,
            "cycles": r,
            "measured_units": m * r,
            "screened_units": screened,
            "variance_factor_vs_srs": round(1.0 - ratio, 6),
            "relative_precision": round(1.0 / (1.0 - ratio), 6),
            "standard_error": round(sqrt(var_rss), 6),
            "breakeven_screening_cost_share": round(
                breakeven_s, 6),
        }

    var_srs = sigma2 / measured
    var_rss = sigma2 / measured * 0.5
    median_var = (2.0 * 2.0 / (16.0 * 5.0)) / measured
    extremes_var = (15.0 * 0.0375 + 15.0 * 0.0375) / 900.0
    exp_means = [1.0 / 3.0, 5.0 / 6.0, 11.0 / 6.0]
    exp_ratio = sum((x - 1.0) ** 2 for x in exp_means) / 3.0
    normal_dev2 = 2.0 * 0.846284 ** 2

    return {"ranked_set_sampling": {
        "assumed_design": {
            "score_distribution": "uniform_0_1",
            "mean": 0.5,
            "variance": round(sigma2, 6),
            "set_size": 3,
            "cycles": 10,
            "measured_units": measured,
            "screened_units": 90,
            "rank_means": [0.25, 0.5, 0.75],
        },
        "balanced_m3_r10": {
            "variance": round(var_rss, 6),
            "standard_error": round(sqrt(var_rss), 6),
            "variance_factor_vs_srs": 0.5,
            "relative_precision": 2.0,
        },
        "simple_random_sampling_30": {
            "variance": round(var_srs, 6),
            "standard_error": round(sqrt(var_srs), 6),
        },
        "set_size_sensitivity_at_30_measured": {
            f"m_{m}": _design(m, measured // m)
            for m in (2, 3, 5, 10)},
        "imperfect_ranking": {
            f"rho_{rho:g}": {
                "variance_factor_vs_srs": round(
                    1.0 - 0.5 * rho ** 2, 6),
                "standard_error": round(
                    sqrt(var_srs * (1.0 - 0.5 * rho ** 2)), 6),
            }
            for rho in (1.0, 0.9, 0.8, 0.5, 0.0)},
        "screening_cost": {
            f"s_{s:g}": {
                "total_cost_in_measured_units": round(
                    30.0 + 90.0 * s, 6),
                "srs_standard_error_same_budget": round(
                    sqrt(sigma2 / (30.0 + 90.0 * s)), 6),
            }
            for s in (0.0, 0.1, 0.25, 0.5, 1.0)},
        "breakeven_screening_cost_share_m3": round(1.0 / 3.0, 6),
        "unbalanced_rank_readings": {
            "rank_1_only": 0.25,
            "rank_3_only": 0.75,
            "median_only_standard_error": round(
                sqrt(median_var), 6),
            "extremes_only_standard_error": round(
                sqrt(extremes_var), 6),
            "extremes_only_exponential_mean": round(
                (exp_means[0] + exp_means[2]) / 2.0, 6),
            "extremes_only_exponential_bias_percent": round(
                ((exp_means[0] + exp_means[2]) / 2.0 - 1.0)
                * 100.0, 6),
        },
        "distribution_shape_variance_factor_m3": {
            "uniform": 0.5,
            "normal_assumed_order_means": round(
                1.0 - normal_dev2 / 3.0, 6),
            "exponential": round(1.0 - exp_ratio, 6),
        },
        "all_tied_set_probability_percent": round(
            3.0 * (1.0 / 3.0) ** 3 * 100.0, 6),
        "target_standard_error_0_02": {
            "ranked_set_cycles_exact": round(
                sigma2 * 0.5 / (3.0 * 0.02 ** 2), 6),
            "ranked_set_cycles_whole": ceil(
                sigma2 * 0.5 / (3.0 * 0.02 ** 2)),
            "srs_units_exact": round(sigma2 / 0.02 ** 2, 6),
            "srs_units_whole": ceil(sigma2 / 0.02 ** 2),
        },
        "inspector_sensitivity_recognised_of_50": {
            f"sensitivity_{sens:g}": round(50.0 * sens, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_ranked_set_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def latin_hypercube_sampling_sensitivity(
    assumed_scope_shares_percent: tuple[float, ...] = (
        50.0, 80.0, 100.0),
) -> dict[str, object]:
    """Latin hypercube sampling: the margin is
the assumption.

Exact arithmetic on assumed premises, not a
claim about any real lot, supplier, site,
region or delivery. Assumed inputs uniform on
[0, 1] and assumed N = 10 scenarios, each
input margin split into 10 equal strata with
exactly one scenario per stratum and random
pairing across inputs. For an assumed purely
additive response f(x) = x (mean 0.5,
variance 1/12), the Latin hypercube mean has
standard error about 0.009129 against about
0.091287 for simple random sampling of the
same 10 scenarios -- variance factor 0.01,
relative precision 100, bought entirely by
stratifying the margin. Bigger designs buy
more on paper (N = 5 standard error about
0.025820, factor 0.04; N = 20 about 0.003227,
factor 0.0025; N = 50 about 0.000816, factor
0.0004), and a two-input additive response
f = (x + y) / 2 keeps the same factor (about
0.006455 against about 0.064550). The gain
is rented from additivity: a non-monotone
assumed response f = (x - 0.5) squared keeps
only part of it (standard error about
0.005249 against about 0.023570, variance
factor about 0.0496), and a pure-interaction
assumed response f = (x - 0.5)(y - 0.5), with
no main effects to stratify, is slightly
worse than simple random sampling (about
0.027750 against about 0.026352, variance
factor about 1.109) -- the hypercube
stratifies margins, not the joint space:
with N = 10 in 2 inputs only 10 of 100 joint
cells are occupied (10 percent), and in 5
inputs 10 of 100,000 (0.01 percent). What it
does guarantee is marginal coverage: simple
random sampling of 10 misses the top decile
of an input entirely with probability about
34.868 percent and the top 5 percent with
about 59.874 percent, where the hypercube
misses neither by construction. Pairing is a
design choice with teeth: random pairing
leaves sample correlation between inputs
with standard deviation about 0.333 at
N = 10, sorted pairing forces correlation 1
and reads the interaction response at about
0.083333 against a true mean of 0, and
anti-sorted pairing reads about -0.0825;
correlation control and maximin spacing are
extra promises, not defaults. Centered
(midpoint) strata remove jitter but reopen
bias: exact for f(x) = x, yet the midpoint
mean of (x - 0.5) squared reads 0.0825
against a true 0.083333, 1 percent low. A
single hypercube also carries no unbiased
standard-error estimate of its own:
replicating 5 hypercubes of 10 (50 scenarios)
reads standard error about 0.004082 for
f(x) = x against about 0.000816 for one
hypercube of 50 -- variance 25 times larger,
the price of an error bar with 4 degrees of
freedom (t multiplier about 2.776 against
1.96). A target standard error of an assumed
0.01 for f(x) = x needs N of about 9.410
(10 whole scenarios) against about 833.333
simple random scenarios (834 whole).
Imperfect classification scales the reading
down together: inspector sensitivity of an
assumed 90/50 percent recognises 45/25 of
an assumed 50 defective units in scope.
Effective Latin-hypercube control multiplies
down: nominal 100 percent times assumed
additivity-evidence share of 80 percent
times assumed pairing-and-strata documented
share of 70 percent times assumed acted-on
share of 75 percent reads 42 percent
effective. No value states any real lot or
supplier.
    """
    for scope in assumed_scope_shares_percent:
        if not 0.0 <= scope <= 100.0:
            raise ValueError("scope share in [0, 100]")

    from math import ceil, sqrt

    sigma2 = 1.0 / 12.0
    n = 10

    def _design(k: int) -> dict[str, float]:
        return {
            "scenarios": k,
            "lhs_standard_error": round(
                sqrt(sigma2 / k ** 3), 6),
            "srs_standard_error": round(
                sqrt(sigma2 / k), 6),
            "variance_factor_vs_srs": round(
                1.0 / k ** 2, 6),
            "relative_precision": round(float(k ** 2), 6),
        }

    # Pure interaction, exact over jitter and random pairing.
    mids = [(i + 0.5) / n - 0.5 for i in range(n)]
    s2 = sum(x * x for x in mids)
    sa = sum(x * x + 1.0 / (12.0 * n * n) for x in mids)
    var_inter_lhs = (sa ** 2 / n - s2 ** 2 / n
                     + s2 ** 2 / (n - 1)) / n ** 2
    var_inter_srs = (1.0 / 144.0) / n

    # Non-monotone f = (x - 0.5)^2, exact stratum moments.
    var_nonmono_lhs = 0.0
    for i in range(n):
        a, b = i / n, (i + 1) / n
        eg = (((b - 0.5) ** 3 - (a - 0.5) ** 3) / 3.0) / (b - a)
        eg2 = (((b - 0.5) ** 5 - (a - 0.5) ** 5) / 5.0) / (b - a)
        var_nonmono_lhs += eg2 - eg * eg
    var_nonmono_lhs /= n ** 2
    var_nonmono_srs = (1.0 / 180.0) / n
    midpoint_nonmono = sum(x * x for x in mids) / n

    return {"latin_hypercube_sampling": {
        "assumed_design": {
            "input_distribution": "uniform_0_1",
            "scenarios": n,
            "strata_per_input": n,
        },
        "additive_f_x": {
            "lhs_standard_error": round(
                sqrt(sigma2 / n ** 3), 6),
            "srs_standard_error": round(
                sqrt(sigma2 / n), 6),
            "variance_factor_vs_srs": round(1.0 / n ** 2, 6),
            "relative_precision": float(n ** 2),
        },
        "size_sensitivity_additive": {
            f"n_{k}": _design(k) for k in (5, 10, 20, 50)},
        "additive_two_inputs": {
            "lhs_standard_error": round(
                sqrt(1.0 / (24.0 * n ** 3)), 6),
            "srs_standard_error": round(
                sqrt(1.0 / (24.0 * n)), 6),
            "variance_factor_vs_srs": round(1.0 / n ** 2, 6),
        },
        "nonmonotone_f": {
            "lhs_standard_error": round(
                sqrt(var_nonmono_lhs), 6),
            "srs_standard_error": round(
                sqrt(var_nonmono_srs), 6),
            "variance_factor_vs_srs": round(
                var_nonmono_lhs / var_nonmono_srs, 6),
        },
        "pure_interaction_f": {
            "lhs_standard_error": round(
                sqrt(var_inter_lhs), 6),
            "srs_standard_error": round(
                sqrt(var_inter_srs), 6),
            "variance_factor_vs_srs": round(
                var_inter_lhs / var_inter_srs, 6),
            "true_mean": 0.0,
        },
        "joint_cell_coverage": {
            "inputs_2_cells": 100,
            "inputs_2_occupied_percent": 10.0,
            "inputs_5_cells": 100000,
            "inputs_5_occupied_percent": 0.01,
        },
        "srs_marginal_miss_probability_percent": {
            "top_decile": round(0.9 ** n * 100.0, 6),
            "top_5_percent": round(0.95 ** n * 100.0, 6),
            "top_quartile": round(0.75 ** n * 100.0, 6),
            "lhs_by_construction": 0.0,
        },
        "pairing": {
            "random_pairing_correlation_sd": round(
                1.0 / sqrt(n - 1), 6),
            "sorted_pairing_interaction_reading": round(
                sa / n, 6),
            "anti_sorted_pairing_interaction_reading": round(
                sum(mids[i] * mids[n - 1 - i]
                    for i in range(n)) / n, 6),
        },
        "centered_midpoint": {
            "nonmonotone_reading": round(midpoint_nonmono, 6),
            "nonmonotone_true_mean": round(1.0 / 12.0, 6),
            "nonmonotone_bias_percent": round(
                (midpoint_nonmono - 1.0 / 12.0)
                / (1.0 / 12.0) * 100.0, 6),
        },
        "replication_price": {
            "replicates": 5,
            "replicated_standard_error": round(
                sqrt(sigma2 / n ** 3) / sqrt(5), 6),
            "single_n50_standard_error": round(
                sqrt(sigma2 / 50 ** 3), 6),
            "variance_ratio": 25.0,
            "degrees_of_freedom": 4,
            "t_multiplier": 2.776,
        },
        "target_standard_error_0_01": {
            "lhs_scenarios_exact": round(
                (sigma2 / 0.01 ** 2) ** (1.0 / 3.0), 6),
            "lhs_scenarios_whole": ceil(
                (sigma2 / 0.01 ** 2) ** (1.0 / 3.0)),
            "srs_scenarios_exact": round(
                sigma2 / 0.01 ** 2, 6),
            "srs_scenarios_whole": ceil(sigma2 / 0.01 ** 2),
        },
        "inspector_sensitivity_recognised_of_50": {
            f"sensitivity_{sens:g}": round(50.0 * sens, 6)
            for sens in (1.0, 0.9, 0.5)},
        "effective_latin_hypercube_control_percent": {
            f"scope_{scope:g}": round(
                100.0 * 0.80 * 0.70 * 0.75
                * scope / 100.0, 6)
            for scope in assumed_scope_shares_percent},
    }}


def run_all() -> dict[str, object]:
    return {
        "multilateration": [simulate_scenario(scenario) for scenario in SCENARIOS],
        "timing_range_equivalents_m": {
            "10_ns": round(timing_error_to_range_m(10e-9), 2),
            "100_ns": round(timing_error_to_range_m(100e-9), 2),
            "1_us": round(timing_error_to_range_m(1e-6), 2),
        },
        "clock_drift_24h": {
            "1_ppb_offset_us": round(clock_drift_after_seconds(1, 86_400) * 1e6, 2),
            "10_ppb_offset_us": round(clock_drift_after_seconds(10, 86_400) * 1e6, 2),
            "100_ppb_offset_us": round(clock_drift_after_seconds(100, 86_400) * 1e6, 2),
        },
        "holdover_hours": holdover_table(),
        "eloran_station_lower_bound": round(estimate_eloran_stations(), 2),
        "eloran_station_sensitivity": eloran_station_sensitivity(),
        "pilot_sample_sizes_per_stratum": pilot_sample_table(),
        "receiver_clock_bias": simulate_receiver_clock_bias(),
        "nlos_sensitivity": simulate_nlos_sensitivity(),
        "eloran_cost_sensitivity": eloran_cost_sensitivity(),
        "geometry_dilution_sensitivity": geometry_dilution_sensitivity(),
        "service_availability_sensitivity": service_availability_sensitivity(),
        "integrity_detection_sensitivity": integrity_detection_sensitivity(),
        "dead_reckoning_sensitivity": dead_reckoning_sensitivity(),
        "transmitter_coordinate_sensitivity": transmitter_coordinate_sensitivity(),
        "eloran_asf_sensitivity": eloran_asf_sensitivity(),
        "vertical_observability_sensitivity": vertical_observability_sensitivity(),
        "velocity_estimation_sensitivity": velocity_estimation_sensitivity(),
        "cross_layer_disagreement_sensitivity": cross_layer_disagreement_sensitivity(),
        "rare_event_demonstration_sensitivity": rare_event_demonstration_sensitivity(),
        "ground_truth_error_sensitivity": ground_truth_error_sensitivity(),
        "pilot_effective_sample_sensitivity": pilot_effective_sample_sensitivity(),
        "eloran_asf_grid_sensitivity": eloran_asf_grid_sensitivity(),
        "mobile_positioning_load_sensitivity": mobile_positioning_load_sensitivity(),
        "position_age_sensitivity": position_age_sensitivity(),
        "lifecycle_cost_sensitivity": lifecycle_cost_sensitivity(),
        "repair_time_sensitivity": repair_time_sensitivity(),
        "power_autonomy_sensitivity": power_autonomy_sensitivity(),
        "radio_horizon_sensitivity": radio_horizon_sensitivity(),
        "offline_map_storage_sensitivity": offline_map_storage_sensitivity(),
        "handset_battery_sensitivity": handset_battery_sensitivity(),
        "assistance_data_staleness_sensitivity": assistance_data_staleness_sensitivity(),
        "eloran_skywave_separation_sensitivity": eloran_skywave_separation_sensitivity(),
        "eloran_groundwave_attenuation_sensitivity": eloran_groundwave_attenuation_sensitivity(),
        "positioning_bandwidth_sensitivity": positioning_bandwidth_sensitivity(),
        "jamming_denial_radius_sensitivity": jamming_denial_radius_sensitivity(),
        "two_way_time_transfer_asymmetry_sensitivity": two_way_time_transfer_asymmetry_sensitivity(),
        "receiver_dynamic_range_sensitivity": receiver_dynamic_range_sensitivity(),
        "indoor_penetration_sensitivity": indoor_penetration_sensitivity(),
        "timestamp_quantization_sensitivity": timestamp_quantization_sensitivity(),
        "air_refractivity_sensitivity": air_refractivity_sensitivity(),
        "earth_rotation_sagnac_sensitivity": earth_rotation_sagnac_sensitivity(),
        "earth_curvature_sensitivity": earth_curvature_sensitivity(),
        "fresnel_clearance_sensitivity": fresnel_clearance_sensitivity(),
        "motion_integration_sensitivity": motion_integration_sensitivity(),
        "assistance_coordinate_precision_sensitivity": assistance_coordinate_precision_sensitivity(),
        "signal_repetition_ambiguity_sensitivity": signal_repetition_ambiguity_sensitivity(),
        "channel_sharing_sensitivity": channel_sharing_sensitivity(),
        "time_scale_leap_second_sensitivity":
            time_scale_leap_second_sensitivity(),
        "datum_epoch_crustal_motion_sensitivity":
            datum_epoch_crustal_motion_sensitivity(),
        "polarization_mismatch_sensitivity":
            polarization_mismatch_sensitivity(),
        "fading_margin_sensitivity": fading_margin_sensitivity(),
        "shadowing_margin_sensitivity": shadowing_margin_sensitivity(),
        "carrier_phase_ambiguity_sensitivity":
            carrier_phase_ambiguity_sensitivity(),
        "hardware_internal_delay_sensitivity":
            hardware_internal_delay_sensitivity(),
        "sampling_clock_jitter_sensitivity":
            sampling_clock_jitter_sensitivity(),
        "acquisition_search_sensitivity":
            acquisition_search_sensitivity(),
        "code_tracking_loop_sensitivity":
            code_tracking_loop_sensitivity(),
        "code_multipath_envelope_sensitivity":
            code_multipath_envelope_sensitivity(),
        "adc_quantization_sensitivity":
            adc_quantization_sensitivity(),
        "receiver_noise_figure_sensitivity":
            receiver_noise_figure_sensitivity(),
        "oscillator_temperature_sensitivity":
            oscillator_temperature_sensitivity(),
        "vegetation_attenuation_sensitivity":
            vegetation_attenuation_sensitivity(),
        "smoothing_lag_sensitivity": smoothing_lag_sensitivity(),
        "robust_contamination_sensitivity": robust_contamination_sensitivity(),
        "magnetic_declination_sensitivity": magnetic_declination_sensitivity(),
        "barometer_altitude_sensitivity": barometer_altitude_sensitivity(),
        "aoa_bearing_sensitivity": aoa_bearing_sensitivity(),
        "rssi_ranging_sensitivity": rssi_ranging_sensitivity(),
        "map_matching_sensitivity": map_matching_sensitivity(),
        "step_counting_sensitivity": step_counting_sensitivity(),
        "inertial_bias_sensitivity": inertial_bias_sensitivity(),
        "atmospheric_noise_sensitivity": atmospheric_noise_sensitivity(),
        "eloran_antenna_efficiency_sensitivity":
            eloran_antenna_efficiency_sensitivity(),
        "seasonal_remeasurement_sensitivity":
            seasonal_remeasurement_sensitivity(),
        "brazilian_pricing_uncertainty_sensitivity":
            brazilian_pricing_uncertainty_sensitivity(),
        "eloran_differential_correction_age_sensitivity":
            eloran_differential_correction_age_sensitivity(),
        "integrity_time_to_alert_sensitivity":
            integrity_time_to_alert_sensitivity(),
        "protection_level_sensitivity":
            protection_level_sensitivity(),
        "continuity_risk_sensitivity":
            continuity_risk_sensitivity(),
        "correlated_fusion_sensitivity":
            correlated_fusion_sensitivity(),
        "antenna_lever_arm_sensitivity":
            antenna_lever_arm_sensitivity(),
        "radial_error_metric_sensitivity":
            radial_error_metric_sensitivity(),
        "conditional_accuracy_sensitivity":
            conditional_accuracy_sensitivity(),
        "stratified_aggregation_sensitivity":
            stratified_aggregation_sensitivity(),
        "winners_curse_selection_sensitivity":
            winners_curse_selection_sensitivity(),
        "regression_to_mean_sensitivity":
            regression_to_mean_sensitivity(),
        "alert_base_rate_sensitivity": alert_base_rate_sensitivity(),
        "sequential_peeking_sensitivity": sequential_peeking_sensitivity(),
        "empirical_percentile_uncertainty_sensitivity":
            empirical_percentile_uncertainty_sensitivity(),
        "outlier_trimming_sensitivity": outlier_trimming_sensitivity(),
        "uncertainty_calibration_sensitivity":
            uncertainty_calibration_sensitivity(),
        "anisotropic_ellipse_sensitivity":
            anisotropic_ellipse_sensitivity(),
        "systematic_bias_sensitivity":
            systematic_bias_sensitivity(),
        "device_variance_components_sensitivity":
            device_variance_components_sensitivity(),
        "confidence_vs_prediction_interval_sensitivity":
            confidence_vs_prediction_interval_sensitivity(),
        "equivalence_testing_sensitivity": equivalence_testing_sensitivity(),
        "fleet_maximum_error_sensitivity": fleet_maximum_error_sensitivity(),
        "coverage_weighting_sensitivity": coverage_weighting_sensitivity(),
        "coverage_diminishing_returns_sensitivity":
            coverage_diminishing_returns_sensitivity(),
        "signal_coverage_vs_fix_coverage_sensitivity":
            signal_coverage_vs_fix_coverage_sensitivity(),
        "series_chain_availability_sensitivity":
            series_chain_availability_sensitivity(),
        "common_cause_redundancy_sensitivity":
            common_cause_redundancy_sensitivity(),
        "failover_gap_sensitivity": failover_gap_sensitivity(),
        "spare_stockout_sensitivity": spare_stockout_sensitivity(),
        "repair_crew_queue_sensitivity":
            repair_crew_queue_sensitivity(),
        "depot_travel_time_sensitivity":
            depot_travel_time_sensitivity(),
        "first_time_fix_sensitivity":
            first_time_fix_sensitivity(),
        "repair_time_variability_sensitivity":
            repair_time_variability_sensitivity(),
        "inspection_detection_delay_sensitivity":
            inspection_detection_delay_sensitivity(),
        "preventive_replacement_sensitivity":
            preventive_replacement_sensitivity(),
        "spare_pooling_sensitivity": spare_pooling_sensitivity(),
        "spare_obsolescence_sensitivity":
            spare_obsolescence_sensitivity(),
        "integer_spare_stock_sensitivity":
            integer_spare_stock_sensitivity(),
        "lead_time_variability_sensitivity":
            lead_time_variability_sensitivity(),
        "rotable_repair_pipeline_sensitivity":
            rotable_repair_pipeline_sensitivity(),
        "repair_condemnation_sensitivity":
            repair_condemnation_sensitivity(),
        "no_fault_found_sensitivity": no_fault_found_sensitivity(),
        "phantom_inventory_sensitivity":
            phantom_inventory_sensitivity(),
        "cannibalization_sensitivity":
            cannibalization_sensitivity(),
        "maintenance_induced_failure_sensitivity":
            maintenance_induced_failure_sensitivity(),
        "deferred_maintenance_backlog_sensitivity":
            deferred_maintenance_backlog_sensitivity(),
        "crew_turnover_training_sensitivity":
            crew_turnover_training_sensitivity(),
        "shift_coverage_sensitivity": shift_coverage_sensitivity(),
        "oncall_escalation_sensitivity":
            oncall_escalation_sensitivity(),
        "simultaneous_incident_sensitivity":
            simultaneous_incident_sensitivity(),
        "incident_priority_sensitivity":
            incident_priority_sensitivity(),
        "preemption_restart_cost_sensitivity":
            preemption_restart_cost_sensitivity(),
        "shift_handover_sensitivity":
            shift_handover_sensitivity(),
        "shift_fatigue_sensitivity":
            shift_fatigue_sensitivity(),
        "rest_recovery_sensitivity":
            rest_recovery_sensitivity(),
        "circadian_night_sensitivity":
            circadian_night_sensitivity(),
        "independent_check_sensitivity":
            independent_check_sensitivity(),
        "skill_decay_sensitivity": skill_decay_sensitivity(),
        "version_skew_sensitivity": version_skew_sensitivity(),
        "canary_rollout_sensitivity":
            canary_rollout_sensitivity(),
        "rollback_sensitivity": rollback_sensitivity(),
        "backup_restore_sensitivity":
            backup_restore_sensitivity(),
        "credential_expiry_sensitivity":
            credential_expiry_sensitivity(),
        "revocation_propagation_sensitivity":
            revocation_propagation_sensitivity(),
        "shared_key_blast_radius_sensitivity":
            shared_key_blast_radius_sensitivity(),
        "audit_log_anchor_window_sensitivity":
            audit_log_anchor_window_sensitivity(),
        "quorum_threshold_sensitivity":
            quorum_threshold_sensitivity(),
        "delayed_action_timelock_sensitivity":
            delayed_action_timelock_sensitivity(),
        "break_glass_exception_sensitivity":
            break_glass_exception_sensitivity(),
        "audit_sampling_sensitivity":
            audit_sampling_sensitivity(),
        "segregation_of_duties_sensitivity":
            segregation_of_duties_sensitivity(),
        "mandatory_leave_rotation_sensitivity":
            mandatory_leave_rotation_sensitivity(),
        "anonymous_reporting_sensitivity":
            anonymous_reporting_sensitivity(),
        "cooling_off_revolving_door_sensitivity":
            cooling_off_revolving_door_sensitivity(),
        "single_bid_competition_sensitivity":
            single_bid_competition_sensitivity(),
        "contract_amendment_creep_sensitivity":
            contract_amendment_creep_sensitivity(),
        "performance_bond_sensitivity":
            performance_bond_sensitivity(),
        "liquidated_damages_sensitivity":
            liquidated_damages_sensitivity(),
        "advance_payment_exposure_sensitivity":
            advance_payment_exposure_sensitivity(),
        "price_indexation_mismatch_sensitivity":
            price_indexation_mismatch_sensitivity(),
        "performance_payment_deduction_sensitivity":
            performance_payment_deduction_sensitivity(),
        "retention_holdback_sensitivity":
            retention_holdback_sensitivity(),
        "termination_transition_sensitivity":
            termination_transition_sensitivity(),
        "escrow_deposit_sensitivity":
            escrow_deposit_sensitivity(),
        "step_in_rights_sensitivity":
            step_in_rights_sensitivity(),
        "liability_cap_sensitivity":
            liability_cap_sensitivity(),
        "force_majeure_sensitivity":
            force_majeure_sensitivity(),
        "insurance_coverage_sensitivity":
            insurance_coverage_sensitivity(),
        "dispute_resolution_sensitivity":
            dispute_resolution_sensitivity(),
        "subcontracting_chain_sensitivity":
            subcontracting_chain_sensitivity(),
        "warranty_defect_period_sensitivity":
            warranty_defect_period_sensitivity(),
        "acceptance_testing_sensitivity":
            acceptance_testing_sensitivity(),
        "handover_documentation_sensitivity":
            handover_documentation_sensitivity(),
        "calibration_traceability_sensitivity":
            calibration_traceability_sensitivity(),
        "proficiency_testing_sensitivity":
            proficiency_testing_sensitivity(),
        "measurement_system_sensitivity":
            measurement_system_sensitivity(),
        "control_chart_sensitivity":
            control_chart_sensitivity(),
        "ewma_cusum_sensitivity":
            ewma_cusum_sensitivity(),
        "acceptance_sampling_sensitivity":
            acceptance_sampling_sensitivity(),
        "double_sampling_sensitivity":
            double_sampling_sensitivity(),
        "sequential_sampling_sensitivity":
            sequential_sampling_sensitivity(),
        "variables_sampling_sensitivity":
            variables_sampling_sensitivity(),
        "skip_lot_inspection_sensitivity":
            skip_lot_inspection_sensitivity(),
        "continuous_sampling_sensitivity":
            continuous_sampling_sensitivity(),
        "chain_sampling_sensitivity":
            chain_sampling_sensitivity(),
        "switching_rules_sensitivity":
            switching_rules_sensitivity(),
        "finite_lot_sampling_sensitivity":
            finite_lot_sampling_sensitivity(),
        "stratified_sampling_sensitivity":
            stratified_sampling_sensitivity(),
        "cluster_sampling_sensitivity":
            cluster_sampling_sensitivity(),
        "systematic_sampling_sensitivity":
            systematic_sampling_sensitivity(),
        "quota_sampling_sensitivity":
            quota_sampling_sensitivity(),
        "pps_sampling_sensitivity":
            pps_sampling_sensitivity(),
        "two_phase_sampling_sensitivity":
            two_phase_sampling_sensitivity(),
        "capture_recapture_sensitivity":
            capture_recapture_sensitivity(),
        "snowball_rds_sensitivity":
            snowball_rds_sensitivity(),
        "adaptive_cluster_sampling_sensitivity":
            adaptive_cluster_sampling_sensitivity(),
        "ranked_set_sampling_sensitivity":
            ranked_set_sampling_sensitivity(),
        "latin_hypercube_sampling_sensitivity":
            latin_hypercube_sampling_sensitivity(),
        "delayed_orders_one_day": {
            "10_percent_capacity_loss": round(delayed_orders_scenario(productivity_loss_fraction=0.10)),
            "25_percent_capacity_loss": round(delayed_orders_scenario(productivity_loss_fraction=0.25)),
            "50_percent_capacity_loss": round(delayed_orders_scenario(productivity_loss_fraction=0.50)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_all(), indent=2, ensure_ascii=False))
