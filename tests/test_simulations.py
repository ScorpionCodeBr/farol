import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulations"))

from farol_sim import (
    SCENARIOS,
    clock_drift_after_seconds,
    cross_layer_disagreement_sensitivity,
    dead_reckoning_sensitivity,
    delayed_orders_scenario,
    eloran_asf_grid_sensitivity,
    eloran_asf_sensitivity,
    eloran_cost_sensitivity,
    eloran_station_sensitivity,
    estimate_eloran_stations,
    geometry_dilution_sensitivity,
    ground_truth_error_sensitivity,
    assistance_data_staleness_sensitivity,
    eloran_skywave_separation_sensitivity,
    eloran_groundwave_attenuation_sensitivity,
    positioning_bandwidth_sensitivity,
    jamming_denial_radius_sensitivity,
    two_way_time_transfer_asymmetry_sensitivity,
    receiver_dynamic_range_sensitivity,
    indoor_penetration_sensitivity,
    timestamp_quantization_sensitivity,
    air_refractivity_sensitivity,
    earth_rotation_sagnac_sensitivity,
    earth_curvature_sensitivity,
    fresnel_clearance_sensitivity,
    motion_integration_sensitivity,
    assistance_coordinate_precision_sensitivity,
    signal_repetition_ambiguity_sensitivity,
    channel_sharing_sensitivity,
    time_scale_leap_second_sensitivity,
    datum_epoch_crustal_motion_sensitivity,
    fading_margin_sensitivity,
    shadowing_margin_sensitivity,
    carrier_phase_ambiguity_sensitivity,
    hardware_internal_delay_sensitivity,
    sampling_clock_jitter_sensitivity,
    acquisition_search_sensitivity,
    code_tracking_loop_sensitivity,
    code_multipath_envelope_sensitivity,
    adc_quantization_sensitivity,
    receiver_noise_figure_sensitivity,
    oscillator_temperature_sensitivity,
    vegetation_attenuation_sensitivity,
    robust_contamination_sensitivity,
    magnetic_declination_sensitivity,
    barometer_altitude_sensitivity,
    aoa_bearing_sensitivity,
    map_matching_sensitivity,
    step_counting_sensitivity,
    inertial_bias_sensitivity,
    atmospheric_noise_sensitivity,
    eloran_antenna_efficiency_sensitivity,
    seasonal_remeasurement_sensitivity,
    brazilian_pricing_uncertainty_sensitivity,
    eloran_differential_correction_age_sensitivity,
    eloran_data_channel_sensitivity,
    eloran_cycle_selection_sensitivity,
    eloran_emission_time_sync_sensitivity,
    eloran_pulse_group_budget_sensitivity,
    eloran_station_identification_sensitivity,
    eloran_notch_interference_sensitivity,
    eloran_cross_rate_interference_sensitivity,
    eloran_hfield_orientation_sensitivity,
    eloran_antenna_q_sensitivity,
    eloran_sferic_impulse_sensitivity,
    eloran_pulse_spectrum_sensitivity,
    eloran_threshold_time_walk_sensitivity,
    eloran_phase_code_sensitivity,
    eloran_receiver_filter_group_delay_sensitivity,
    eloran_receiver_sampling_sensitivity,
    eloran_receiver_front_end_sensitivity,
    eloran_receiver_agc_sensitivity,
    eloran_receiver_phase_noise_sensitivity,
    eloran_receiver_image_rejection_sensitivity,
    eloran_receiver_aliasing_sensitivity,
    eloran_receiver_dc_offset_sensitivity,
    eloran_receiver_compression_sensitivity,
    eloran_receiver_intermodulation_sensitivity,
    eloran_receiver_cross_modulation_sensitivity,
    eloran_receiver_flicker_noise_sensitivity,
    eloran_receiver_noise_bandwidth_sensitivity,
    eloran_receiver_selectivity_sensitivity,
    eloran_receiver_half_if_sensitivity,
    eloran_receiver_lo_harmonic_sensitivity,
    eloran_receiver_supply_ripple_sensitivity,
    eloran_receiver_common_mode_rejection_sensitivity,
    eloran_receiver_shielding_sensitivity,
    eloran_receiver_grounding_sensitivity,
    eloran_receiver_mismatch_sensitivity,
    eloran_receiver_self_desense_sensitivity,
    eloran_receiver_quantization_dither_sensitivity,
    eloran_receiver_static_linearity_sensitivity,
    eloran_receiver_settling_memory_sensitivity,
    eloran_receiver_reference_sensitivity,
    eloran_receiver_digital_interface_sensitivity,
    eloran_receiver_thermal_sensitivity,
    eloran_receiver_power_integrity_sensitivity,
    eloran_receiver_esd_protection_sensitivity,
    eloran_receiver_connector_sensitivity,
    eloran_receiver_cable_sensitivity,
    eloran_receiver_lightning_sensitivity,
    eloran_receiver_humidity_sensitivity,
    eloran_receiver_vibration_sensitivity,
    eloran_receiver_magnetic_bias_sensitivity,
    eloran_receiver_aging_sensitivity,
    eloran_receiver_thermal_cycling_sensitivity,
    eloran_receiver_corrosion_sensitivity,
    eloran_receiver_uv_exposure_sensitivity,
    eloran_receiver_dust_ingress_sensitivity,
    eloran_receiver_salt_deposition_sensitivity,
    eloran_receiver_fungal_growth_sensitivity,
    eloran_receiver_insect_ingress_sensitivity,
    eloran_receiver_water_ingress_sensitivity,
    eloran_receiver_ice_accretion_sensitivity,
    eloran_receiver_hail_impact_sensitivity,
    eloran_receiver_wind_loading_sensitivity,
    eloran_receiver_seismic_shock_sensitivity,
    eloran_receiver_drop_impact_sensitivity,
    eloran_receiver_stacking_load_sensitivity,
    eloran_receiver_mounting_fastener_sensitivity,
    eloran_receiver_cable_strain_relief_sensitivity,
    eloran_receiver_gasket_compression_sensitivity,
    eloran_receiver_pressure_vent_sensitivity,
    eloran_receiver_thermal_expansion_sensitivity,
    eloran_receiver_solder_joint_sensitivity,
    eloran_receiver_tin_whisker_sensitivity,
    eloran_receiver_conductive_anodic_filament_sensitivity,
    eloran_receiver_electromigration_sensitivity,
    eloran_receiver_dielectric_breakdown_sensitivity,
    eloran_receiver_varistor_degradation_sensitivity,
    eloran_receiver_fuse_coordination_sensitivity,
    eloran_receiver_gas_discharge_tube_sensitivity,
    eloran_receiver_tvs_clamp_sensitivity,
    eloran_receiver_series_limiting_resistor_sensitivity,
    eloran_receiver_ptc_resettable_fuse_sensitivity,
    eloran_receiver_crowbar_thyristor_sensitivity,
    eloran_receiver_efuse_sensitivity,
    eloran_receiver_reverse_polarity_sensitivity,
    eloran_receiver_redundant_supply_or_sensitivity,
    eloran_receiver_battery_backup_sensitivity,
    eloran_receiver_supercapacitor_holdup_sensitivity,
    eloran_receiver_solar_charging_sensitivity,
    eloran_receiver_dc_dc_converter_sensitivity,
    eloran_receiver_linear_regulator_sensitivity,
    eloran_receiver_watchdog_sensitivity,
    eloran_receiver_rtc_backup_sensitivity,
    eloran_receiver_brownout_supervisor_sensitivity,
    eloran_receiver_soft_start_inrush_sensitivity,
    eloran_receiver_power_sequencing_sensitivity,
    eloran_receiver_crystal_startup_sensitivity,
    eloran_receiver_pll_lock_sensitivity,
    integrity_time_to_alert_sensitivity,
    protection_level_sensitivity,
    continuity_risk_sensitivity,
    correlated_fusion_sensitivity,
    antenna_lever_arm_sensitivity,
    radial_error_metric_sensitivity,
    conditional_accuracy_sensitivity,
    stratified_aggregation_sensitivity,
    winners_curse_selection_sensitivity,
    regression_to_mean_sensitivity,
    alert_base_rate_sensitivity,
    sequential_peeking_sensitivity,
    empirical_percentile_uncertainty_sensitivity,
    outlier_trimming_sensitivity,
    uncertainty_calibration_sensitivity,
    anisotropic_ellipse_sensitivity,
    systematic_bias_sensitivity,
    device_variance_components_sensitivity,
    confidence_vs_prediction_interval_sensitivity,
    equivalence_testing_sensitivity,
    fleet_maximum_error_sensitivity,
    coverage_weighting_sensitivity,
    coverage_diminishing_returns_sensitivity,
    signal_coverage_vs_fix_coverage_sensitivity,
    series_chain_availability_sensitivity,
    common_cause_redundancy_sensitivity,
    failover_gap_sensitivity,
    spare_stockout_sensitivity,
    repair_crew_queue_sensitivity,
    depot_travel_time_sensitivity,
    first_time_fix_sensitivity,
    repair_time_variability_sensitivity,
    inspection_detection_delay_sensitivity,
    preventive_replacement_sensitivity,
    spare_pooling_sensitivity,
    spare_obsolescence_sensitivity,
    integer_spare_stock_sensitivity,
    lead_time_variability_sensitivity,
    rotable_repair_pipeline_sensitivity,
    repair_condemnation_sensitivity,
    no_fault_found_sensitivity,
    cannibalization_sensitivity,
    maintenance_induced_failure_sensitivity,
    deferred_maintenance_backlog_sensitivity,
    crew_turnover_training_sensitivity,
    shift_coverage_sensitivity,
    oncall_escalation_sensitivity,
    simultaneous_incident_sensitivity,
    incident_priority_sensitivity,
    preemption_restart_cost_sensitivity,
    shift_handover_sensitivity,
    shift_fatigue_sensitivity,
    rest_recovery_sensitivity,
    circadian_night_sensitivity,
    independent_check_sensitivity,
    skill_decay_sensitivity,
    version_skew_sensitivity,
    canary_rollout_sensitivity,
    rollback_sensitivity,
    backup_restore_sensitivity,
    credential_expiry_sensitivity,
    revocation_propagation_sensitivity,
    shared_key_blast_radius_sensitivity,
    audit_log_anchor_window_sensitivity,
    quorum_threshold_sensitivity,
    delayed_action_timelock_sensitivity,
    break_glass_exception_sensitivity,
    audit_sampling_sensitivity,
    segregation_of_duties_sensitivity,
    mandatory_leave_rotation_sensitivity,
    anonymous_reporting_sensitivity,
    cooling_off_revolving_door_sensitivity,
    single_bid_competition_sensitivity,
    contract_amendment_creep_sensitivity,
    performance_bond_sensitivity,
    liquidated_damages_sensitivity,
    advance_payment_exposure_sensitivity,
    price_indexation_mismatch_sensitivity,
    performance_payment_deduction_sensitivity,
    retention_holdback_sensitivity,
    termination_transition_sensitivity,
    escrow_deposit_sensitivity,
    step_in_rights_sensitivity,
    liability_cap_sensitivity,
    force_majeure_sensitivity,
    insurance_coverage_sensitivity,
    dispute_resolution_sensitivity,
    subcontracting_chain_sensitivity,
    warranty_defect_period_sensitivity,
    acceptance_testing_sensitivity,
    handover_documentation_sensitivity,
    calibration_traceability_sensitivity,
    proficiency_testing_sensitivity,
    measurement_system_sensitivity,
    control_chart_sensitivity,
    ewma_cusum_sensitivity,
    acceptance_sampling_sensitivity,
    double_sampling_sensitivity,
    sequential_sampling_sensitivity,
    variables_sampling_sensitivity,
    skip_lot_inspection_sensitivity,
    continuous_sampling_sensitivity,
    chain_sampling_sensitivity,
    switching_rules_sensitivity,
    finite_lot_sampling_sensitivity,
    stratified_sampling_sensitivity,
    cluster_sampling_sensitivity,
    systematic_sampling_sensitivity,
    quota_sampling_sensitivity,
    pps_sampling_sensitivity,
    two_phase_sampling_sensitivity,
    capture_recapture_sensitivity,
    snowball_rds_sensitivity,
    adaptive_cluster_sampling_sensitivity,
    ranked_set_sampling_sensitivity,
    latin_hypercube_sampling_sensitivity,
    antithetic_variates_sensitivity,
    control_variates_sensitivity,
    importance_sampling_sensitivity,
    rejection_sampling_sensitivity,
    quasi_monte_carlo_sensitivity,
    markov_chain_monte_carlo_sensitivity,
    sequential_monte_carlo_sensitivity,
    multilevel_monte_carlo_sensitivity,
    conditional_monte_carlo_sensitivity,
    subset_simulation_sensitivity,
    cross_entropy_sensitivity,
    nested_sampling_sensitivity,
    approximate_bayesian_computation_sensitivity,
    synthetic_likelihood_sensitivity,
    variational_inference_sensitivity,
    laplace_approximation_sensitivity,
    hamiltonian_monte_carlo_sensitivity,
    gibbs_sampling_sensitivity,
    slice_sampling_sensitivity,
    metropolis_hastings_sensitivity,
    parallel_tempering_sensitivity,
    simulated_annealing_sensitivity,
    genetic_algorithm_sensitivity,
    differential_evolution_sensitivity,
    phantom_inventory_sensitivity,
    rssi_ranging_sensitivity,
    smoothing_lag_sensitivity,
    polarization_mismatch_sensitivity,
    handset_battery_sensitivity,
    holdover_seconds_to_budget,
    holdover_table,
    integrity_detection_sensitivity,
    lifecycle_cost_sensitivity,
    mobile_positioning_load_sensitivity,
    offline_map_storage_sensitivity,
    pilot_effective_sample_sensitivity,
    pilot_sample_size,
    pilot_sample_table,
    position_age_sensitivity,
    power_autonomy_sensitivity,
    radio_horizon_sensitivity,
    repair_time_sensitivity,
    rare_event_demonstration_sensitivity,
    service_availability,
    service_availability_sensitivity,
    simulate_nlos_sensitivity,
    simulate_receiver_clock_bias,
    simulate_scenario,
    solve_multilateration,
    solve_multilateration_robust,
    solve_pseudoranges_with_clock_bias,
    timing_error_to_range_m,
    transmitter_coordinate_sensitivity,
    velocity_estimation_sensitivity,
    vertical_observability_sensitivity,
)


class MultilaterationTests(unittest.TestCase):
    def test_exact_ranges_recover_position(self):
        transmitters = [(0.0, 0.0), (1_000.0, 0.0), (0.0, 1_000.0), (1_000.0, 1_000.0)]
        true_position = (320.0, 410.0)
        ranges = [
            math.hypot(true_position[0] - x, true_position[1] - y)
            for x, y in transmitters
        ]
        estimated = solve_multilateration(transmitters, ranges, initial_guess=(500.0, 500.0))
        self.assertAlmostEqual(estimated[0], true_position[0], places=5)
        self.assertAlmostEqual(estimated[1], true_position[1], places=5)

    def test_requires_three_transmitters(self):
        with self.assertRaises(ValueError):
            solve_multilateration([(0.0, 0.0), (1.0, 0.0)], [1.0, 1.0])

    def test_urban_scenario_is_more_accurate_than_rural(self):
        by_name = {scenario.name: scenario for scenario in SCENARIOS}
        urban = simulate_scenario(by_name["urban_5g_rtt"], trials=500)
        rural = simulate_scenario(by_name["rural_sparse"], trials=500)
        self.assertLess(urban["median_error_m"], rural["median_error_m"])
        self.assertLess(urban["p80_error_m"], 50.0)

    def test_eloran_scenario_stays_in_tens_of_metres(self):
        by_name = {scenario.name: scenario for scenario in SCENARIOS}
        result = simulate_scenario(by_name["eloran_regional"], trials=500)
        self.assertLess(result["p80_error_m"], 50.0)


    def test_pseudoranges_recover_position_and_clock_bias(self):
        transmitters = [(0.0, 0.0), (1_000.0, 0.0), (0.0, 1_000.0), (1_000.0, 1_000.0)]
        true_position = (320.0, 410.0)
        # 250 m of common bias is an ~834 ns receiver clock offset.
        pseudoranges = [
            math.hypot(true_position[0] - x, true_position[1] - y) + 250.0
            for x, y in transmitters
        ]
        x, y, bias = solve_pseudoranges_with_clock_bias(
            transmitters, pseudoranges, initial_guess=(500.0, 500.0)
        )
        self.assertAlmostEqual(x, true_position[0], places=5)
        self.assertAlmostEqual(y, true_position[1], places=5)
        self.assertAlmostEqual(bias, 250.0, places=5)
        # Three transmitters no longer suffice once the bias is unknown.
        with self.assertRaises(ValueError):
            solve_pseudoranges_with_clock_bias(transmitters[:3], pseudoranges[:3])

    def test_ignoring_receiver_clock_bias_destroys_the_fix(self):
        rows = {r["receiver_clock_bias_m"]: r for r in simulate_receiver_clock_bias(trials=500)}
        # Estimating the bias makes the result indifferent to its size...
        self.assertAlmostEqual(
            rows[0.0]["bias_estimating_median_error_m"],
            rows[300.0]["bias_estimating_median_error_m"],
            places=2,
        )
        # ...while treating pseudoranges as true ranges degrades fast:
        # a 100 m (~334 ns) bias already more than doubles the median.
        self.assertGreater(
            rows[100.0]["naive_median_error_m"],
            2 * rows[100.0]["bias_estimating_median_error_m"],
        )
        self.assertGreater(rows[300.0]["naive_median_error_m"], 100.0)


    def test_robust_solver_discounts_one_long_nlos_range(self):
        transmitters = [
            (0.0, 0.0), (1_000.0, 0.0), (0.0, 1_000.0),
            (1_000.0, 1_000.0), (500.0, -500.0), (-500.0, 500.0),
        ]
        true_position = (320.0, 410.0)
        ranges = [
            math.hypot(true_position[0] - x, true_position[1] - y)
            for x, y in transmitters
        ]
        # One reflected path: 200 m too long, never too short.
        ranges[0] += 200.0
        naive = solve_multilateration(transmitters, ranges)
        robust = solve_multilateration_robust(transmitters, ranges)
        naive_error = math.hypot(
            naive[0] - true_position[0], naive[1] - true_position[1]
        )
        robust_error = math.hypot(
            robust[0] - true_position[0], robust[1] - true_position[1]
        )
        self.assertLess(robust_error, naive_error / 2)

    def test_nlos_sensitivity_and_redundancy(self):
        rows = {
            (r["nlos_probability"], r["transmitters"]): r
            for r in simulate_nlos_sensitivity(trials=1_000)
        }
        # More contamination can only hurt ordinary least squares.
        medians = [
            rows[(p, 6)]["least_squares_median_error_m"]
            for p in (0.0, 0.10, 0.25, 0.50)
        ]
        self.assertEqual(medians, sorted(medians))
        # The robust estimator helps while a minority is contaminated...
        self.assertLess(
            rows[(0.25, 6)]["robust_median_error_m"],
            rows[(0.25, 6)]["least_squares_median_error_m"],
        )
        # ...but with half the ranges NLOS it cannot rescue the 30 m
        # P80 target at six transmitters: honest degradation required.
        self.assertGreater(rows[(0.50, 6)]["robust_p80_error_m"], 30.0)
        # Redundancy is the lever: ten transmitters beat six under NLOS.
        self.assertLess(
            rows[(0.25, 10)]["robust_median_error_m"],
            rows[(0.25, 6)]["robust_median_error_m"],
        )


class TimingAndPlanningTests(unittest.TestCase):
    def test_one_microsecond_is_about_300_metres(self):
        self.assertAlmostEqual(timing_error_to_range_m(1e-6), 299.79, places=2)

    def test_clock_drift_accumulates_linearly(self):
        self.assertAlmostEqual(clock_drift_after_seconds(10, 86_400), 0.000864)

    def test_eloran_station_bound_is_tens_not_thousands(self):
        estimate = estimate_eloran_stations()
        self.assertGreater(estimate, 5)
        self.assertLess(estimate, 50)

    def test_eloran_sensitivity_is_monotonic_and_bounded(self):
        rows = eloran_station_sensitivity()
        by_key = {(r["effective_radius_km"], r["required_overlap"]): r for r in rows}
        est = {k: r["station_estimate_70pct_packing"] for k, r in by_key.items()}
        # Shorter effective radius or more overlap can only raise it.
        self.assertGreater(est[(600.0, 3)], est[(1_000.0, 3)])
        self.assertGreater(est[(1_000.0, 5)], est[(1_000.0, 4)])
        # Triple is non-service geometry; five-fold receivable is the
        # priced service case, ceilings never rounded down.
        self.assertAlmostEqual(est[(1_000.0, 3)], 11.62, places=2)
        for radius, value, ceiling in ((1_000.0, 19.36, 20),
                                       (800.0, 30.25, 31),
                                       (600.0, 53.78, 54)):
            self.assertAlmostEqual(est[(radius, 5)], value, places=2)
            self.assertEqual(by_key[(radius, 5)]["station_ceiling"], ceiling)
        # Pessimistic priced corner is 54, not "low tens"; still tens,
        # not hundreds. A 646 km night radius ceilings at 47.
        self.assertLess(max(est.values()), 60)
        import math
        self.assertEqual(math.ceil(estimate_eloran_stations(
            effective_radius_km=646.0, required_overlap=5)), 47)
        # 70% packing is an estimate, not a bound: the true area lower
        # bound (no packing loss) is lower in every row.
        for r in rows:
            self.assertLess(r["area_lower_bound_no_packing_loss"],
                            r["station_estimate_70pct_packing"])
        self.assertAlmostEqual(
            by_key[(1_000.0, 5)]["area_lower_bound_no_packing_loss"],
            13.55, places=2)

    def test_holdover_budget_arithmetic(self):
        # 1 ppb accumulates 1 ns/s, so 100 ns lasts 100 s.
        self.assertAlmostEqual(holdover_seconds_to_budget(1.0, 100.0), 100.0)
        # Even 0.01 ppb holds the 100 ns positioning budget under 3 hours:
        # holdover alone cannot sustain time-difference positioning for days.
        hours = holdover_seconds_to_budget(0.01, 100.0) / 3_600.0
        self.assertAlmostEqual(hours, 2.778, places=3)
        self.assertLess(hours, 3.0)
        # Ten times the budget or a tenth of the drift: ten times longer.
        rows = {(r["drift_ppb"], r["budget_ns"]): r["holdover_hours"] for r in holdover_table()}
        self.assertAlmostEqual(rows[(0.001, 100.0)], 27.778, places=3)
        self.assertAlmostEqual(rows[(0.01, 1_000.0)], rows[(0.001, 100.0)], places=3)
        with self.assertRaises(ValueError):
            holdover_seconds_to_budget(0.0, 100.0)

    def test_pilot_sample_size_for_percentile_target(self):
        # Estimating the 80%-within-30 m share to +/-5 points at 95%
        # confidence needs 246 independent fixes per stratum; +/-3
        # points needs 683. A handful of demonstration drives cannot
        # confirm or refute the plan's 80th-percentile target.
        self.assertEqual(pilot_sample_size(0.10), 62)
        self.assertEqual(pilot_sample_size(0.05), 246)
        self.assertEqual(pilot_sample_size(0.03), 683)
        self.assertEqual(pilot_sample_size(0.02), 1537)
        rows = pilot_sample_table()
        sizes = [r["independent_fixes_per_stratum"] for r in rows]
        self.assertEqual(sizes, sorted(sizes))
        with self.assertRaises(ValueError):
            pilot_sample_size(0.0)
        with self.assertRaises(ValueError):
            pilot_sample_size(0.05, proportion=1.0)

    def test_eloran_cost_sensitivity_bounds_not_budget(self):
        rows = {r["stations"]: r for r in eloran_cost_sensitivity()}
        self.assertEqual(sorted(rows), [20, 31, 54])  # five-fold service
        # European 2020 unit costs: GBP 4m + GBP 0.25m/yr per
        # transmitter, two control centres at GBP 1m + GBP 0.1m/yr.
        self.assertAlmostEqual(rows[20]["european_2020_capex_gbp_millions"], 82.0)
        self.assertAlmostEqual(
            rows[20]["european_2020_opex_gbp_millions_per_year"], 5.2
        )
        self.assertAlmostEqual(
            rows[54]["european_2020_undiscounted_total_gbp_millions"], 492.0
        )
        # Assumed unverified figure, kept in dollars, never
        # converted and never a sourced reference: USD 15m each.
        self.assertAlmostEqual(
            rows[31]["assumed_unverified_transmitter_capex_usd_millions"], 465.0
        )
        # More stations can only cost more, in either reference.
        for key in (
            "european_2020_capex_gbp_millions",
            "assumed_unverified_transmitter_capex_usd_millions",
        ):
            values = [rows[n][key] for n in (20, 31, 54)]
            self.assertEqual(values, sorted(values))
        with self.assertRaises(ValueError):
            eloran_cost_sensitivity(station_counts=(0,))

    def test_narrow_sector_breaks_pseudoranges_not_round_trip(self):
        rows = {
            (r["transmitters"], r["angular_spread_deg"]): r
            for r in geometry_dilution_sensitivity()
        }
        # All around, estimating the clock bias is free (symmetry):
        # GDOP = 2/sqrt(6), RMS = 15 m sigma * GDOP.
        full = rows[(6, 360.0)]
        self.assertAlmostEqual(full["gdop_round_trip"], 2 / math.sqrt(6), places=3)
        self.assertAlmostEqual(
            full["rms_pseudorange_m"], full["rms_round_trip_m"], places=2
        )
        # A 90-degree sector barely hurts round-trip ranges but the
        # unknown bias is confounded with position along the sector.
        sector = rows[(6, 90.0)]
        self.assertLess(sector["rms_round_trip_m"], 15.0)
        self.assertGreater(sector["rms_pseudorange_m"], 50.0)
        # Narrower sector, worse pseudorange RMS, monotonically.
        pseudo = [
            rows[(6, spread)]["rms_pseudorange_m"]
            for spread in (360.0, 180.0, 120.0, 90.0, 60.0, 30.0)
        ]
        self.assertEqual(pseudo, sorted(pseudo))
        # More transmitters inside the same narrow sector do not fix
        # it: ten at 60 degrees are still far past the 30 m target.
        self.assertGreater(rows[(10, 60.0)]["rms_pseudorange_m"], 90.0)
        with self.assertRaises(ValueError):
            geometry_dilution_sensitivity(spreads_deg=(0.0,))
        with self.assertRaises(ValueError):
            geometry_dilution_sensitivity(transmitter_counts=(3,))

    def test_minimum_coverage_is_fragile_and_common_cause_caps(self):
        # Exactly the minimum four transmitters, each up 99% of the
        # time: a fix needing all four exists 0.99**4 of the time,
        # about 96.06% -- roughly 345 hours a year with no fix.
        self.assertAlmostEqual(
            service_availability(4, per_transmitter_availability=0.99),
            0.99**4,
        )
        rows = {
            (
                r["per_transmitter_availability"],
                r["transmitters_in_range"],
                r["common_cause_outage_probability"],
            ): r
            for r in service_availability_sensitivity()
        }
        self.assertAlmostEqual(
            rows[(0.99, 4, 0.0)]["downtime_hours_per_year"], 345.18, places=2
        )
        # One spare transmitter cuts downtime by a factor of about
        # forty; two spares bring it under an hour a year.
        self.assertLess(rows[(0.99, 5, 0.0)]["downtime_hours_per_year"], 9.0)
        self.assertLess(rows[(0.99, 6, 0.0)]["downtime_hours_per_year"], 1.0)
        # At 95% per transmitter the bare minimum is unusable as a
        # service (about 81.45%) and even six in range leaves about
        # 19.5 hours a year down.
        self.assertAlmostEqual(
            rows[(0.95, 4, 0.0)]["service_availability_percent"],
            81.4506,
            places=3,
        )
        self.assertAlmostEqual(
            rows[(0.95, 6, 0.0)]["downtime_hours_per_year"], 19.53, places=2
        )
        # A 1% common-cause outage caps every configuration at 99%
        # service (about 88 hours a year), however many transmitters
        # are counted: diversity, not just redundancy.
        for count in (4, 5, 6, 8):
            self.assertLessEqual(
                rows[(0.99, count, 0.01)]["service_availability_percent"],
                99.0,
            )
        self.assertAlmostEqual(
            rows[(0.99, 8, 0.01)]["downtime_hours_per_year"], 87.6, places=1
        )
        # More transmitters in range never hurt, at fixed assumptions.
        for availability in (0.95, 0.99):
            values = [
                rows[(availability, count, 0.0)]["service_availability_percent"]
                for count in (4, 5, 6, 8)
            ]
            self.assertEqual(values, sorted(values))
        with self.assertRaises(ValueError):
            service_availability(3, required=4)
        with self.assertRaises(ValueError):
            service_availability(4, per_transmitter_availability=0.0)
        with self.assertRaises(ValueError):
            service_availability(4, common_cause_outage_probability=1.0)

    def test_residual_monitoring_misses_moderate_single_bias(self):
        rows = {
            (row["transmitters"], row["single_measurement_bias_m"]): row
            for row in integrity_detection_sensitivity()
        }
        # False alarms stay near the 0.1% design rate with no bias.
        for count in (4, 5, 6, 8):
            self.assertLess(rows[(count, 0.0)]["detection_percent"], 0.5)
        # A 60 m bias (4 sigma) is mostly missed at every count,
        # yet pulls the median position past the 30 m target at
        # the four-transmitter minimum.
        for count in (4, 5, 6, 8):
            self.assertLess(rows[(count, 60.0)]["detection_percent"], 25.0)
        self.assertGreater(
            rows[(4, 60.0)]["median_position_error_m"], 30.0
        )
        # Larger biases are caught more often, and more
        # transmitters help -- but even 100 m escapes about half
        # the time at the minimum.
        self.assertLess(rows[(4, 100.0)]["detection_percent"], 60.0)
        self.assertGreater(rows[(8, 100.0)]["detection_percent"], 80.0)
        self.assertGreater(rows[(8, 150.0)]["detection_percent"], 99.0)
        with self.assertRaises(ValueError):
            integrity_detection_sensitivity(transmitter_counts=(3,))
        with self.assertRaises(ValueError):
            integrity_detection_sensitivity(range_noise_sigma_m=0.0)

    def test_dead_reckoning_consumes_budget_within_bounded_distance(self):
        rows = {
            (row["heading_error_deg"], row["scale_error_percent"]): row
            for row in dead_reckoning_sensitivity()
        }
        # Even a good 1-degree heading with 2% scale error grows
        # about 26.66 m per kilometre: the 30 m budget alone is
        # gone after about 1,125 m, under 40 s at highway speed.
        good = rows[(1.0, 2.0)]
        self.assertAlmostEqual(good["error_growth_m_per_km"], 26.66, places=2)
        self.assertAlmostEqual(good["distance_to_budget_m"], 1125.3, places=1)
        self.assertLess(good["seconds_to_budget_at_30_m_s"], 40.0)
        # A disturbed 10-degree compass consumes the budget in
        # about 162 m -- about two minutes on foot -- however
        # good the last fix was.
        disturbed = rows[(10.0, 5.0)]
        self.assertLess(disturbed["distance_to_budget_m"], 200.0)
        self.assertLess(disturbed["seconds_to_budget_at_1.4_m_s"], 130.0)
        # Worse heading or scale never helps.
        for scale in (0.0, 2.0, 5.0):
            distances = [
                rows[(heading, scale)]["distance_to_budget_m"]
                for heading in (1.0, 3.0, 10.0)
            ]
            self.assertEqual(distances, sorted(distances, reverse=True))
        with self.assertRaises(ValueError):
            dead_reckoning_sensitivity(
                heading_errors_deg=(0.0,), scale_errors_percent=(0.0,)
            )
        with self.assertRaises(ValueError):
            dead_reckoning_sensitivity(error_budget_m=0.0)

    def test_common_coordinate_shift_is_not_diluted_by_redundancy(self):
        rows = {
            (row["error_mode"], row["coordinate_error_m"], row["transmitters"]): row
            for row in transmitter_coordinate_sensitivity()
        }
        # Independent 30 m coordinate errors act like extra range
        # noise: ten transmitters dilute them below the 30 m P80
        # target, six do not.
        self.assertGreater(rows[("independent", 30.0, 6)]["p80_error_m"], 30.0)
        self.assertLess(rows[("independent", 30.0, 10)]["p80_error_m"], 30.0)
        # A few metres of survey error is negligible next to the
        # 15 m range noise.
        self.assertLess(
            rows[("independent", 3.0, 6)]["p80_error_m"]
            - rows[("independent", 0.0, 6)]["p80_error_m"],
            1.0,
        )
        # A 30 m common shift (datum/frame mismatch) spends the
        # whole budget at any count: median stays at about 31 m
        # with six or ten transmitters, residuals unchanged.
        for count in (6, 10):
            self.assertGreater(
                rows[("common_shift", 30.0, count)]["median_error_m"], 30.0
            )
            self.assertGreater(
                rows[("common_shift", 30.0, count)]["p80_error_m"], 35.0
            )
        with self.assertRaises(ValueError):
            transmitter_coordinate_sensitivity(independent_sigmas_m=(-1.0,))
        with self.assertRaises(ValueError):
            transmitter_coordinate_sensitivity(transmitter_counts=(2,))


    def test_eloran_asf_residual_spends_position_budget_common_offset_hits_timing(self):
        rows = {
            (row["error_mode"], row["asf_error_ns"], row["stations"]): row
            for row in eloran_asf_sensitivity()
        }
        # Independent residual ASF is range error at light speed:
        # 65 ns sigma already pushes P80 past 25 m with four
        # stations, 100 ns past the tens-of-metres target.
        self.assertGreater(
            rows[("independent_residual", 65.0, 4)]["p80_position_error_m"], 25.0
        )
        self.assertGreater(
            rows[("independent_residual", 100.0, 4)]["p80_position_error_m"], 35.0
        )
        self.assertLess(
            rows[("independent_residual", 0.0, 4)]["p80_position_error_m"], 15.0
        )
        # A fifth station helps only modestly against residual ASF.
        self.assertLess(
            rows[("independent_residual", 100.0, 5)]["p80_position_error_m"],
            rows[("independent_residual", 100.0, 4)]["p80_position_error_m"],
        )
        # A common ASF offset is absorbed by the clock estimate:
        # position identical to the zero-residual row, timing wrong
        # by the full offset.
        for count in (4, 5):
            self.assertEqual(
                rows[("common_offset", 1_000.0, count)]["p80_position_error_m"],
                rows[("independent_residual", 0.0, count)]["p80_position_error_m"],
            )
            self.assertGreater(
                rows[("common_offset", 1_000.0, count)]["median_timing_error_ns"],
                990.0,
            )
        with self.assertRaises(ValueError):
            eloran_asf_sensitivity(residual_sigmas_ns=(-1.0,))
        with self.assertRaises(ValueError):
            eloran_asf_sensitivity(station_counts=(3,))


    def test_vertical_observability_height_needs_a_prior(self):
        rows = {row["scenario"]: row for row in vertical_observability_sensitivity()}
        # Equal-height transmitters: the vertical line-of-sight
        # component is identical in every row, hence collinear
        # with the clock-bias column -- height is not
        # identifiable from pseudoranges at all, urban or eLoran.
        self.assertFalse(rows["urban_equal_height_pseudorange"]["height_identifiable"])
        self.assertIsNone(rows["urban_equal_height_pseudorange"]["vertical_sigma_m"])
        self.assertFalse(rows["eloran_equal_mast_pseudorange"]["height_identifiable"])
        # Round-trip ranges remove the clock column but the
        # vertical sigma stays an order of magnitude above the
        # horizontal RMS (urban), and kilometres for eLoran.
        urban_rtt = rows["urban_equal_height_round_trip"]
        self.assertGreater(urban_rtt["vertical_sigma_m"], 100.0)
        self.assertLess(urban_rtt["horizontal_rms_m"], 15.0)
        self.assertGreater(rows["eloran_equal_mast_round_trip"]["vertical_sigma_m"], 10_000.0)
        # Varied tower heights break the exact collinearity yet
        # leave a vertical sigma in the hundreds of metres, and
        # estimating that free height degrades the horizontal fix.
        varied = rows["urban_varied_height_pseudorange"]
        self.assertGreater(varied["vertical_sigma_m"], 400.0)
        self.assertGreater(varied["horizontal_rms_m"], 20.0)
        # A stated height prior (barometer/terrain/floor data)
        # restores the horizontal RMS and the vertical sigma is
        # essentially the prior: ranges add almost nothing.
        prior_row = rows["urban_equal_height_pseudorange_height_prior"]
        self.assertLess(prior_row["horizontal_rms_m"], 15.0)
        self.assertAlmostEqual(prior_row["vertical_sigma_m"], 5.0, places=1)
        self.assertAlmostEqual(
            rows["eloran_pseudorange_height_prior"]["vertical_sigma_m"], 5.0, places=1
        )
        # Only short-range anchors with real height diversity get
        # a metre-class vertical sigma, still above horizontal.
        indoor = rows["indoor_varied_anchor_round_trip"]
        self.assertLess(indoor["vertical_sigma_m"], 3.0)
        self.assertGreater(indoor["vertical_sigma_m"], indoor["horizontal_rms_m"])
        with self.assertRaises(ValueError):
            vertical_observability_sensitivity(height_prior_sigma_m=0.0)


    def test_velocity_from_differenced_fixes_is_noise_amplified(self):
        rows = {row["scenario"]: row for row in velocity_estimation_sensitivity()}
        # Differencing 10 m fixes at 1 Hz: sqrt(2)*10 m/s of noise,
        # useless as a speedometer; even 10 s leaves 1.41 m/s.
        self.assertAlmostEqual(rows["difference_1s"]["velocity_sigma_mps"], 14.142, places=2)
        self.assertAlmostEqual(rows["difference_10s"]["velocity_sigma_mps"], 1.414, places=2)
        # A least-squares slope over the same 10 s window beats the
        # endpoint difference, but precision is bought with age:
        # the 30 s window reaches 0.20 m/s describing 15 s ago.
        self.assertLess(
            rows["slope_11_fixes"]["velocity_sigma_mps"],
            rows["difference_10s"]["velocity_sigma_mps"],
        )
        self.assertAlmostEqual(rows["slope_31_fixes"]["velocity_sigma_mps"], 0.201, places=2)
        self.assertEqual(rows["slope_31_fixes"]["estimate_age_s"], 15.0)
        # Heading from velocity is worst at walking speed.
        self.assertGreater(
            rows["slope_31_fixes"]["heading_sigma_deg_walking_1_4_mps"], 5.0
        )
        self.assertLess(
            rows["slope_31_fixes"]["heading_sigma_deg_vehicle_15_mps"], 1.0
        )
        # Correlated fix errors partly cancel in a difference.
        self.assertLess(
            rows["difference_10s_correlated"]["velocity_sigma_mps"],
            rows["difference_10s"]["velocity_sigma_mps"],
        )
        with self.assertRaises(ValueError):
            velocity_estimation_sensitivity(position_sigma_m=0.0)
        with self.assertRaises(ValueError):
            velocity_estimation_sensitivity(slope_windows_fixes=(1,))

    def test_cross_layer_comparison_misses_small_spoof_offsets(self):
        rows = {
            row["scenario"]: row
            for row in cross_layer_disagreement_sensitivity()
        }
        # Two 10 m layers differ with sigma ~14.14 m per axis, so the
        # 0.1% false-alarm radius is ~52.6 m: a 30 m spoof offset --
        # the whole urban budget -- is caught under 10% of the time,
        # and 90% detection needs an offset of about 69 m.
        row = rows["sigma_10_10_offset_30_averaged_1"]
        self.assertAlmostEqual(row["difference_sigma_m"], 14.14, places=2)
        self.assertAlmostEqual(row["alarm_threshold_m"], 52.57, places=1)
        self.assertLess(row["detection_probability_percent"], 10.0)
        self.assertAlmostEqual(
            row["min_detectable_offset_90pct_m"], 69.0, places=0
        )
        # Detection rises with offset and falls as layers get coarser.
        self.assertGreater(
            rows["sigma_10_10_offset_100_averaged_1"][
                "detection_probability_percent"
            ],
            99.0,
        )
        self.assertLess(
            rows["sigma_15_15_offset_100_averaged_1"][
                "detection_probability_percent"
            ],
            rows["sigma_10_10_offset_100_averaged_1"][
                "detection_probability_percent"
            ],
        )
        self.assertLess(
            rows["sigma_10_30_offset_100_averaged_1"][
                "detection_probability_percent"
            ],
            50.0,
        )
        # Averaging independent comparisons helps sharply on paper;
        # the plan must not promise it for correlated bias.
        self.assertGreater(
            rows["sigma_10_10_offset_30_averaged_10"][
                "detection_probability_percent"
            ],
            99.0,
        )
        with self.assertRaises(ValueError):
            cross_layer_disagreement_sensitivity(false_alarm_rate=0.0)
        with self.assertRaises(ValueError):
            cross_layer_disagreement_sensitivity(cases=((0.0, 10.0, 30.0, 1),))

    def test_rare_event_targets_need_long_failure_free_runs(self):
        result = rare_event_demonstration_sensitivity()
        rows = {
            row["scenario"]: row
            for row in result["demonstration_requirements"]
        }
        # Exact binomial (rule of three): zero failures demonstrate
        # q <= 1% only after 299 independent epochs, q <= 0.1% after
        # 2,995 and q <= 0.01% after 29,956, at 95% confidence.
        self.assertEqual(
            rows["q_0.01_allowed_0"]["independent_epochs_needed"], 299
        )
        self.assertEqual(
            rows["q_0.001_allowed_0"]["independent_epochs_needed"], 2995
        )
        self.assertEqual(
            rows["q_0.0001_allowed_0"]["independent_epochs_needed"], 29956
        )
        # Allowing a failure lengthens the required run.
        self.assertGreater(
            rows["q_0.001_allowed_1"]["independent_epochs_needed"],
            rows["q_0.001_allowed_0"]["independent_epochs_needed"],
        )
        # A 30-day pilot at one independent epoch per hour, even with
        # zero failures, demonstrates only about 99.58% availability --
        # not 99.9%. A full year still does not reach 99.99%.
        bounds = {
            row["scenario"]: row for row in result["pilot_duration_bounds"]
        }
        self.assertAlmostEqual(
            bounds["zero_failures_720_hourly_epochs"][
                "demonstrated_min_availability_percent"
            ],
            99.58,
            places=2,
        )
        self.assertLess(
            bounds["zero_failures_8760_hourly_epochs"][
                "demonstrated_min_availability_percent"
            ],
            99.99,
        )
        with self.assertRaises(ValueError):
            rare_event_demonstration_sensitivity(confidence=1.0)
        with self.assertRaises(ValueError):
            rare_event_demonstration_sensitivity(failure_rates=(0.0,))

    def test_ground_truth_must_be_far_better_than_target(self):
        result = ground_truth_error_sensitivity()
        rows = {
            row["scenario"]: row
            for row in result["truth_error_inflation"]
        }
        # Independent errors add in variance: truth at 30% of the
        # system inflates observed P80 by ~4.4% (30 -> 31.32 m),
        # truth at 50% by ~11.8%, and truth as noisy as the system
        # makes a system exactly at target read as 42.43 m.
        self.assertAlmostEqual(
            rows["truth_ratio_0.3"]["observed_p80_m_if_system_at_target"],
            31.32, places=2)
        self.assertAlmostEqual(
            rows["truth_ratio_0.5"]["inflation_percent"], 11.8, places=1)
        self.assertAlmostEqual(
            rows["truth_ratio_1"]["observed_p80_m_if_system_at_target"],
            42.43, places=2)
        # Keeping inflation under 5% needs truth P80 <= ~9.6 m
        # against a 30 m target; under 2%, <= ~6.0 m.
        budgets = {
            row["scenario"]: row
            for row in result["truth_accuracy_budgets"]
        }
        self.assertAlmostEqual(
            budgets["inflation_budget_0.05"]["max_truth_p80_m"],
            9.6, places=1)
        self.assertAlmostEqual(
            budgets["inflation_budget_0.02"]["max_truth_p80_m"],
            6.03, places=2)
        # Timestamp misalignment is phantom position error:
        # 1 s at 60 km/h is 16.67 m before either system errs.
        align = {
            row["scenario"]: row
            for row in result["timestamp_alignment"]
        }
        self.assertAlmostEqual(
            align["speed_60_kmh_offset_1_s"]["phantom_error_m"],
            16.67, places=2)
        with self.assertRaises(ValueError):
            ground_truth_error_sensitivity(target_p80_m=0.0)
        with self.assertRaises(ValueError):
            ground_truth_error_sensitivity(truth_ratios=(-0.1,))

    def test_correlated_fixes_shrink_effective_pilot_sample(self):
        result = pilot_effective_sample_sensitivity()
        rows = {row["scenario"]: row for row in result["effective_sample"]}
        # One hour at 1 Hz is 3,600 raw fixes but, at neighbour
        # correlation 0.9, only ~190 effective independent positions;
        # at 0.99, ~19. The interval is sqrt(inflation) wider.
        self.assertAlmostEqual(
            rows["rho_0.9"]["effective_independent"], 190.0, places=1)
        self.assertAlmostEqual(
            rows["rho_0.99"]["effective_independent"], 18.6, places=1)
        self.assertAlmostEqual(
            rows["rho_0.9"]["interval_width_multiplier"], 4.35, places=2)
        self.assertEqual(rows["rho_0"]["effective_independent"], 3600.0)
        # Reaching 246 effective positions needs ~4,665 raw fixes at
        # rho=0.9 (38.9 km at 30 km/h) and ~48,855 at rho=0.99.
        self.assertEqual(rows["rho_0.9"]["raw_fixes_for_target"], 4665)
        self.assertAlmostEqual(
            rows["rho_0.9"]["route_km_at_speed_for_target"], 38.9, places=1)
        self.assertEqual(rows["rho_0.99"]["raw_fixes_for_target"], 48855)
        # Spatial reading: assumed 100 m correlation length needs
        # ~230 m spacing for residual correlation 0.1, a 56.4 km
        # route per stratum for 246 kept positions.
        spatial = {row["scenario"]: row for row in result["spatial_thinning"]}
        self.assertEqual(
            spatial["correlation_length_100_m"]
            ["spacing_m_for_residual_correlation"], 230)
        self.assertAlmostEqual(
            spatial["correlation_length_100_m"]["route_km_for_target"],
            56.4, places=1)
        with self.assertRaises(ValueError):
            pilot_effective_sample_sensitivity(correlations=(1.0,))
        with self.assertRaises(ValueError):
            pilot_effective_sample_sensitivity(correlation_lengths_m=(0.0,))

    def test_asf_grid_spacing_depends_on_field_shape(self):
        result = eloran_asf_grid_sensitivity()
        rows = {row["scenario"]: row for row in result["max_spacing"]}
        # Assumed sigma=200 ns, L=50 km: a smooth (Gaussian) field
        # allows ~19.3 km spacing for a 20 ns interpolation sigma
        # (~268 survey points per 100,000 km2 pilot area); a rough
        # (exponential) field with the same sigma and L allows only
        # ~0.9 km. Shape, not sigma alone, budgets the survey.
        row = rows["length_50_km_budget_20_ns"]
        self.assertAlmostEqual(row["max_spacing_km_gaussian"], 19.33, places=2)
        self.assertEqual(row["survey_points_gaussian_per_pilot_area"], 268)
        self.assertAlmostEqual(row["max_spacing_km_exponential"], 0.89, places=2)
        self.assertAlmostEqual(
            rows["length_25_km_budget_20_ns"]["max_spacing_km_gaussian"],
            9.66, places=2)
        # At fixed 20 km spacing and L=50 km the interpolation sigma
        # is ~21 ns if the field is smooth, ~94 ns if it is rough --
        # past the few-tens-of-ns residual the target allows.
        errors = {row["scenario"]: row for row in result["error_at_spacing"]}
        self.assertAlmostEqual(
            errors["spacing_20_km"]["error_sigma_ns_gaussian"], 21.33, places=2)
        self.assertAlmostEqual(
            errors["spacing_20_km"]["error_sigma_ns_exponential"], 93.78, places=2)
        with self.assertRaises(ValueError):
            eloran_asf_grid_sensitivity(sigma_ns=0.0)
        with self.assertRaises(ValueError):
            eloran_asf_grid_sensitivity(correlation_lengths_km=(0.0,))

    def test_mobile_load_scales_per_user_but_broadcast_does_not(self):
        result = mobile_positioning_load_sensitivity()
        demand = {row["scenario"]: row for row in result["demand"]}
        # Assumed 4 kB signalling per fix: 100,000 users fixing every
        # 10 s are 10,000 fixes/s and 320 Mbit/s of aggregate
        # signalling; every 60 s still 53.33 Mbit/s.
        row = demand["users_100000_interval_10_s"]
        self.assertEqual(row["fixes_per_s"], 10000.0)
        self.assertEqual(row["signalling_mbit_per_s"], 320.0)
        self.assertAlmostEqual(
            demand["users_100000_interval_60_s"]["signalling_mbit_per_s"],
            53.33, places=2)
        sector = {row["scenario"]: row for row in result["sector"]}
        # Assumed capacity 20 fixes/s per sector: 500 active users
        # sustain only one fix per 25 s each (10 s fixes overload
        # 2.5x, queue unstable); 2,000 users need 100 s intervals.
        row = sector["sector_users_500_interval_10_s"]
        self.assertEqual(row["utilisation"], 2.5)
        self.assertEqual(row["sustainable_interval_s"], 25.0)
        self.assertIsNone(row["mm1_response_multiplier"])
        self.assertEqual(
            sector["sector_users_2000_interval_60_s"]
            ["sustainable_interval_s"], 100.0)
        # Below capacity the M/M/1 response factor already doubles at
        # 50% utilisation: the cliff, not the average, binds.
        self.assertEqual(
            sector["sector_users_100_interval_10_s"]
            ["mm1_response_multiplier"], 2.0)
        # Broadcast assistance (assumed 10 kB per 60 s) is ~1.33
        # kbit/s however many phones listen.
        self.assertAlmostEqual(
            result["broadcast_assistance_kbit_per_s"], 1.33, places=2)
        with self.assertRaises(ValueError):
            mobile_positioning_load_sensitivity(active_users=(0,))
        with self.assertRaises(ValueError):
            mobile_positioning_load_sensitivity(
                assumed_sector_capacity_fixes_per_s=0.0)

    def test_position_age_spends_budget_without_timestamp(self):
        result = position_age_sensitivity()
        stale = {row["scenario"]: row for row in result["stale"]}
        # Treating a fix as "now" after age t errs by v*t: at
        # 100 km/h one second of age is 27.78 m, nearly the whole
        # 30 m urban budget; five seconds is 138.89 m. Walking
        # (5 km/h) tolerates seconds: 5 s is only 6.94 m.
        self.assertAlmostEqual(
            stale["speed_100_kmh_age_1_s"]["stale_error_m"], 27.78, places=2)
        self.assertAlmostEqual(
            stale["speed_100_kmh_age_5_s"]["stale_error_m"], 138.89, places=2)
        self.assertAlmostEqual(
            stale["speed_5_kmh_age_5_s"]["stale_error_m"], 6.94, places=2)
        max_age = {row["scenario"]: row for row in result["max_age"]}
        # A 5 m staleness allocation allows only 0.30 s of age at
        # 60 km/h and 0.18 s at 100 km/h, but 3.6 s on foot.
        self.assertAlmostEqual(
            max_age["speed_60_kmh_allocation_5_m"]["max_age_s"], 0.30, places=2)
        self.assertAlmostEqual(
            max_age["speed_100_kmh_allocation_5_m"]["max_age_s"], 0.18, places=2)
        self.assertAlmostEqual(
            max_age["speed_5_kmh_allocation_5_m"]["max_age_s"], 3.6, places=2)
        extrapolated = {row["scenario"]: row for row in result["extrapolated"]}
        # Timestamp + velocity extrapolation leaves only the
        # manoeuvre term 0.5*a*t^2: 4 m after 2 s at an assumed
        # 2 m/s^2, but 62.5 m after 5 s at an assumed 5 m/s^2 --
        # extrapolation buys seconds, not minutes.
        self.assertAlmostEqual(
            extrapolated["accel_2_age_2_s"]["residual_m"], 4.0, places=2)
        self.assertAlmostEqual(
            extrapolated["accel_5_age_5_s"]["residual_m"], 62.5, places=2)
        with self.assertRaises(ValueError):
            position_age_sensitivity(speeds_kmh=(0.0,))
        with self.assertRaises(ValueError):
            position_age_sensitivity(ages_s=(-1.0,))

    def test_lifecycle_cost_discounting_and_phasing(self):
        result = lifecycle_cost_sensitivity()
        rows = {row["scenario"]: row for row in result["npv_by_rate"]}
        # Transmitters + control only. At a zero discount rate NPV is
        # the undiscounted total for the 31-station service case.
        self.assertAlmostEqual(
            rows["stations_31_rate_0"]["npv_gbp_millions"], 285.0, places=2)
        self.assertAlmostEqual(
            rows["stations_54_rate_0.06"]["npv_gbp_millions"], 375.14, places=2)
        row6 = rows["stations_31_rate_0.06"]
        self.assertAlmostEqual(row6["npv_gbp_millions"], 217.19, places=2)
        self.assertAlmostEqual(
            row6["opex_share_of_npv_percent"], 41.99, places=2)
        self.assertAlmostEqual(
            row6["equivalent_annual_cost_gbp_millions"], 18.94, places=2)
        # Phasing 31 stations in five annual tranches (7/6/6/6/6) cuts
        # NPV at 6% by 12.07% but delays full coverage by four years.
        phased = result["phased_rollout"]
        self.assertEqual(phased["stations_per_tranche"], [7, 6, 6, 6, 6])
        self.assertAlmostEqual(
            phased["phased_npv_gbp_millions"], 190.98, places=2)
        self.assertAlmostEqual(phased["npv_saving_percent"], 12.07, places=2)
        self.assertEqual(phased["full_coverage_delay_years"], 4)
        with self.assertRaises(ValueError):
            lifecycle_cost_sensitivity(discount_rates=(-0.01,))
        with self.assertRaises(ValueError):
            lifecycle_cost_sensitivity(phased_stations=4, phased_tranches=5)

    def test_repair_time_budget_behind_availability(self):
        result = repair_time_sensitivity()
        rows = {row["scenario"]: row for row in result["max_mean_repair"]}
        # 99% allows 87.6 downtime hours a year; at an assumed
        # 90-day MTBF the mean repair (detection to return to
        # service) must fit in 21.82 hours.
        row = rows["target_0.99_mtbf_90_days"]
        self.assertAlmostEqual(
            row["downtime_budget_hours_per_year"], 87.6, places=2)
        self.assertAlmostEqual(row["max_mean_repair_hours"], 21.82, places=2)
        # 99.9% at the same MTBF allows only 2.16 hours -- no crewed
        # dispatch to a remote site meets that.
        self.assertAlmostEqual(
            rows["target_0.999_mtbf_90_days"]["max_mean_repair_hours"],
            2.16, places=2)
        delivered = {row["scenario"]: row
                     for row in result["delivered_availability"]}
        # A three-day mean repair delivers 96.77% per transmitter,
        # a week 92.78% -- worse than the 95% sensitivity case.
        self.assertAlmostEqual(
            delivered["mtbf_90_days_repair_72_hours"]["availability_percent"],
            96.774, places=3)
        self.assertAlmostEqual(
            delivered["mtbf_90_days_repair_168_hours"]["availability_percent"],
            92.784, places=3)
        planned = {row["scenario"]: row
                   for row in result["planned_maintenance"]}
        # 4 hours of planned maintenance a month (48 h/year) spends
        # 54.8% of the whole 99% budget before any failure; 8 hours
        # a month exceeds it outright.
        self.assertAlmostEqual(
            planned["planned_48_hours_per_year"]
            ["share_of_99_percent_budget_percent"], 54.8, places=1)
        self.assertGreater(
            planned["planned_96_hours_per_year"]
            ["share_of_99_percent_budget_percent"], 100.0)
        with self.assertRaises(ValueError):
            repair_time_sensitivity(availability_targets=(1.0,))
        with self.assertRaises(ValueError):
            repair_time_sensitivity(mtbf_days=(0.0,))


    def test_power_autonomy_battery_hours_fuel_days(self):
        result = power_autonomy_sensitivity()
        rows = {row["scenario"]: row for row in result["autonomy"]}
        # Assumed 10 kW for 72 hours: 720 kWh, about 194 litres of
        # fuel at the assumed conversion but 4.8 tonnes of battery
        # at the assumed usable Wh/kg.
        row = rows["load_10_kw_72_hours"]
        self.assertAlmostEqual(row["energy_kwh"], 720.0, places=1)
        self.assertAlmostEqual(row["fuel_litres"], 194.4, places=1)
        self.assertAlmostEqual(row["battery_mass_tonnes"], 4.8, places=2)
        # Assumed 50 kW for a week: 8,400 kWh and 56 tonnes of
        # battery -- batteries bridge hours, fuel bridges days.
        week = rows["load_50_kw_168_hours"]
        self.assertAlmostEqual(week["energy_kwh"], 8400.0, places=1)
        self.assertAlmostEqual(week["fuel_litres"], 2268.0, places=1)
        self.assertAlmostEqual(week["battery_mass_tonnes"], 56.0, places=2)
        tank = {row["scenario"]: row for row in result["tank_autonomy"]}
        # The same assumed 1,000-litre tank lasts about 370 hours
        # at 10 kW but only about 74 hours at 50 kW.
        self.assertAlmostEqual(
            tank["tank_1000_litres_load_10_kw"]["autonomy_hours"],
            370.4, places=1)
        self.assertAlmostEqual(
            tank["tank_1000_litres_load_50_kw"]["autonomy_hours"],
            74.1, places=1)
        with self.assertRaises(ValueError):
            power_autonomy_sensitivity(site_loads_kw=(0.0,))
        with self.assertRaises(ValueError):
            power_autonomy_sensitivity(fuel_litres_per_kwh=0.0)


    def test_radio_horizon_caps_rural_spacing(self):
        result = radio_horizon_sensitivity()
        rows = {row["scenario"]: row for row in result["spacing"]}
        # Assumed 30 m tower, receiver at 1.5 m: combined horizon
        # about 27.6 km; even fully usable, a mean of six
        # transmitters in range caps grid spacing near 20 km.
        row = rows["tower_30_m_usable_1_mean_6"]
        self.assertAlmostEqual(row["combined_horizon_km"], 27.62, places=2)
        self.assertAlmostEqual(row["max_grid_spacing_km"], 19.99, places=2)
        self.assertAlmostEqual(row["sites_per_100k_km2"], 250.3, places=1)
        # At an assumed 50% usable fraction the spacing halves and
        # the site count quadruples.
        half = rows["tower_30_m_usable_0.5_mean_6"]
        self.assertAlmostEqual(half["max_grid_spacing_km"], 9.99, places=2)
        self.assertAlmostEqual(half["sites_per_100k_km2"], 1001.1, places=1)
        # Square-root law: a 100 m tower stretches the horizon only
        # to about 46.3 km, not proportionally to height.
        tall = rows["tower_100_m_usable_1_mean_6"]
        self.assertAlmostEqual(tall["combined_horizon_km"], 46.27, places=2)
        self.assertAlmostEqual(tall["max_grid_spacing_km"], 33.48, places=2)
        # The bare minimum of four allows wider spacing than six.
        minimum = rows["tower_30_m_usable_1_mean_4"]
        self.assertGreater(
            minimum["max_grid_spacing_km"], row["max_grid_spacing_km"])
        with self.assertRaises(ValueError):
            radio_horizon_sensitivity(tower_heights_m=(0.0,))
        with self.assertRaises(ValueError):
            radio_horizon_sensitivity(usable_radius_fractions=(1.5,))


    def test_offline_map_packs_must_be_tiered_by_zoom(self):
        result = offline_map_storage_sensitivity()
        rows = {row["scenario"]: row for row in result["packs"]}
        # Assumed 30 kB tiles, Brazil-scale assumed area: zoom 12
        # fits a phone at about 2.86 GB, zoom 14 does not, at
        # about 45.68 GB (60.91 GB with the lower-zoom pyramid).
        overview = rows["zoom_12_area_8500000_km2_tile_30_kb"]
        self.assertAlmostEqual(
            overview["storage_gb_top_zoom"], 2.855, places=3)
        self.assertAlmostEqual(
            overview["storage_gb_with_pyramid"], 3.807, places=3)
        street = rows["zoom_14_area_8500000_km2_tile_30_kb"]
        self.assertAlmostEqual(street["tiles"], 1_522_733, delta=2)
        self.assertAlmostEqual(
            street["storage_gb_top_zoom"], 45.682, places=3)
        self.assertAlmostEqual(
            street["storage_gb_with_pyramid"], 60.909, places=3)
        # Two zoom levels multiply the tile count by 16.
        self.assertAlmostEqual(
            street["tiles"] / overview["tiles"], 16.0, places=2)
        # Tiered packs stay small: an assumed region at zoom 14
        # and an assumed city at zoom 16.
        region = rows["zoom_14_area_100000_km2_tile_30_kb"]
        self.assertAlmostEqual(
            region["storage_gb_top_zoom"], 0.537, places=3)
        city = rows["zoom_16_area_1000_km2_tile_30_kb"]
        self.assertAlmostEqual(
            city["storage_gb_top_zoom"], 0.086, places=3)
        with self.assertRaises(ValueError):
            offline_map_storage_sensitivity(areas_km2=(0.0,))
        with self.assertRaises(ValueError):
            offline_map_storage_sensitivity(assumed_tile_kb=(0.0,))


    def test_handset_battery_screen_dominates_duty_cycle_saves_days(self):
        result = handset_battery_sensitivity()
        rows = {row["scenario"]: row for row in result["modes"]}
        # Assumed 12 Wh usable: screen-on navigation at an assumed
        # 2.5 W dies the same day, about 4.8 hours.
        screen = rows["screen_on_navigation"]
        self.assertAlmostEqual(screen["endurance_hours"], 4.8, places=1)
        # Screen-off continuous positioning at an assumed 0.4 W
        # lasts about 30 hours.
        continuous = rows["screen_off_continuous"]
        self.assertAlmostEqual(
            continuous["endurance_hours"], 30.0, places=1)
        # Duty-cycling an assumed 5 s fix every 60 s stretches
        # endurance to about 232 hours (about 9.7 days); every
        # 10 s only to about 57 hours.
        minute = rows["duty_cycled_fix_every_60_s"]
        self.assertAlmostEqual(minute["endurance_hours"], 232.3, places=1)
        self.assertAlmostEqual(minute["endurance_days"], 9.68, places=2)
        ten = rows["duty_cycled_fix_every_10_s"]
        self.assertAlmostEqual(ten["endurance_hours"], 57.1, places=1)
        self.assertGreater(
            minute["endurance_hours"], continuous["endurance_hours"])
        # One assumed fix costs about 0.556 mWh.
        self.assertAlmostEqual(result["fix_energy_mwh"], 0.556, places=3)
        with self.assertRaises(ValueError):
            handset_battery_sensitivity(usable_battery_wh=0.0)
        with self.assertRaises(ValueError):
            handset_battery_sensitivity(fix_intervals_seconds=(5.0,))


    def test_assistance_data_staleness_spends_range_budget(self):
        result = assistance_data_staleness_sensitivity()
        max_age = {
            (row["range_budget_m"], row["assumed_drift_ppb"]):
                row["max_correction_age_seconds"]
            for row in result["max_correction_age"]
        }
        # A 10 m budget is about 33.36 ns: at an assumed 10 ppb
        # residual drift a clock correction may age only about
        # 3.34 s; at 1 ppb about 33.36 s; only 0.1 ppb tolerates
        # minutes.
        self.assertAlmostEqual(max_age[(10.0, 10.0)], 3.34, places=2)
        self.assertAlmostEqual(max_age[(10.0, 1.0)], 33.36, places=2)
        self.assertAlmostEqual(max_age[(10.0, 0.1)], 333.56, places=2)
        # The 30 m budget (about 100.07 ns) allows about 10 s at
        # 10 ppb and about 1 s at 100 ppb.
        self.assertAlmostEqual(max_age[(30.0, 10.0)], 10.01, places=2)
        self.assertAlmostEqual(max_age[(30.0, 100.0)], 1.0, places=2)
        # Error by age at the assumed 10 ppb reference: 10 s old is
        # about 30 m of range error, 60 s about 180 m.
        by_age = {row["correction_age_seconds"]: row
                  for row in result["error_by_age"]}
        self.assertAlmostEqual(by_age[10.0]["range_error_m"], 30.0, places=1)
        self.assertAlmostEqual(by_age[60.0]["range_error_m"], 179.9, places=1)
        self.assertAlmostEqual(by_age[300.0]["range_error_m"], 899.4, places=1)
        with self.assertRaises(ValueError):
            assistance_data_staleness_sensitivity(drift_ppb_values=(0.0,))
        with self.assertRaises(ValueError):
            assistance_data_staleness_sensitivity(range_budgets_m=(0.0,))


    def test_skywave_separation_shrinks_with_distance(self):
        result = eloran_skywave_separation_sensitivity()
        by_distance = {row["distance_km"]: row
                       for row in result["separation_by_distance"]}
        # At an assumed 90 km reflection height the skywave trails
        # the groundwave by about 353 us at 100 km, about 105 us at
        # 500 km and only about 54 us at 1,000 km: the far edge of
        # coverage is where the two are hardest to separate.
        self.assertAlmostEqual(by_distance[100.0]["delay_us_h90"], 353.3, places=1)
        self.assertAlmostEqual(by_distance[500.0]["delay_us_h90"], 104.8, places=1)
        self.assertAlmostEqual(by_distance[1000.0]["delay_us_h90"], 53.6, places=1)
        self.assertAlmostEqual(by_distance[1500.0]["delay_us_h90"], 35.9, places=1)
        delays = [row["delay_us_h90"] for row in result["separation_by_distance"]]
        self.assertEqual(delays, sorted(delays, reverse=True))
        # A lower assumed reflection height separates less at the
        # same distance.
        self.assertLess(by_distance[500.0]["delay_us_h70"],
                        by_distance[500.0]["delay_us_h90"])
        # Inverted geometry: an assumed 50 us clean window caps the
        # usable radius near 1,073 km at h=90 km and near 646 km at
        # h=70 km; an assumed 100 us window caps it near 525 km.
        by_window = {row["assumed_clean_window_us"]: row
                     for row in result["max_radius_by_window"]}
        self.assertAlmostEqual(by_window[50.0]["max_radius_km_h90"], 1073.3, places=1)
        self.assertAlmostEqual(by_window[50.0]["max_radius_km_h70"], 646.3, places=1)
        self.assertAlmostEqual(by_window[100.0]["max_radius_km_h90"], 525.4, places=1)
        with self.assertRaises(ValueError):
            eloran_skywave_separation_sensitivity(distances_km=(0.0,))
        with self.assertRaises(ValueError):
            eloran_skywave_separation_sensitivity(reflection_heights_km=(0.0,))


    def test_groundwave_attenuation_sets_eloran_radius(self):
        result = eloran_groundwave_attenuation_sensitivity()
        by_alpha = {row["assumed_attenuation_db_per_100km"]: row
                    for row in result["radius_by_attenuation"]}
        # With an assumed 40 dB margin at 100 km, spreading alone
        # reaches about 10,000 km (a bound, not coverage), while
        # assumed ground attenuation caps the radius near 1,660 km
        # at 1 dB/100 km, 1,070 km at 2, 823 km at 3 and 683 km
        # at 4: attenuation, not spreading, sets the radius.
        self.assertAlmostEqual(by_alpha[0.0]["max_radius_km"], 10000.0, places=0)
        self.assertAlmostEqual(by_alpha[1.0]["max_radius_km"], 1659.9, places=0)
        self.assertAlmostEqual(by_alpha[2.0]["max_radius_km"], 1070.4, places=0)
        self.assertAlmostEqual(by_alpha[3.0]["max_radius_km"], 823.0, places=0)
        self.assertAlmostEqual(by_alpha[4.0]["max_radius_km"], 682.8, places=0)
        radii = [row["max_radius_km"] for row in result["radius_by_attenuation"]]
        self.assertEqual(radii, sorted(radii, reverse=True))
        # The triple-coverage station lower bound roughly doubles
        # between the 2 and 4 dB/100 km assumptions.
        self.assertAlmostEqual(
            by_alpha[2.0]["station_estimate_triple_coverage_non_service"], 10.14, places=1)
        self.assertAlmostEqual(
            by_alpha[4.0]["station_estimate_triple_coverage_non_service"], 24.91, places=1)
        # Power cannot buy the radius back: holding an assumed
        # 1,000 km target needs about 63x the spreading-only power
        # at 2 dB/100 km and about 501x at 3 dB/100 km.
        self.assertAlmostEqual(
            by_alpha[2.0]["power_multiplier_to_hold_target_radius"], 63.1, places=0)
        self.assertAlmostEqual(
            by_alpha[3.0]["power_multiplier_to_hold_target_radius"], 501.2, places=0)
        with self.assertRaises(ValueError):
            eloran_groundwave_attenuation_sensitivity(
                attenuation_db_per_100km_values=(-1.0,))
        with self.assertRaises(ValueError):
            eloran_groundwave_attenuation_sensitivity(assumed_margin_db=0.0)


    def test_bandwidth_sets_thermal_timing_floor(self):
        result = positioning_bandwidth_sensitivity()
        by_bw = {row["assumed_bandwidth_mhz"]: row
                 for row in result["floor_by_bandwidth"]}
        # Wideband floors are metres; narrowband low-SNR floors are
        # hundreds of metres: thermal noise binds only the latter.
        self.assertAlmostEqual(by_bw[20.0]["crlb_range_sigma_m_snr0db"], 5.84, places=1)
        self.assertAlmostEqual(by_bw[100.0]["crlb_range_sigma_m_snr0db"], 1.17, places=1)
        self.assertAlmostEqual(by_bw[1.4]["crlb_range_sigma_m_snr-10db"], 263.99, places=0)
        self.assertAlmostEqual(by_bw[1.4]["crlb_range_sigma_m_snr0db"], 83.48, places=0)
        sigmas = [row["crlb_range_sigma_m_snr0db"]
                  for row in result["floor_by_bandwidth"]]
        self.assertEqual(sigmas, sorted(sigmas, reverse=True))
        # Echoes closer than c/B in path length cannot be separated.
        self.assertAlmostEqual(by_bw[1.4]["echo_separation_scale_m"], 214.14, places=0)
        self.assertAlmostEqual(by_bw[20.0]["echo_separation_scale_m"], 14.99, places=1)
        # Inverted: a 10 m floor needs ~11.7 MHz at assumed 0 dB;
        # a 3 m floor ~39 MHz.
        by_target = {row["range_floor_target_m"]: row
                     for row in result["required_bandwidth"]}
        self.assertAlmostEqual(
            by_target[10.0]["required_bandwidth_mhz_snr0db"], 11.69, places=1)
        self.assertAlmostEqual(
            by_target[3.0]["required_bandwidth_mhz_snr0db"], 38.96, places=1)
        self.assertAlmostEqual(
            by_target[30.0]["required_bandwidth_mhz_snr10db"], 1.23, places=1)
        with self.assertRaises(ValueError):
            positioning_bandwidth_sensitivity(bandwidths_mhz=(0.0,))
        with self.assertRaises(ValueError):
            positioning_bandwidth_sensitivity(range_targets_m=(0.0,))



    def test_signal_margin_shrinks_jamming_denial_radius(self):
        result = jamming_denial_radius_sensitivity()
        by_margin = {row["assumed_signal_margin_db"]: row
                     for row in result["denial_radius_by_margin"]}
        # Assumed 10 km reference radius: +40 dB of desired-signal
        # margin cuts denial to ~100 m at exponent 2 (~464 m at 3,
        # ~1 km at 4); +60 dB cuts it to ~10 m at exponent 2.
        self.assertAlmostEqual(by_margin[0.0]["denial_radius_m_exponent2"], 10000.0, places=0)
        self.assertAlmostEqual(by_margin[40.0]["denial_radius_m_exponent2"], 100.0, places=0)
        self.assertAlmostEqual(by_margin[40.0]["denial_radius_m_exponent3"], 464.16, places=0)
        self.assertAlmostEqual(by_margin[40.0]["denial_radius_m_exponent4"], 1000.0, places=0)
        self.assertAlmostEqual(by_margin[60.0]["denial_radius_m_exponent2"], 10.0, places=0)
        radii = [row["denial_radius_m_exponent2"]
                 for row in result["denial_radius_by_margin"]]
        self.assertEqual(radii, sorted(radii, reverse=True))
        # Denied area collapses with the square of the radius, and
        # restoring the radius costs 10**(M/10) jammer power.
        self.assertAlmostEqual(by_margin[0.0]["denied_area_km2_exponent2"], 314.16, places=1)
        self.assertAlmostEqual(by_margin[40.0]["denied_area_km2_exponent2"], 0.0314, places=3)
        self.assertAlmostEqual(
            by_margin[40.0]["jammer_power_multiplier_to_restore_radius"], 10000.0, places=0)
        # Inverted (assumed 1 W reference, exponent 2): denying
        # 1 km takes 0.01 W against the weak reference, ~100 W
        # against +40 dB and ~10 kW against +60 dB.
        by_target = {row["target_denial_radius_m"]: row
                     for row in result["required_jammer_power"]}
        self.assertAlmostEqual(
            by_target[1000.0]["required_jammer_power_w_margin0db"], 0.01, places=2)
        self.assertAlmostEqual(
            by_target[1000.0]["required_jammer_power_w_margin40db"], 100.0, places=0)
        self.assertAlmostEqual(
            by_target[1000.0]["required_jammer_power_w_margin60db"], 10000.0, places=0)
        with self.assertRaises(ValueError):
            jamming_denial_radius_sensitivity(signal_margin_db_values=(-1.0,))
        with self.assertRaises(ValueError):
            jamming_denial_radius_sensitivity(path_loss_exponents=(0.0,))

    def test_two_way_transfer_asymmetry_lands_half_in_clock(self):
        result = two_way_time_transfer_asymmetry_sensitivity()
        by_len = {r["assumed_fiber_asymmetry_m"]: r for r in result["fiber_asymmetry"]}
        # Assumed n=1.47: 10 m of fiber asymmetry = ~49.0 ns delay
        # difference, half = ~24.5 ns clock error = 7.35 m range;
        # 100 m = 73.5 m, dwarfing a 30 m budget.
        self.assertAlmostEqual(by_len[10.0]["clock_error_ns"], 24.52, places=1)
        self.assertAlmostEqual(by_len[10.0]["range_equivalent_m"], 7.35, places=1)
        self.assertAlmostEqual(by_len[100.0]["range_equivalent_m"], 73.5, places=0)
        self.assertAlmostEqual(by_len[0.0]["range_equivalent_m"], 0.0, places=2)
        by_equip = {r["assumed_equipment_asymmetry_ns"]: r
                    for r in result["equipment_asymmetry"]}
        # 200 ns of uncalibrated equipment asymmetry = 100 ns clock
        # error = ~30 m; 20 ns = ~3 m.
        self.assertAlmostEqual(by_equip[200.0]["range_equivalent_m"], 29.98, places=0)
        self.assertAlmostEqual(by_equip[20.0]["range_equivalent_m"], 3.0, places=1)
        by_budget = {r["range_budget_m"]: r for r in result["asymmetry_budgets"]}
        # A 10 m budget tolerates only ~13.6 m of fiber asymmetry
        # (or ~66.7 ns of equipment asymmetry); 3 m only ~4.1 m.
        self.assertAlmostEqual(by_budget[10.0]["max_fiber_asymmetry_m"], 13.61, places=1)
        self.assertAlmostEqual(by_budget[10.0]["max_equipment_asymmetry_ns"], 66.71, places=0)
        self.assertAlmostEqual(by_budget[3.0]["max_fiber_asymmetry_m"], 4.08, places=1)
        thermal = {(r["assumed_route_km"], r["assumed_differential_temperature_k"]): r
                   for r in result["separate_fiber_thermal"]}
        # Assumed 40 ps/km/K on separate fibers: 1,000 km x 10 K
        # differential = 400 ns asymmetry = ~60 m range equivalent.
        self.assertAlmostEqual(thermal[(1000.0, 10.0)]["range_equivalent_m"], 59.96, places=0)
        self.assertAlmostEqual(thermal[(100.0, 1.0)]["range_equivalent_m"], 0.6, places=1)
        with self.assertRaises(ValueError):
            two_way_time_transfer_asymmetry_sensitivity(assumed_refractive_index=0.5)
        with self.assertRaises(ValueError):
            two_way_time_transfer_asymmetry_sensitivity(fiber_asymmetry_m_values=(-1.0,))


    def test_near_far_spread_eats_receiver_dynamic_range(self):
        result = receiver_dynamic_range_sensitivity()
        by_ratio = {r["assumed_far_near_distance_ratio"]: r
                    for r in result["power_spread_by_distance_ratio"]}
        # Assumed equal transmit power: far/near = 100 at exponent 3.5
        # is 70 dB of received-power spread (~12 converter bits);
        # exponent 2 gives 40 dB, exponent 4 gives 80 dB.
        self.assertAlmostEqual(by_ratio[100.0]["spread_db_exponent_3.5"], 70.0, places=1)
        self.assertAlmostEqual(by_ratio[100.0]["spread_db_exponent_2.0"], 40.0, places=1)
        self.assertAlmostEqual(by_ratio[100.0]["spread_db_exponent_4.0"], 80.0, places=1)
        self.assertEqual(by_ratio[100.0]["converter_bits_exponent_3.5"], 12)
        self.assertAlmostEqual(by_ratio[1000.0]["spread_db_exponent_3.5"], 105.0, places=1)
        by_budget = {r["dynamic_range_budget_db"]: r
                     for r in result["max_ratio_by_dynamic_range_budget"]}
        # A 60 dB receiver budget spans a distance ratio of 1,000 in
        # free space but only ~52 at exponent 3.5 and ~32 at 4.
        self.assertAlmostEqual(by_budget[60.0]["max_distance_ratio_exponent_2.0"], 1000.0, places=0)
        self.assertAlmostEqual(by_budget[60.0]["max_distance_ratio_exponent_3.5"], 51.79, places=1)
        self.assertAlmostEqual(by_budget[60.0]["max_distance_ratio_exponent_4.0"], 31.62, places=1)
        by_supp = {r["assumed_suppression_db"]: r
                   for r in result["residual_interference_by_suppression"]}
        # Assumed 70 dB near-far with only 40 dB of code/time
        # suppression leaves interference 30 dB above the far signal.
        self.assertAlmostEqual(
            by_supp[40.0]["residual_interference_above_far_signal_db"], 30.0, places=1)
        self.assertAlmostEqual(
            by_supp[60.0]["residual_interference_above_far_signal_db"], 10.0, places=1)
        with self.assertRaises(ValueError):
            receiver_dynamic_range_sensitivity(distance_ratios=(0.5,))
        with self.assertRaises(ValueError):
            receiver_dynamic_range_sensitivity(path_loss_exponents=(0.0,))


    def test_building_penetration_collapses_outdoor_transmitter_count(self):
        result = indoor_penetration_sensitivity()
        by_loss = {r["assumed_penetration_loss_db"]: r
                   for r in result["by_penetration_loss"]}
        # No loss: assumed outdoor mean of 10 usable transmitters gives
        # ~99% chance of at least the four-transmitter 2D minimum
        # (Poisson count at uniform density).
        self.assertAlmostEqual(
            by_loss[0.0]["prob_at_least_four_usable_exponent_3.5"], 0.9897, places=3)
        # Assumed 20 dB penetration at exponent 3.5 shrinks the usable
        # radius to ~27% (268 m of an assumed 1 km) and the area to
        # ~7.2%, so the mean usable count falls to ~0.72 and the chance
        # of keeping four collapses below 1%.
        self.assertAlmostEqual(by_loss[20.0]["radius_factor_exponent_3.5"], 0.2683, places=3)
        self.assertAlmostEqual(by_loss[20.0]["usable_radius_m_exponent_3.5"], 268.3, places=0)
        self.assertAlmostEqual(
            by_loss[20.0]["mean_usable_transmitters_exponent_3.5"], 0.720, places=2)
        self.assertLess(by_loss[20.0]["prob_at_least_four_usable_exponent_3.5"], 0.01)
        # Even an assumed 10 dB leaves only ~28% chance of four.
        self.assertAlmostEqual(
            by_loss[10.0]["prob_at_least_four_usable_exponent_3.5"], 0.2815, places=2)
        # Buying the loss back costs 100x power at 20 dB, or 100x the
        # averaging time at fixed power (assumed 0.1 s fix -> 10 s).
        self.assertAlmostEqual(by_loss[20.0]["compensation_power_factor"], 100.0, places=0)
        self.assertAlmostEqual(
            by_loss[20.0]["integration_time_s_at_fixed_power"], 10.0, places=1)
        self.assertAlmostEqual(by_loss[30.0]["compensation_power_factor"], 1000.0, places=0)
        with self.assertRaises(ValueError):
            indoor_penetration_sensitivity(penetration_loss_db_values=(-5.0,))
        with self.assertRaises(ValueError):
            indoor_penetration_sensitivity(assumed_outdoor_mean_usable_transmitters=0.0)


    def test_timestamp_granularity_sets_range_floor(self):
        result = timestamp_quantization_sensitivity()
        by_step = {r["assumed_quantization_step_ns"]: r
                   for r in result["by_quantization_step"]}
        # Assumed 1 us timestamp step: uniform quantization sigma
        # q/sqrt(12) is ~86.5 m of one-way range sigma, peak ~149.9 m,
        # before any radio noise; two-way differencing gives ~61.2 m.
        self.assertAlmostEqual(by_step[1000.0]["one_way_range_sigma_m"], 86.543, places=2)
        self.assertAlmostEqual(by_step[1000.0]["one_way_range_peak_m"], 149.90, places=1)
        self.assertAlmostEqual(by_step[1000.0]["two_way_range_sigma_m"], 61.195, places=2)
        # Assumed 100 ns step already spends ~8.65 m sigma one-way;
        # 10 ns is sub-metre (~0.87 m).
        self.assertAlmostEqual(by_step[100.0]["one_way_range_sigma_m"], 8.654, places=2)
        self.assertAlmostEqual(by_step[10.0]["one_way_range_sigma_m"], 0.865, places=2)
        # Averaging 100 readings helps only under independent phases:
        # ~8.65 m from the 1 us step, still not a 3 m allocation.
        self.assertAlmostEqual(
            by_step[1000.0]["one_way_sigma_m_averaged_100_independent"], 8.654, places=2)
        by_alloc = {r["sigma_allocation_m"]: r
                    for r in result["step_budget_by_allocation"]}
        # A 3 m sigma allocation allows at most ~34.7 ns one-way
        # (~49.0 ns two-way); even 10 m allows only ~115.5 ns.
        self.assertAlmostEqual(by_alloc[3.0]["max_one_way_step_ns"], 34.66, places=1)
        self.assertAlmostEqual(by_alloc[3.0]["max_two_way_step_ns"], 49.02, places=1)
        self.assertAlmostEqual(by_alloc[10.0]["max_one_way_step_ns"], 115.55, places=1)
        with self.assertRaises(ValueError):
            timestamp_quantization_sensitivity(quantization_steps_ns=(0.0,))
        with self.assertRaises(ValueError):
            timestamp_quantization_sensitivity(assumed_averaging_counts=(0,))


    def test_air_refractivity_scales_with_range_and_weather(self):
        result = air_refractivity_sensitivity()
        by_range = {r["assumed_range_km"]: r for r in result["by_range"]}
        # Assumed N=300 ppm: vacuum-c ranges are ~0.3 m/km too long,
        # so 10 km carries ~3 m and 1,000 km ~300 m uncorrected.
        self.assertAlmostEqual(by_range[1.0]["uncorrected_bias_m"], 0.3, places=3)
        self.assertAlmostEqual(by_range[10.0]["uncorrected_bias_m"], 3.0, places=3)
        self.assertAlmostEqual(by_range[1000.0]["uncorrected_bias_m"], 300.0, places=2)
        # After a standard correction, an assumed residual of 30 ppm
        # still leaves ~3 m at 100 km and ~30 m at 1,000 km.
        self.assertAlmostEqual(
            by_range[100.0]["residual_bias_m_delta_30_ppm"], 3.0, places=3)
        self.assertAlmostEqual(
            by_range[1000.0]["residual_bias_m_delta_30_ppm"], 30.0, places=2)
        by_budget = {r["range_budget_m"]: r
                     for r in result["max_range_by_budget"]}
        # A 3 m budget is spent by ~10 km uncorrected, or by ~300 km
        # at an assumed 10 ppm residual.
        self.assertAlmostEqual(by_budget[3.0]["max_range_km_uncorrected"], 10.0, places=2)
        self.assertAlmostEqual(
            by_budget[3.0]["max_range_km_delta_10_ppm"], 300.0, places=2)
        weather = result["weather_sensitivity"]
        # Dry term at assumed 1013 hPa / 288 K is ~272.9 ppm;
        # +10 K lowers it by ~9.5 ppm, +10 hPa raises it by ~2.7 ppm.
        self.assertAlmostEqual(weather["dry_refractivity_ppm"], 272.93, places=1)
        self.assertAlmostEqual(weather["delta_ppm_for_plus_10_k"], -9.48, places=1)
        self.assertAlmostEqual(weather["delta_ppm_for_plus_10_hpa"], 2.69, places=1)
        with self.assertRaises(ValueError):
            air_refractivity_sensitivity(assumed_ranges_km=(0.0,))
        with self.assertRaises(ValueError):
            air_refractivity_sensitivity(assumed_temperature_k=0.0)


    def test_earth_rotation_sagnac_scales_with_range_and_latitude(self):
        result = earth_rotation_sagnac_sensitivity()
        # Assumed latitude -15 deg: surface speed ~449.25 m/s, so the
        # maximum (east-west) term is ~1.5 mm/km -- millimetres on
        # dense-mobile ranges, ~1.50 m (5.0 ns) at 1,000 km.
        self.assertAlmostEqual(
            result["surface_rotation_speed_m_s"], 449.25, places=1)
        by_range = {r["assumed_range_km"]: r for r in result["by_range"]}
        self.assertAlmostEqual(
            by_range[3.0]["max_sagnac_range_term_m"], 0.0045, places=4)
        self.assertAlmostEqual(
            by_range[100.0]["max_sagnac_range_term_m"], 0.1499, places=3)
        self.assertAlmostEqual(
            by_range[1000.0]["max_sagnac_range_term_m"], 1.4985, places=3)
        self.assertAlmostEqual(
            by_range[1000.0]["time_equivalent_ns"], 4.999, places=2)
        # Opposite-direction paths carry opposite signs: differential
        # at 1,000 km each reaches twice the single-path term.
        self.assertAlmostEqual(
            result["opposite_direction_differential_at_1000_km_m"],
            2.997, places=2)
        by_lat = {r["assumed_latitude_deg"]: r
                  for r in result["by_latitude"]}
        # Equator is the maximum; assumed -33 deg is ~16% smaller.
        self.assertAlmostEqual(
            by_lat[0.0]["surface_rotation_speed_m_s"], 465.10, places=1)
        self.assertAlmostEqual(
            by_lat[-33.0]["max_term_at_1000_km_m"], 1.301, places=2)
        by_budget = {r["range_budget_m"]: r
                     for r in result["max_range_by_budget"]}
        # A 0.1 m budget is spent by ~66.7 km east-west uncorrected;
        # 1 m allows ~667 km.
        self.assertAlmostEqual(
            by_budget[0.1]["max_range_km_uncorrected_east_west"],
            66.73, places=1)
        self.assertAlmostEqual(
            by_budget[1.0]["max_range_km_uncorrected_east_west"],
            667.31, places=0)
        with self.assertRaises(ValueError):
            earth_rotation_sagnac_sensitivity(assumed_latitude_deg=91.0)
        with self.assertRaises(ValueError):
            earth_rotation_sagnac_sensitivity(assumed_ranges_km=(0.0,))


    def test_earth_curvature_arc_chord_and_tangent_drop(self):
        result = earth_curvature_sensitivity()
        by_distance = {r["assumed_surface_distance_km"]: r
                       for r in result["by_surface_distance"]}
        # Arc minus chord grows with distance cubed: ~1 mm at an
        # assumed 10 km, ~1.03 m at 100 km, ~1,026 m at 1,000 km.
        self.assertAlmostEqual(
            by_distance[10.0]["arc_minus_chord_m"], 0.0010, places=3)
        self.assertAlmostEqual(
            by_distance[100.0]["arc_minus_chord_m"], 1.0265, places=3)
        self.assertAlmostEqual(
            by_distance[1000.0]["arc_minus_chord_m"], 1026.22, places=1)
        # Tangent-plane drop grows with distance squared: ~7.85 m
        # already at an assumed 10 km, ~784.79 m at 100 km.
        self.assertAlmostEqual(
            by_distance[10.0]["tangent_plane_drop_m"], 7.85, places=1)
        self.assertAlmostEqual(
            by_distance[100.0]["tangent_plane_drop_m"], 784.79, places=1)
        self.assertAlmostEqual(
            by_distance[1000.0]["depression_angle_deg"], 4.4966, places=3)
        by_budget = {r["range_budget_m"]: r
                     for r in result["max_distance_by_budget"]}
        # A 1 m budget allows ~99 km of arc/chord confusion but only
        # ~3.57 km of flat tangent-plane height error.
        self.assertAlmostEqual(
            by_budget[1.0]["max_surface_distance_km_arc_chord"],
            99.13, places=1)
        self.assertAlmostEqual(
            by_budget[1.0]["max_surface_distance_km_tangent_drop"],
            3.57, places=1)
        self.assertAlmostEqual(
            by_budget[0.1]["max_surface_distance_km_arc_chord"],
            46.01, places=1)
        with self.assertRaises(ValueError):
            earth_curvature_sensitivity(assumed_surface_distances_km=(0.0,))
        with self.assertRaises(ValueError):
            earth_curvature_sensitivity(assumed_earth_radius_km=0.0)


    def test_fresnel_clearance_required_tower_height(self):
        result = fresnel_clearance_sensitivity()
        rows = {(r["assumed_frequency_mhz"], r["assumed_distance_km"]): r
                for r in result["by_frequency_and_distance"]}
        # Midpoint first-Fresnel radius 0.5*sqrt(lambda*D): ~28.86 m
        # at an assumed 900 MHz / 10 km, ~14.63 m at 3,500 MHz / 10 km.
        self.assertAlmostEqual(
            rows[(900.0, 10.0)]["first_fresnel_radius_midpoint_m"],
            28.86, places=1)
        self.assertAlmostEqual(
            rows[(3500.0, 10.0)]["first_fresnel_radius_midpoint_m"],
            14.63, places=1)
        # Radius grows with sqrt(distance): quadrupling distance
        # only doubles it.
        self.assertAlmostEqual(
            rows[(900.0, 20.0)]["first_fresnel_radius_midpoint_m"]
            / rows[(900.0, 10.0)]["first_fresnel_radius_midpoint_m"],
            2 ** 0.5, places=2)
        # 60% clearance + Earth bulge over flat ground, receiver at
        # 1.5 m: ~36.08 m tower at 900 MHz/10 km, ~59.25 m at
        # 900 MHz/20 km, ~19.00 m at 3,500 MHz/10 km.
        self.assertAlmostEqual(
            rows[(900.0, 10.0)]["required_tower_height_m"], 36.08, places=1)
        self.assertAlmostEqual(
            rows[(900.0, 20.0)]["required_tower_height_m"], 59.25, places=1)
        self.assertAlmostEqual(
            rows[(3500.0, 10.0)]["required_tower_height_m"], 19.00, places=1)
        # Every metre of midpoint obstacle costs two metres of tower.
        with_obstacle = fresnel_clearance_sensitivity(
            assumed_obstacle_height_m=10.0)
        rows_obs = {(r["assumed_frequency_mhz"], r["assumed_distance_km"]): r
                    for r in with_obstacle["by_frequency_and_distance"]}
        self.assertAlmostEqual(
            rows_obs[(900.0, 10.0)]["required_tower_height_m"]
            - rows[(900.0, 10.0)]["required_tower_height_m"],
            20.0, places=1)
        with self.assertRaises(ValueError):
            fresnel_clearance_sensitivity(assumed_frequencies_mhz=(0.0,))
        with self.assertRaises(ValueError):
            fresnel_clearance_sensitivity(assumed_clearance_fraction=0.0)
        with self.assertRaises(ValueError):
            fresnel_clearance_sensitivity(assumed_distances_km=(-1.0,))


    def test_motion_integration_span_and_doppler(self):
        result = motion_integration_sensitivity()
        rows = {(r["assumed_speed_kmh"], r["assumed_integration_time_s"]): r
                for r in result["by_speed_and_integration_time"]}
        # Span is v*T: ~27.78 m at an assumed 100 km/h / 1 s,
        # ~277.78 m at 10 s; end-timestamping offsets by half.
        self.assertAlmostEqual(
            rows[(100.0, 1.0)]["travel_span_during_integration_m"],
            27.78, places=1)
        self.assertAlmostEqual(
            rows[(100.0, 10.0)]["travel_span_during_integration_m"],
            277.78, places=1)
        self.assertAlmostEqual(
            rows[(100.0, 1.0)]["midpoint_offset_if_timestamped_at_end_m"],
            13.89, places=1)
        # A 3 m smear budget caps integration at ~2.16 s walking
        # (assumed 5 km/h) but only ~0.108 s at 100 km/h.
        caps = {(r["assumed_speed_kmh"], r["assumed_smear_budget_m"]): r
                for r in result["max_integration_time_by_budget"]}
        self.assertAlmostEqual(
            caps[(5.0, 3.0)]["max_integration_time_s"], 2.16, places=2)
        self.assertAlmostEqual(
            caps[(100.0, 3.0)]["max_integration_time_s"], 0.108, places=3)
        # Doppler f*v/c: ~83.39 Hz at an assumed 900 MHz / 100 km/h
        # (~8.34 uncompensated cycles in 0.1 s), ~0.0093 Hz at an
        # assumed 0.1 MHz.
        doppler = {(r["assumed_frequency_mhz"], r["assumed_speed_kmh"]): r
                   for r in result["doppler_by_frequency_and_speed"]}
        self.assertAlmostEqual(
            doppler[(900.0, 100.0)]["max_doppler_shift_hz"], 83.39, places=1)
        self.assertAlmostEqual(
            doppler[(900.0, 100.0)]["uncompensated_cycles_in_0_1s"],
            8.34, places=1)
        self.assertAlmostEqual(
            doppler[(0.1, 100.0)]["max_doppler_shift_hz"], 0.0093, places=4)
        with self.assertRaises(ValueError):
            motion_integration_sensitivity(assumed_speeds_kmh=(-1.0,))
        with self.assertRaises(ValueError):
            motion_integration_sensitivity(assumed_integration_times_s=(0.0,))
        with self.assertRaises(ValueError):
            motion_integration_sensitivity(assumed_smear_budgets_m=(0.0,))


    def test_assistance_coordinate_precision_steps_and_float32(self):
        result = assistance_coordinate_precision_sensitivity()
        # Assumed spherical Earth, R = 6,371 km: ~111,195 m per
        # degree of latitude.
        self.assertAlmostEqual(
            result["metres_per_degree_latitude"], 111194.93, places=1)
        rows = {r["assumed_decimal_places"]: r
                for r in result["by_decimal_places"]}
        # 4 places quantize latitude in ~11.12 m steps (worst
        # rounding ~5.56 m); 5 places ~1.11 m; 6 places ~0.11 m.
        self.assertAlmostEqual(rows[4]["latitude_step_m"], 11.12, places=2)
        self.assertAlmostEqual(
            rows[4]["latitude_worst_rounding_m"], 5.56, places=2)
        self.assertAlmostEqual(rows[5]["latitude_step_m"], 1.11, places=2)
        self.assertAlmostEqual(rows[6]["latitude_step_m"], 0.11, places=2)
        # Longitude steps shrink with cos(latitude): at an assumed
        # -15 degrees the 5-place step is ~1.07 m, below latitude.
        self.assertAlmostEqual(
            rows[5]["longitude_step_at_-15_deg_m"], 1.07, places=2)
        self.assertLess(rows[5]["longitude_step_at_-15_deg_m"],
                        rows[5]["latitude_step_m"])
        # Step budgets: 1 m needs 6 places, 0.1 m needs 7.
        budgets = {r["assumed_step_budget_m"]: r
                   for r in result["min_decimal_places_by_budget"]}
        self.assertEqual(budgets[1.0]["min_decimal_places_latitude"], 6)
        self.assertEqual(budgets[0.1]["min_decimal_places_latitude"], 7)
        # Binary32 spacing: exactly 0.5 m at Earth-centred magnitude
        # (~6,371,000 m), about 0.001 m for a 10,000 m local offset.
        spacing = {r["assumed_coordinate_magnitude_m"]: r
                   for r in result["float32_spacing_by_magnitude"]}
        self.assertEqual(spacing[6_371_000.0]["float32_spacing_m"], 0.5)
        self.assertAlmostEqual(
            spacing[10_000.0]["float32_spacing_m"], 0.0009765625)
        # Signed 32-bit millimetres span about +/-2,147 km.
        self.assertAlmostEqual(
            result["int32_millimetre_half_range_km"], 2147.48, places=2)
        with self.assertRaises(ValueError):
            assistance_coordinate_precision_sensitivity(
                assumed_decimal_places=(-1,))
        with self.assertRaises(ValueError):
            assistance_coordinate_precision_sensitivity(
                assumed_latitudes_deg=(-91.0,))
        with self.assertRaises(ValueError):
            assistance_coordinate_precision_sensitivity(
                assumed_step_budgets_m=(0.0,))

    def test_signal_repetition_ambiguity_ranges_and_coarse_time(self):
        result = signal_repetition_ambiguity_sensitivity()
        rows = {r["assumed_repetition_period_ms"]: r
                for r in result["by_repetition_period"]}
        # c*T: 0.1 ms repeats every ~29.98 km, 1 ms every ~299.79 km,
        # 10 ms every ~2,997.92 km; a wrong cycle jumps the whole span.
        self.assertAlmostEqual(rows[0.1]["unambiguous_range_km"], 29.98, places=2)
        self.assertAlmostEqual(rows[1.0]["unambiguous_range_km"], 299.79, places=2)
        self.assertAlmostEqual(rows[10.0]["unambiguous_range_km"], 2997.92, places=2)
        self.assertEqual(rows[1.0]["wrong_cycle_jump_km"],
                         rows[1.0]["unambiguous_range_km"])
        # Correct cycle needs coarse time better than half a period:
        # under 0.05 ms at 0.1 ms, under 0.5 ms at 1 ms.
        self.assertAlmostEqual(rows[0.1]["coarse_time_needed_ms"], 0.05)
        self.assertAlmostEqual(rows[1.0]["coarse_time_needed_ms"], 0.5)
        # No-wrap period: ~3.336 ms for an assumed 1,000 km range or
        # baseline, ~0.334 ms for 100 km.
        ranges = {r["assumed_max_range_km"]: r
                  for r in result["min_period_by_max_range"]}
        self.assertAlmostEqual(ranges[1000.0]["min_period_ms_no_wrap"], 3.336, places=3)
        baselines = {r["assumed_baseline_km"]: r
                     for r in result["min_period_by_baseline"]}
        self.assertAlmostEqual(baselines[100.0]["min_period_ms_no_wrap"], 0.334, places=3)
        self.assertAlmostEqual(baselines[1000.0]["max_time_difference_ms"], 3.336, places=3)
        with self.assertRaises(ValueError):
            signal_repetition_ambiguity_sensitivity(
                assumed_repetition_periods_ms=(0.0,))
        with self.assertRaises(ValueError):
            signal_repetition_ambiguity_sensitivity(
                assumed_max_ranges_km=(-1.0,))
        with self.assertRaises(ValueError):
            signal_repetition_ambiguity_sensitivity(
                assumed_baselines_km=(0.0,))


    def test_channel_sharing_guard_time_caps_update_rate(self):
        result = channel_sharing_sensitivity()
        rows = {r["assumed_max_range_km"]: r for r in result["by_max_range"]}
        # Guard = max_range/c: ~0.0033 ms at 1 km, ~3.336 ms at
        # 1,000 km; with an assumed 1 ms signal and ten transmitters
        # the cycle grows from ~10.03 ms to ~43.36 ms.
        self.assertAlmostEqual(rows[1.0]["guard_ms"], 0.003336, places=6)
        self.assertAlmostEqual(rows[1000.0]["guard_ms"], 3.335641, places=6)
        self.assertAlmostEqual(rows[1.0]["guard_share_of_slot_percent"],
                               0.33, places=2)
        self.assertAlmostEqual(rows[1000.0]["guard_share_of_slot_percent"],
                               76.94, places=2)
        self.assertAlmostEqual(rows[1.0]["cycle_ms"], 10.0334, places=3)
        self.assertAlmostEqual(rows[1000.0]["max_update_rate_hz"],
                               23.065, places=3)
        # More transmitters divide the rate and stretch the skew:
        # 40 at 1,000 km cycle in ~173.43 ms (~5.77 Hz) and an
        # assumed 100 km/h user moves ~4.82 m across one fix.
        counts = {r["assumed_transmitter_count"]: r
                  for r in result["by_transmitter_count"]}
        self.assertAlmostEqual(counts[4]["max_update_rate_hz"], 57.662,
                               places=3)
        self.assertAlmostEqual(counts[40]["cycle_ms"], 173.4256, places=3)
        self.assertAlmostEqual(
            counts[40]["measurement_skew_m_at_100_kmh"], 4.8174, places=3)
        self.assertAlmostEqual(
            counts[10]["measurement_skew_m_at_100_kmh"], 1.2043, places=3)
        # A long signal dominates its own slot: an assumed 100 ms
        # signal at 100 km and ten transmitters allows ~1 fix/s.
        signals = {r["assumed_signal_duration_ms"]: r
                   for r in result["by_signal_duration"]}
        self.assertAlmostEqual(signals[100.0]["max_update_rate_hz"],
                               0.997, places=3)
        self.assertAlmostEqual(signals[0.1]["max_update_rate_hz"],
                               230.646, places=3)
        # At 1,000 km a 100 Hz target admits at most two
        # time-shared transmitters -- below the pseudorange minimum.
        targets = {r["assumed_update_rate_target_hz"]: r
                   for r in result["max_transmitters_by_update_target"]}
        self.assertEqual(targets[10.0]["max_time_shared_transmitters"], 23)
        self.assertEqual(targets[100.0]["max_time_shared_transmitters"], 2)
        with self.assertRaises(ValueError):
            channel_sharing_sensitivity(assumed_signal_duration_ms=0.0)
        with self.assertRaises(ValueError):
            channel_sharing_sensitivity(assumed_max_ranges_km=(0.0,))
        with self.assertRaises(ValueError):
            channel_sharing_sensitivity(assumed_transmitter_counts=(0,))
        with self.assertRaises(ValueError):
            channel_sharing_sensitivity(assumed_update_rate_targets_hz=(-1.0,))


    def test_time_scale_leap_second_bookkeeping_dwarfs_budgets(self):
        result = time_scale_leap_second_sensitivity()
        # One missed leap second is a full second of disagreement:
        # ~299,792 km of one-way pseudorange; an assumed 18 missed
        # is ~5.40 million km.
        missed = {r["assumed_missed_leap_seconds"]: r
                  for r in result["by_missed_leap_seconds"]}
        self.assertAlmostEqual(
            missed[1]["one_way_pseudorange_error_km"],
            299792.458, places=3)
        self.assertAlmostEqual(
            missed[18]["one_way_pseudorange_error_km"],
            5396264.244, places=3)
        # Smearing 1 s over an assumed 24 h is ~11.57 ppm of rate
        # error, and mismatched smear/step policies disagree by up
        # to ~0.5 s (~149,896 km) whatever the duration.
        smear = {r["assumed_smear_duration_hours"]: r
                 for r in result["by_smear_duration"]}
        self.assertAlmostEqual(smear[24.0]["rate_error_ppm"],
                               11.5741, places=4)
        self.assertAlmostEqual(smear[1.0]["rate_error_ppm"],
                               277.7778, places=4)
        self.assertAlmostEqual(
            smear[168.0]["max_disagreement_pseudorange_km"],
            149896.229, places=3)
        # A repeated labelled second is up to 1 s of timestamp
        # ambiguity: ~27.78 m of travel at an assumed 100 km/h.
        speeds = {r["assumed_speed_kmh"]: r
                  for r in result["by_speed"]}
        self.assertAlmostEqual(
            speeds[100.0]["travel_in_repeated_second_m"],
            27.7778, places=4)
        self.assertAlmostEqual(
            speeds[5.0]["travel_in_repeated_second_m"],
            1.3889, places=4)
        # A 3 m range budget allows only ~10.01 ns of differential
        # time-scale disagreement, ~1e-8 of one leap second.
        budgets = {r["assumed_range_budget_m"]: r
                   for r in result["by_range_budget"]}
        self.assertAlmostEqual(
            budgets[3.0]["max_differential_offset_ns"],
            10.0069, places=4)
        self.assertAlmostEqual(
            budgets[3.0]["fraction_of_one_leap_second"],
            1.0007e-8, places=12)
        with self.assertRaises(ValueError):
            time_scale_leap_second_sensitivity(
                assumed_missed_leap_seconds=(0,))
        with self.assertRaises(ValueError):
            time_scale_leap_second_sensitivity(
                assumed_smear_durations_hours=(0.0,))
        with self.assertRaises(ValueError):
            time_scale_leap_second_sensitivity(
                assumed_speeds_kmh=(-1.0,))
        with self.assertRaises(ValueError):
            time_scale_leap_second_sensitivity(
                assumed_range_budgets_m=(0.0,))


    def test_datum_epoch_gap_eats_precise_budgets(self):
        result = datum_epoch_crustal_motion_sensitivity()
        gaps = {r["assumed_epoch_gap_years"]: r
                for r in result["by_epoch_gap"]}
        # Assumed 30 mm/year over 25 years = 0.75 m; over 50, 1.5 m.
        self.assertAlmostEqual(
            gaps[25.0]["displacement_m_by_velocity"]["30.0"], 0.75, places=4)
        self.assertAlmostEqual(
            gaps[50.0]["displacement_m_by_velocity"]["30.0"], 1.5, places=4)
        self.assertAlmostEqual(
            gaps[25.0]["displacement_m_by_velocity"]["50.0"], 1.25, places=4)
        # Differential motion distorts geometry: assumed 5 mm/year
        # is 0.125 m relative over 25 years.
        self.assertAlmostEqual(
            gaps[25.0]["differential_displacement_m_by_velocity"]["5.0"],
            0.125, places=4)
        # Propagation residual is uncertainty x horizon: assumed
        # 3 mm/year leaves 0.075 m after 25 years.
        self.assertAlmostEqual(
            gaps[25.0]["propagation_residual_m_by_uncertainty"]["3.0"],
            0.075, places=4)
        budgets = {r["assumed_position_budget_m"]: r
                   for r in result["by_position_budget"]}
        # At assumed 30 mm/year a 0.1 m budget allows ~3.33 years
        # of epoch gap; a 1 m budget ~33.33 years.
        self.assertAlmostEqual(
            budgets[0.1]["max_epoch_gap_years_by_velocity"]["30.0"],
            3.3333, places=4)
        self.assertAlmostEqual(
            budgets[1.0]["max_epoch_gap_years_by_velocity"]["30.0"],
            33.3333, places=4)
        with self.assertRaises(ValueError):
            datum_epoch_crustal_motion_sensitivity(
                assumed_velocities_mm_per_year=(0.0,))
        with self.assertRaises(ValueError):
            datum_epoch_crustal_motion_sensitivity(
                assumed_epoch_gaps_years=(0.0,))
        with self.assertRaises(ValueError):
            datum_epoch_crustal_motion_sensitivity(
                assumed_position_budgets_m=(0.0,))
        with self.assertRaises(ValueError):
            datum_epoch_crustal_motion_sensitivity(
                assumed_differential_velocities_mm_per_year=(-1.0,))
        with self.assertRaises(ValueError):
            datum_epoch_crustal_motion_sensitivity(
                assumed_velocity_uncertainties_mm_per_year=(-1.0,))


    def test_polarization_mismatch_tail_beats_the_mean(self):
        result = polarization_mismatch_sensitivity()
        rows = {r["assumed_misalignment_degrees"]: r
                for r in result["by_misalignment"]}
        # cos^2 law: assumed 45 degrees = half power = 3.01 dB;
        # assumed 60 degrees = quarter power = 6.02 dB and half
        # the free-space range; assumed 85 degrees = 21.19 dB.
        self.assertAlmostEqual(rows[45.0]["power_factor"], 0.5, places=4)
        self.assertAlmostEqual(rows[45.0]["loss_db"], 3.0103, places=4)
        self.assertAlmostEqual(rows[60.0]["loss_db"], 6.0206, places=4)
        self.assertAlmostEqual(
            rows[60.0]["range_factor_by_path_loss_exponent"]["2.0"],
            0.5, places=4)
        self.assertAlmostEqual(rows[85.0]["loss_db"], 21.1941, places=4)
        # Best of two orthogonal antennas caps loss at 3.01 dB
        # (the 45-degree point) and nearly vanishes at 85 degrees.
        self.assertAlmostEqual(
            rows[45.0]["best_of_two_orthogonal_loss_db"], 3.0103, places=4)
        self.assertLess(
            rows[85.0]["best_of_two_orthogonal_loss_db"], 0.04)
        # Uniform orientations: ~20.48% lose more than an assumed
        # 10 dB and ~6.38% more than an assumed 20 dB, although
        # the mean power factor is a benign 0.5.
        thresholds = {r["assumed_loss_threshold_db"]: r
                      for r in result["by_loss_threshold"]}
        self.assertAlmostEqual(
            thresholds[10.0]
            ["fraction_of_uniform_orientations_exceeding"],
            0.2048, places=4)
        self.assertAlmostEqual(
            thresholds[20.0]
            ["fraction_of_uniform_orientations_exceeding"],
            0.0638, places=4)
        self.assertAlmostEqual(
            result["circular_to_linear_loss_db"], 3.0103, places=4)
        self.assertEqual(result["mean_power_factor_uniform_orientation"],
                         0.5)
        self.assertEqual(result["combined_orthogonal_power_factor"], 1.0)
        with self.assertRaises(ValueError):
            polarization_mismatch_sensitivity(
                assumed_misalignment_degrees=(90.0,))
        with self.assertRaises(ValueError):
            polarization_mismatch_sensitivity(
                assumed_misalignment_degrees=(-1.0,))
        with self.assertRaises(ValueError):
            polarization_mismatch_sensitivity(
                assumed_loss_thresholds_db=(0.0,))
        with self.assertRaises(ValueError):
            polarization_mismatch_sensitivity(
                assumed_path_loss_exponents=(0.0,))


    def test_fading_margin_mean_power_is_not_coverage(self):
        result = fading_margin_sensitivity()
        rows = {r["assumed_margin_db"]: r for r in result["by_margin"]}
        # Rayleigh law: mean exactly at threshold (0 dB assumed)
        # is below it ~63.21% of the time; 10 dB assumed ~9.52%;
        # 20 dB ~0.995%; 30 dB ~0.1%.
        self.assertAlmostEqual(
            rows[0.0]["single_link_outage_fraction"], 0.632121, places=6)
        self.assertAlmostEqual(
            rows[10.0]["single_link_outage_fraction"], 0.095163, places=6)
        self.assertAlmostEqual(
            rows[20.0]["single_link_outage_fraction"], 0.00995, places=6)
        self.assertAlmostEqual(
            rows[30.0]["single_link_outage_fraction"], 0.001, places=6)
        # Two independent branches square the outage; needing any
        # 4 of 6 in range beats a single link at the same margin.
        self.assertAlmostEqual(
            rows[10.0]["two_branch_selection_outage_fraction"],
            0.009056, places=6)
        self.assertLess(rows[10.0]["fix_failure_fraction"],
                        rows[10.0]["single_link_outage_fraction"])
        # Margin is bought with range: 20 dB assumed leaves 10%
        # of radius at exponent 2, ~26.83% at 3.5.
        self.assertAlmostEqual(
            rows[20.0]["range_factor_by_path_loss_exponent"]["2.0"],
            0.1, places=4)
        self.assertAlmostEqual(
            rows[20.0]["range_factor_by_path_loss_exponent"]["3.5"],
            0.2683, places=4)
        # Inverted: 99% single-link needs ~19.98 dB, 99.9% ~30 dB
        # (about 10 dB per extra nine); diversity and redundancy
        # cut the 99% margin to ~9.77 dB and ~10.53 dB.
        targets = {r["assumed_outage_target"]: r
                   for r in result["by_outage_target"]}
        self.assertAlmostEqual(
            targets[0.01]["margin_db_single_link"], 19.9782, places=4)
        self.assertAlmostEqual(
            targets[0.001]["margin_db_single_link"], 29.9978, places=4)
        self.assertAlmostEqual(
            targets[0.01]["margin_db_two_branch_selection"],
            9.7732, places=4)
        self.assertAlmostEqual(
            targets[0.01]["margin_db_fix"], 10.5288, places=4)
        with self.assertRaises(ValueError):
            fading_margin_sensitivity(assumed_margins_db=(-1.0,))
        with self.assertRaises(ValueError):
            fading_margin_sensitivity(assumed_outage_targets=(1.0,))
        with self.assertRaises(ValueError):
            fading_margin_sensitivity(assumed_path_loss_exponents=(0.0,))
        with self.assertRaises(ValueError):
            fading_margin_sensitivity(assumed_transmitters_needed=7)


    def test_shadowing_median_map_leaves_half_the_places_out(self):
        result = shadowing_margin_sensitivity()
        rows = {r["assumed_sigma_db"]: r for r in result["by_sigma"]}
        # Edge drawn at the median (0 dB assumed margin) serves
        # only 50% of locations, whatever sigma is assumed.
        for row in rows.values():
            self.assertAlmostEqual(
                row["unserved_location_fraction_by_margin_db"]["0.0"],
                0.5, places=6)
        # Same assumed 10 dB margin, different promise per
        # stratum: ~0.62% unserved at sigma 4 dB, ~10.56% at
        # 8 dB, ~15.87% at 10 dB.
        self.assertAlmostEqual(
            rows[4.0]["unserved_location_fraction_by_margin_db"]["10.0"],
            0.00621, places=5)
        self.assertAlmostEqual(
            rows[8.0]["unserved_location_fraction_by_margin_db"]["10.0"],
            0.10565, places=5)
        self.assertAlmostEqual(
            rows[10.0]["unserved_location_fraction_by_margin_db"]["10.0"],
            0.158655, places=6)
        # Margin for location availability is z * sigma: 99%
        # needs ~9.31 dB at sigma 4 dB and ~18.61 dB at 8 dB;
        # 90/95/99.9% at sigma 8 dB are ~10.25/13.16/24.72 dB.
        self.assertAlmostEqual(
            rows[4.0]["margin_db_by_location_availability"]["0.99"],
            9.3054, places=4)
        self.assertAlmostEqual(
            rows[8.0]["margin_db_by_location_availability"]["0.99"],
            18.6108, places=4)
        self.assertAlmostEqual(
            rows[8.0]["margin_db_by_location_availability"]["0.9"],
            10.2524, places=4)
        self.assertAlmostEqual(
            rows[8.0]["margin_db_by_location_availability"]["0.999"],
            24.7219, places=4)
        # Margin is bought with range: worst-sigma 99% margin
        # (sigma 10 dB, ~23.26 dB) leaves ~6.87% of radius at
        # exponent 2 and ~21.6% at 3.5.
        ref = {r["assumed_location_availability"]: r
               for r in result["worst_sigma_range_reference"]}
        self.assertAlmostEqual(ref[0.99]["margin_db"], 23.2635, places=4)
        self.assertAlmostEqual(
            ref[0.99]["range_factor_by_path_loss_exponent"]["2.0"],
            0.0687, places=4)
        self.assertAlmostEqual(
            ref[0.99]["range_factor_by_path_loss_exponent"]["3.5"],
            0.216, places=3)
        with self.assertRaises(ValueError):
            shadowing_margin_sensitivity(assumed_sigmas_db=(0.0,))
        with self.assertRaises(ValueError):
            shadowing_margin_sensitivity(assumed_margins_db=(-1.0,))
        with self.assertRaises(ValueError):
            shadowing_margin_sensitivity(
                assumed_location_availabilities=(1.0,))
        with self.assertRaises(ValueError):
            shadowing_margin_sensitivity(
                assumed_path_loss_exponents=(0.0,))


    def test_carrier_phase_millimetre_noise_unknown_integer(self):
        result = carrier_phase_ambiguity_sensitivity()
        rows = {r["assumed_frequency_mhz"]: r
                for r in result["by_frequency"]}
        # Wavelength is c/f: ~0.3331 m at an assumed 900 MHz,
        # ~2,997.92 m at 0.1 MHz; 10 assumed degrees of phase
        # noise is ~9.25 mm at 900 MHz but ~83.28 m at 0.1 MHz.
        self.assertAlmostEqual(rows[900.0]["wavelength_m"],
                               0.3331, places=4)
        self.assertAlmostEqual(rows[0.1]["wavelength_m"],
                               2997.9246, places=4)
        self.assertAlmostEqual(
            rows[900.0]["phase_range_noise_m_by_assumed_degrees"]
            ["10.0"], 0.009253, places=6)
        self.assertAlmostEqual(
            rows[0.1]["phase_range_noise_m_by_assumed_degrees"]
            ["10.0"], 83.275683, places=6)
        # Rounding the integer from code: reliable only below
        # lambda/6 (~0.0555 m at 900 MHz); success ~99.91% at
        # assumed code sigma 0.05 m, ~90.42% at 0.1 m, ~13.23%
        # at 1 m and ~4.43% at 3 m.
        self.assertAlmostEqual(
            rows[900.0]["max_code_sigma_m_for_3sigma_rounding"],
            0.0555, places=4)
        probs = rows[900.0][
            "rounding_success_probability_by_assumed_code_sigma_m"]
        self.assertAlmostEqual(probs["0.05"], 0.999135, places=6)
        self.assertAlmostEqual(probs["0.1"], 0.90419, places=5)
        self.assertAlmostEqual(probs["1.0"], 0.132277, places=6)
        self.assertAlmostEqual(probs["3.0"], 0.044274, places=6)
        # One slip steps range by exactly one wavelength; a gap
        # loses the integer after ~0.1666 s at assumed velocity
        # uncertainty 1 m/s (900 MHz).
        self.assertAlmostEqual(rows[900.0]["one_cycle_slip_step_m"],
                               0.3331, places=4)
        self.assertAlmostEqual(
            rows[900.0]["max_tracking_gap_s_by_assumed_velocity_"
                        "uncertainty_m_s"]["1.0"], 0.1666, places=4)
        # Two frequencies beat to a longer synthetic wavelength:
        # ~29.98 m at an assumed 10 MHz separation, ~6.00 m at
        # 50 MHz.
        beat = {r["assumed_frequency_difference_mhz"]: r
                for r in result["two_frequency_beat"]}
        self.assertAlmostEqual(beat[10.0]["synthetic_wavelength_m"],
                               29.9792, places=4)
        self.assertAlmostEqual(beat[50.0]["synthetic_wavelength_m"],
                               5.9958, places=4)
        # Assumed slip rate 0.1/hour: ~90.93% chance of at
        # least one slip in 24 h.
        slips = {r["assumed_cycle_slip_rate_per_hour"]: r
                 for r in result["cycle_slips"]}
        self.assertAlmostEqual(
            slips[0.1]["probability_at_least_one_in_24h"],
            0.909282, places=6)
        with self.assertRaises(ValueError):
            carrier_phase_ambiguity_sensitivity(
                assumed_frequencies_mhz=(0.0,))
        with self.assertRaises(ValueError):
            carrier_phase_ambiguity_sensitivity(
                assumed_code_sigmas_m=(0.0,))
        with self.assertRaises(ValueError):
            carrier_phase_ambiguity_sensitivity(
                assumed_frequency_differences_mhz=(0.0,))
        with self.assertRaises(ValueError):
            carrier_phase_ambiguity_sensitivity(
                assumed_cycle_slip_rates_per_hour=(-0.1,))

    def test_hardware_internal_delay_before_the_antenna(self):
        result = hardware_internal_delay_sensitivity()
        cables = {r["assumed_cable_length_m"]: r
                  for r in result["by_cable_length"]}
        # Assumed velocity factor 0.66: each cable metre is
        # ~5.05 ns and ~1.5152 m of equivalent range; an assumed
        # uncalibrated 30 m tower cable is ~151.62 ns / ~45.45 m.
        self.assertAlmostEqual(cables[1.0]["delay_ns"], 5.054,
                               places=3)
        self.assertAlmostEqual(cables[1.0]["equivalent_range_m"],
                               1.5152, places=4)
        self.assertAlmostEqual(cables[30.0]["delay_ns"], 151.62,
                               places=2)
        self.assertAlmostEqual(cables[30.0]["equivalent_range_m"],
                               45.4545, places=4)
        self.assertAlmostEqual(cables[0.1]["equivalent_range_m"],
                               0.1515, places=4)
        # A 1 m allocation tolerates only ~0.66 m of cable-length
        # knowledge error (~3.34 ns); 0.1 m tolerates ~6.6 cm.
        allocations = {r["assumed_range_allocation_m"]: r
                       for r in result["by_range_allocation"]}
        self.assertAlmostEqual(
            allocations[1.0]
            ["max_cable_length_knowledge_error_m"], 0.66, places=4)
        self.assertAlmostEqual(
            allocations[1.0]["max_delay_error_ns"], 3.3356,
            places=4)
        self.assertAlmostEqual(
            allocations[0.1]
            ["max_cable_length_knowledge_error_m"], 0.066, places=4)
        self.assertAlmostEqual(
            allocations[30.0]
            ["max_cable_length_knowledge_error_m"], 19.8, places=4)
        # A maintenance swap changing one unit's delay by an
        # assumed 10 ns steps its pseudorange ~3.00 m; 50 ns is
        # ~14.99 m.
        changes = {r["assumed_delay_change_ns"]: r
                   for r in result["delay_changes"]}
        self.assertAlmostEqual(changes[10.0]["pseudorange_step_m"],
                               2.9979, places=4)
        self.assertAlmostEqual(changes[50.0]["pseudorange_step_m"],
                               14.9896, places=4)
        # Temperature: assumed 1,000 ns base at 200 ppm/K over an
        # assumed 40 K swing drifts 8.00 ns (~2.40 m); 150 ns at
        # 50 ppm/K drifts 0.30 ns (~0.09 m).
        temperature = {
            (r["assumed_base_delay_ns"],
             r["assumed_temperature_coefficient_ppm_per_k"]): r
            for r in result["temperature_drift"]}
        self.assertAlmostEqual(
            temperature[(1000.0, 200.0)]["delay_drift_ns"], 8.0,
            places=4)
        self.assertAlmostEqual(
            temperature[(1000.0, 200.0)]["equivalent_range_m"],
            2.3983, places=4)
        self.assertAlmostEqual(
            temperature[(150.0, 50.0)]["equivalent_range_m"],
            0.0899, places=4)
        with self.assertRaises(ValueError):
            hardware_internal_delay_sensitivity(
                assumed_velocity_factor=0.0)
        with self.assertRaises(ValueError):
            hardware_internal_delay_sensitivity(
                assumed_velocity_factor=1.5)
        with self.assertRaises(ValueError):
            hardware_internal_delay_sensitivity(
                assumed_cable_lengths_m=(-1.0,))
        with self.assertRaises(ValueError):
            hardware_internal_delay_sensitivity(
                assumed_range_allocations_m=(0.0,))

    def test_sampling_clock_jitter_ceiling_falls_with_frequency(self):
        result = sampling_clock_jitter_sensitivity()
        rows = {(r["assumed_input_frequency_mhz"],
                 r["assumed_jitter_ps"]): r
                for r in result["by_frequency_and_jitter"]}
        # Assumed 1 ps rms: ~84.04 dB at assumed 10 MHz IF, but
        # only ~44.95 dB sampling assumed 900 MHz directly and
        # ~33.16 dB at assumed 3,500 MHz.
        self.assertAlmostEqual(
            rows[(10.0, 1.0)]["jitter_snr_ceiling_db"], 84.0364,
            places=4)
        self.assertAlmostEqual(
            rows[(900.0, 1.0)]["jitter_snr_ceiling_db"], 44.9516,
            places=4)
        self.assertAlmostEqual(
            rows[(3500.0, 1.0)]["jitter_snr_ceiling_db"], 33.155,
            places=4)
        # Assumed 10 ps at 900 MHz: ~24.95 dB, ~3.85 effective
        # bits; a decade of jitter costs exactly 20 dB.
        self.assertAlmostEqual(
            rows[(900.0, 10.0)]["jitter_snr_ceiling_db"], 24.9516,
            places=4)
        self.assertAlmostEqual(
            rows[(900.0, 10.0)]["effective_bits"], 3.8524,
            places=4)
        self.assertAlmostEqual(
            rows[(900.0, 1.0)]["jitter_snr_ceiling_db"]
            - rows[(900.0, 10.0)]["jitter_snr_ceiling_db"], 20.0,
            places=4)
        # A 50 dB ceiling allows ~0.559 ps at 900 MHz and
        # ~0.144 ps at 3,500 MHz, but ~50.33 ps at 10 MHz.
        max_jitter = {(r["assumed_input_frequency_mhz"],
                       r["assumed_snr_target_db"]): r
                      for r in result["max_jitter_for_target"]}
        self.assertAlmostEqual(
            max_jitter[(900.0, 50.0)]["max_jitter_ps"], 0.5592,
            places=4)
        self.assertAlmostEqual(
            max_jitter[(3500.0, 50.0)]["max_jitter_ps"], 0.1438,
            places=4)
        self.assertAlmostEqual(
            max_jitter[(10.0, 50.0)]["max_jitter_ps"], 50.3292,
            places=4)
        # Combined with assumed 40 dB thermal SNR, the assumed
        # 10 ps / 900 MHz ceiling (~24.95 dB) dominates the total.
        combined = {(r["assumed_input_frequency_mhz"],
                     r["assumed_jitter_ps"]): r
                    for r in result["combined_with_thermal"]}
        self.assertLess(
            combined[(900.0, 10.0)]["combined_snr_db"], 25.0)
        self.assertGreater(
            combined[(900.0, 10.0)]["loss_vs_thermal_db"], 15.0)
        self.assertAlmostEqual(
            combined[(10.0, 1.0)]["combined_snr_db"], 40.0,
            places=2)
        # Direct range sigma c*t_j is tiny: ~0.03 m at 100 ps.
        sigma = {r["assumed_jitter_ps"]: r
                 for r in result["direct_range_sigma"]}
        self.assertAlmostEqual(
            sigma[100.0]["direct_range_sigma_m"], 0.029979,
            places=6)
        with self.assertRaises(ValueError):
            sampling_clock_jitter_sensitivity(
                assumed_jitter_ps=(0.0,))
        with self.assertRaises(ValueError):
            sampling_clock_jitter_sensitivity(
                assumed_input_frequencies_mhz=(-900.0,))

    def test_acquisition_search_space_scales_with_uncertainty(self):
        result = acquisition_search_sensitivity()
        # Assumed 1,023 chips every 0.5 chip: 2,046 code bins.
        self.assertEqual(result["code_bins"], 2046)
        rows = {r["assumed_frequency_uncertainty_hz"]: r
                for r in result["by_frequency_uncertainty"]}
        # Assumed +-10 kHz in 500 Hz bins: 41 bins, 83,886 cells,
        # ~83.886 s serial at assumed 1 ms dwell, half on mean.
        self.assertEqual(rows[10_000.0]["frequency_bins"], 41)
        self.assertEqual(rows[10_000.0]["search_cells"], 83_886)
        self.assertAlmostEqual(
            rows[10_000.0]["serial_worst_case_s"], 83.886, places=4)
        self.assertAlmostEqual(
            rows[10_000.0]["serial_mean_s"], 41.943, places=4)
        self.assertAlmostEqual(
            rows[10_000.0]["parallel_s"]["100"], 0.8389, places=4)
        self.assertEqual(rows[10_000.0]["correlators_for_1s"], 84)
        # Assistance to assumed +-100 Hz leaves code phase binding.
        self.assertEqual(rows[100.0]["search_cells"], 4_092)
        self.assertAlmostEqual(
            rows[100.0]["serial_worst_case_s"], 4.092, places=4)
        # Longer dwell narrows bins: assumed 10 ms at +-10 kHz is
        # 820,446 cells and ~8,204.46 s serial (quadratic bill).
        dwell = {r["assumed_dwell_ms"]: r
                 for r in result["by_dwell_at_widest_uncertainty"]}
        self.assertEqual(dwell[10.0]["search_cells"], 820_446)
        self.assertAlmostEqual(
            dwell[10.0]["serial_worst_case_s"], 8204.46, places=4)
        # Assumed 10 ppm at assumed 900 MHz is 9,000 Hz by itself.
        osc = {r["assumed_oscillator_ppm"]: r
               for r in result["oscillator_frequency_uncertainty"]}
        self.assertAlmostEqual(
            osc[10.0]["frequency_uncertainty_hz"], 9000.0, places=4)
        # Assumed 1e-4 per cell over 83,886 cells: ~8.3886 expected
        # false alarms per search.
        fa = {r["assumed_false_alarm_per_cell"]: r
              for r in result["expected_false_alarms"]}
        self.assertAlmostEqual(
            fa[1e-4]["expected_false_alarms_per_search"], 8.3886,
            places=4)
        with self.assertRaises(ValueError):
            acquisition_search_sensitivity(assumed_dwell_ms=(0.0,))
        with self.assertRaises(ValueError):
            acquisition_search_sensitivity(
                assumed_false_alarm_per_cell=(1.0,))

    def test_code_tracking_jitter_scales_with_cn0_and_spacing(self):
        result = code_tracking_loop_sensitivity()
        rows = {(r["assumed_cn0_dbhz"],
                 r["assumed_early_late_spacing_chips"]): r
                for r in result["by_cn0_and_spacing"]}
        # Assumed 1.023 Mchip/s, B_L 1 Hz, spacing 1 chip:
        # coherent jitter ~11.65 m at assumed 25 dB-Hz,
        # ~3.68 m at 35, ~1.17 m at 45 (10 dB -> sqrt(10)).
        self.assertAlmostEqual(
            rows[(25.0, 1.0)]["coherent_jitter_m"], 11.6528,
            places=4)
        self.assertAlmostEqual(
            rows[(35.0, 1.0)]["coherent_jitter_m"], 3.6849,
            places=4)
        self.assertAlmostEqual(
            rows[(45.0, 1.0)]["coherent_jitter_m"], 1.1653,
            places=4)
        # Spacing 0.1 chip divides coherent jitter by sqrt(10).
        self.assertAlmostEqual(
            rows[(35.0, 0.1)]["coherent_jitter_m"], 1.1653,
            places=4)
        # Noncoherent squaring loss at assumed T 1 ms: ~31.54 m
        # at 25 dB-Hz spacing 1 (about 2.71x coherent); assumed
        # T 20 ms recovers to ~13.37 m.
        self.assertAlmostEqual(
            rows[(25.0, 1.0)]["noncoherent_jitter_m"]["1.0"],
            31.537, places=4)
        self.assertAlmostEqual(
            rows[(25.0, 1.0)]["noncoherent_jitter_m"]["20.0"],
            13.3689, places=4)
        # Loop bandwidth: assumed 0.1/1/10 Hz at 35 dB-Hz,
        # spacing 1, T 1 ms -> ~1.49/4.71/14.89 m.
        bw = {(r["assumed_loop_bandwidth_hz"],
               r["assumed_early_late_spacing_chips"]): r
              for r in result["by_loop_bandwidth"]}
        self.assertAlmostEqual(
            bw[(0.1, 1.0)]["noncoherent_jitter_m"], 1.4888,
            places=4)
        self.assertAlmostEqual(
            bw[(10.0, 1.0)]["noncoherent_jitter_m"], 14.8885,
            places=4)
        # Ten times the chip rate divides metres by ten.
        rates = {r["assumed_chip_rate_mcps"]: r
                 for r in result["by_chip_rate"]}
        self.assertAlmostEqual(
            rates[10.23]["chip_length_m"], 29.3052, places=4)
        self.assertAlmostEqual(
            rates[10.23]["noncoherent_jitter_m"], 0.4708,
            places=4)
        # Inverting: 1 m allocation needs ~46.52 dB-Hz
        # noncoherent at spacing 1, ~37.13 at spacing 0.1;
        # 10 m at spacing 0.1 needs ~23.71, not the coherent
        # ~16.33 (squaring loss sets the weak-signal floor).
        req = {(r["assumed_range_allocation_m"],
                r["assumed_early_late_spacing_chips"]): r
               for r in result["required_cn0"]}
        self.assertAlmostEqual(
            req[(1.0, 1.0)]["required_cn0_noncoherent_dbhz"],
            46.5181, places=4)
        self.assertAlmostEqual(
            req[(1.0, 0.1)]["required_cn0_noncoherent_dbhz"],
            37.1336, places=4)
        self.assertAlmostEqual(
            req[(10.0, 0.1)]["required_cn0_coherent_dbhz"],
            16.3286, places=4)
        self.assertAlmostEqual(
            req[(10.0, 0.1)]["required_cn0_noncoherent_dbhz"],
            23.7135, places=4)
        with self.assertRaises(ValueError):
            code_tracking_loop_sensitivity(
                assumed_early_late_spacings_chips=(0.0,))
        with self.assertRaises(ValueError):
            code_tracking_loop_sensitivity(
                assumed_loop_bandwidths_hz=(-1.0,))

    def test_code_multipath_envelope_short_and_narrow(self):
        result = code_multipath_envelope_sensitivity()
        rows = {(r["assumed_chip_rate_mcps"],
                 r["assumed_reflection_amplitude"],
                 r["assumed_excess_path_m"],
                 r["assumed_early_late_spacing_chips"]): r
                for r in result["rows"]}
        # Short reflection, spacing 1 chip, assumed 1.023
        # Mchip/s: assumed alpha 0.5 / 10 m excess bounds the
        # error between +3.33 m in phase and -10 m out of phase
        # (alpha/(1+alpha) and -alpha/(1-alpha) of the excess).
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 10.0, 1.0)]["in_phase_error_m"],
            3.3333, places=4)
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 10.0, 1.0)]
            ["out_of_phase_error_m"], -10.0, places=4)
        # Same short reflection at assumed alpha 0.3 is
        # unresolved by spacing 0.1 chip too (excess below the
        # spacing scale): identical envelope.
        self.assertAlmostEqual(
            rows[(1.023, 0.3, 10.0, 0.1)]["envelope_max_abs_m"],
            rows[(1.023, 0.3, 10.0, 1.0)]["envelope_max_abs_m"],
            places=4)
        # Longer reflection: narrow correlator caps the error
        # near alpha*d/2 chips -- assumed alpha 0.5, 100 m
        # excess, 1.023 Mchip/s: spacing 1 gives about
        # +33.33/-67.92 m, spacing 0.1 about +/-7.33 m.
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 100.0, 1.0)]["in_phase_error_m"],
            33.3333, places=4)
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 100.0, 1.0)]
            ["out_of_phase_error_m"], -67.9157, places=4)
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 100.0, 0.1)]["envelope_max_abs_m"],
            7.3263, places=4)
        self.assertAlmostEqual(
            rows[(1.023, 0.5, 100.0, 0.1)]
            ["narrow_correlator_cap_m"], 7.3263, places=4)
        # Faster assumed code resolves the 100 m reflection
        # beyond the ideal triangular support: modelled zero
        # (artefact boundary, not "no multipath").
        self.assertAlmostEqual(
            rows[(10.23, 0.5, 100.0, 1.0)]["envelope_max_abs_m"],
            0.0, places=4)
        # Short-reflection limits table.
        limits = {(r["assumed_reflection_amplitude"],
                   r["assumed_excess_path_m"]): r
                  for r in result["short_reflection_limits"]}
        self.assertAlmostEqual(
            limits[(0.3, 30.0)]["out_of_phase_limit_m"],
            -12.8571, places=4)
        with self.assertRaises(ValueError):
            code_multipath_envelope_sensitivity(
                assumed_reflection_amplitudes=(1.0,))
        with self.assertRaises(ValueError):
            code_multipath_envelope_sensitivity(
                assumed_excess_paths_m=(-1.0,))

    def test_adc_quantization_bits_and_agc_error(self):
        result = adc_quantization_sensitivity()
        rows = {r["assumed_bits"]: r for r in result["rows"]}
        # One bit: efficiency 2/pi, about 1.96 dB C/N0 loss,
        # jitter multiplied by about 1.25 -- a permanent tax.
        self.assertAlmostEqual(
            rows[1]["efficiency"], 0.63662, places=5)
        self.assertAlmostEqual(
            rows[1]["cn0_loss_db"], 1.9612, places=4)
        self.assertAlmostEqual(
            rows[1]["jitter_multiplier"], 1.2533, places=4)
        # Two/three/four bits at the design point.
        self.assertAlmostEqual(
            rows[2]["cn0_loss_db"], 0.5428, places=4)
        self.assertAlmostEqual(
            rows[3]["cn0_loss_db"], 0.1527, places=4)
        self.assertAlmostEqual(
            rows[4]["cn0_loss_db"], 0.0415, places=4)
        # Jitter tie-in at assumed C/N0 25 dB-Hz, spacing 1,
        # loop bandwidth 1 Hz, 1.023 Mchip/s: about 11.65 m
        # unquantized, about 14.60 m with one bit, about
        # 12.40 m with two.
        jitter = rows[1]["coherent_jitter_by_assumed_cn0_dbhz"]
        self.assertAlmostEqual(
            jitter["25.0"]["unquantized_jitter_m"],
            11.6528, places=4)
        self.assertAlmostEqual(
            jitter["25.0"]["quantized_jitter_m"],
            14.6046, places=4)
        self.assertAlmostEqual(
            rows[2]["coherent_jitter_by_assumed_cn0_dbhz"]
            ["25.0"]["quantized_jitter_m"], 12.4042, places=4)
        # Gain-control mismatch: one bit is scale-invariant;
        # two bits lose about 1.19 dB with input RMS an
        # assumed factor 0.5 low, about 0.69 dB at 0.7071.
        agc = {(r["assumed_bits"],
                r["assumed_agc_scale_factor"]): r
               for r in result["agc_mismatch_rows"]}
        self.assertAlmostEqual(
            agc[(1, 0.5)]["cn0_loss_db"],
            agc[(1, 2.0)]["cn0_loss_db"], places=4)
        self.assertAlmostEqual(
            agc[(2, 0.5)]["cn0_loss_db"], 1.1872, places=4)
        self.assertAlmostEqual(
            agc[(2, 0.7071)]["cn0_loss_db"], 0.6946, places=4)
        self.assertAlmostEqual(
            agc[(2, 1.0)]["cn0_loss_db"],
            rows[2]["cn0_loss_db"], places=4)
        with self.assertRaises(ValueError):
            adc_quantization_sensitivity(assumed_bits=(0,))
        with self.assertRaises(ValueError):
            adc_quantization_sensitivity(
                assumed_agc_scale_factors=(0.0,))

    def test_receiver_noise_figure_costs_range_and_sites(self):
        result = receiver_noise_figure_sensitivity()
        rows = {r["assumed_noise_figure_db"]: r
                for r in result["rows"]}
        # At a 290 K antenna, N0 is about -173.98 + NF dBm/Hz:
        # each decibel of noise figure is a decibel of required
        # received power at any C/N0 target.
        self.assertAlmostEqual(
            rows[2.0]["noise_density_dbm_hz"], -171.9752,
            places=4)
        self.assertAlmostEqual(
            rows[10.0]["noise_density_dbm_hz"], -163.9752,
            places=4)
        self.assertAlmostEqual(
            rows[2.0]["required_received_power_dbm_by_cn0_target"]
            ["35.0"], -136.98, places=2)
        self.assertAlmostEqual(
            rows[10.0]["required_received_power_dbm_by_cn0_target"]
            ["35.0"], -128.98, places=2)
        # The assumed 8 dB gap (NF 10 vs reference NF 2) cuts
        # free-space range to about 0.398 and multiplies the
        # site count for the same area by about 6.31; jitter at
        # fixed received power grows about 2.51x.
        free_space = rows[10.0][
            "range_by_assumed_path_loss_exponent"]["2.0"]
        self.assertAlmostEqual(
            free_space["range_ratio_vs_reference"], 0.3981,
            places=4)
        self.assertAlmostEqual(
            free_space["site_count_multiplier_vs_reference"],
            6.3096, places=4)
        self.assertAlmostEqual(
            rows[10.0]["range_by_assumed_path_loss_exponent"]
            ["3.5"]["site_count_multiplier_vs_reference"],
            2.8651, places=4)
        self.assertAlmostEqual(
            rows[10.0]["jitter_multiplier_vs_reference"], 2.5119,
            places=4)
        self.assertAlmostEqual(
            rows[2.0]["jitter_multiplier_vs_reference"], 1.0,
            places=4)
        # Antenna temperature only matters once the receiver is
        # quiet: 290 K to 50 K gains about 3.21 dB at NF 2 but
        # only about 0.38 dB at NF 10.
        antenna = {r["assumed_noise_figure_db"]: r[
            "noise_density_dbm_hz_by_antenna_k"]
            for r in result["antenna_temperature_rows"]}
        self.assertAlmostEqual(
            antenna[2.0]["290.0"] - antenna[2.0]["50.0"],
            3.2073, places=4)
        self.assertAlmostEqual(
            antenna[10.0]["290.0"] - antenna[10.0]["50.0"],
            0.3752, places=4)
        # Assumed 3 dB of cable before the first gain stage
        # adds to noise figure and cuts free-space range to
        # about 0.708.
        self.assertAlmostEqual(
            result["cable_loss_range_ratio_by_exponent"]["2.0"],
            0.7079, places=4)
        with self.assertRaises(ValueError):
            receiver_noise_figure_sensitivity(
                assumed_noise_figures_db=(-1.0,))
        with self.assertRaises(ValueError):
            receiver_noise_figure_sensitivity(
                assumed_antenna_temperatures_k=(0.0,))

    def test_oscillator_temperature_turns_heat_into_clock_error(self):
        result = oscillator_temperature_sensitivity()
        rows = {r["assumed_temperature_c"]: r["classes"]
                for r in result["rows"]}
        # At the assumed 25 C reference every class is zeroed;
        # the parabola is one-signed, so cold and hot both drift
        # the same way and a day/night cycle does not cancel.
        for name in ("uncompensated", "compensated", "ovenized"):
            self.assertEqual(rows[25.0][name]["offset_ppm"], 0.0)
        self.assertAlmostEqual(
            rows[0.0]["uncompensated"]["offset_ppm"], -25.0)
        self.assertAlmostEqual(
            rows[60.0]["uncompensated"]["offset_ppm"], -49.0)
        self.assertAlmostEqual(
            rows[85.0]["uncompensated"]["offset_ppm"], -144.0)
        # Assumed 60 C enclosure: uncompensated spends an assumed
        # 100 ns budget in about 2 ms, compensated (0.7 ppm) in
        # about 0.14 s, ovenized (3.5 ppb) holds about 29 s.
        self.assertAlmostEqual(
            rows[60.0]["compensated"]["offset_ppm"], 0.7)
        self.assertAlmostEqual(
            rows[60.0]["ovenized"]["offset_ppm"], 0.0035)
        self.assertAlmostEqual(
            rows[60.0]["uncompensated"]
            ["holdover_seconds_by_budget_ns"]["100.0"],
            0.002041, places=6)
        self.assertAlmostEqual(
            rows[60.0]["compensated"]
            ["holdover_seconds_by_budget_ns"]["100.0"],
            0.142857, places=6)
        self.assertAlmostEqual(
            rows[60.0]["ovenized"]
            ["holdover_seconds_by_budget_ns"]["100.0"],
            28.571429, places=6)
        self.assertAlmostEqual(
            rows[60.0]["ovenized"]
            ["holdover_seconds_by_budget_ns"]["1000.0"],
            285.714286, places=6)
        # Same offset is acquisition frequency uncertainty at the
        # assumed 900 MHz carrier: about 44.1 kHz uncompensated,
        # 630 Hz compensated, 3.15 Hz ovenized.
        self.assertAlmostEqual(
            rows[60.0]["uncompensated"]["carrier_offset_hz"],
            44_100.0)
        self.assertAlmostEqual(
            rows[60.0]["compensated"]["carrier_offset_hz"], 630.0)
        self.assertAlmostEqual(
            rows[60.0]["ovenized"]["carrier_offset_hz"], 3.15)
        # Drift per hour: 49 ppm is 49 us/s, about 176.4 ms/h.
        self.assertAlmostEqual(
            rows[60.0]["uncompensated"]["drift_us_per_hour"],
            176_400.0)
        # Assumed ramp 25 C to 40 C over an hour integrates to
        # about 10.8 ms uncompensated, 540 us compensated,
        # 2.7 us ovenized.
        ramp = result["assumed_ramp"]
        self.assertAlmostEqual(
            ramp["uncompensated_time_error_us"], 10_800.0)
        self.assertAlmostEqual(
            ramp["compensated_time_error_us"], 540.0)
        self.assertAlmostEqual(
            ramp["ovenized_time_error_us"], 2.7)
        with self.assertRaises(ValueError):
            oscillator_temperature_sensitivity(
                assumed_parabolic_ppm_per_c2=0.0)
        with self.assertRaises(ValueError):
            oscillator_temperature_sensitivity(
                assumed_carrier_hz=0.0)

    def test_vegetation_attenuation_splits_layers_by_frequency(self):
        result = vegetation_attenuation_sensitivity()
        rows = {r["assumed_frequency_mhz"]: r for r in result["rows"]}
        # Assumed low-frequency layer barely notices foliage:
        # 400 m at assumed 0.0005 dB/m is 0.2 dB dry, 0.3 wet.
        low = rows[0.1]["by_depth_m"]["400.0"]
        self.assertAlmostEqual(low["dry_loss_db"], 0.2)
        self.assertAlmostEqual(low["wet_loss_db"], 0.3)
        # Assumed 900 MHz, 100 m: 15 dB dry, 22.5 wet; range
        # ratio about 0.1778, sites about 31.62x, jitter 5.62x.
        mid = rows[900.0]["by_depth_m"]["100.0"]
        self.assertAlmostEqual(mid["dry_loss_db"], 15.0)
        self.assertAlmostEqual(mid["wet_loss_db"], 22.5)
        self.assertAlmostEqual(mid["dry_range_ratio_free_space"], 0.1778, places=4)
        self.assertAlmostEqual(mid["dry_site_multiplier"], 31.6228, places=4)
        self.assertAlmostEqual(mid["dry_jitter_multiplier"], 5.6234, places=4)
        # Saturation cap: 400 m at 900 MHz stops at assumed 30 dB.
        self.assertAlmostEqual(
            rows[900.0]["by_depth_m"]["400.0"]["dry_loss_db"], 30.0)
        self.assertAlmostEqual(
            rows[3500.0]["by_depth_m"]["100.0"]["dry_loss_db"], 30.0)
        # Depth spending an assumed 10 dB margin.
        self.assertAlmostEqual(
            rows[900.0]["depth_to_spend_margin_m"]["10.0"]["dry"],
            66.6667, places=4)
        self.assertAlmostEqual(
            rows[900.0]["depth_to_spend_margin_m"]["10.0"]["wet"],
            44.4444, places=4)
        self.assertAlmostEqual(
            rows[3500.0]["depth_to_spend_margin_m"]["10.0"]["dry"], 25.0)
        self.assertAlmostEqual(
            rows[0.1]["depth_to_spend_margin_m"]["10.0"]["dry"], 20000.0)
        # Slant through assumed 30 m canopy: 30/60/about 172.8 m,
        # so 900 MHz dry loss goes about 4.5/9/25.9 dB.
        slant = {r["assumed_elevation_deg"]: r
                 for r in result["assumed_canopy_slant"]}
        self.assertAlmostEqual(slant[90.0]["slant_path_m"], 30.0)
        self.assertAlmostEqual(slant[30.0]["slant_path_m"], 60.0)
        self.assertAlmostEqual(slant[10.0]["slant_path_m"], 172.7631, places=4)
        self.assertAlmostEqual(
            slant[90.0]["dry_loss_db_by_frequency_mhz"]["900.0"], 4.5)
        self.assertAlmostEqual(
            slant[10.0]["dry_loss_db_by_frequency_mhz"]["900.0"],
            25.9145, places=4)
        with self.assertRaises(ValueError):
            vegetation_attenuation_sensitivity(assumed_wet_multiplier=0.5)
        with self.assertRaises(ValueError):
            vegetation_attenuation_sensitivity(
                assumed_elevation_angles_deg=(0.0,))


    def test_smoothing_lag_trades_noise_for_lag_by_speed(self):
        result = smoothing_lag_sensitivity()
        rows = {r["assumed_gain"]: r for r in result["rows"]}
        self.assertAlmostEqual(rows[0.5]["sigma_out_m"], 8.6603, places=4)
        self.assertAlmostEqual(rows[0.25]["sigma_out_m"], 5.6695, places=4)
        self.assertAlmostEqual(rows[0.1]["sigma_out_m"], 3.4412, places=4)
        self.assertAlmostEqual(rows[0.5]["lag_time_s"], 1.0)
        self.assertAlmostEqual(rows[0.25]["lag_time_s"], 3.0)
        self.assertAlmostEqual(rows[0.1]["lag_time_s"], 9.0)
        walk = rows[0.25]["by_speed_m_s"]["1.4"]
        self.assertAlmostEqual(walk["lag_m"], 4.2)
        self.assertAlmostEqual(walk["total_rms_m"], 7.0557, places=4)
        self.assertLess(walk["total_rms_m"],
                        rows[0.5]["by_speed_m_s"]["1.4"]["total_rms_m"])
        car = rows[0.25]["by_speed_m_s"]["13.8889"]
        self.assertAlmostEqual(car["lag_m"], 41.6667, places=4)
        self.assertAlmostEqual(car["total_rms_m"], 42.0506, places=4)
        self.assertGreater(car["total_rms_m"], 15.0)  # worse than raw
        self.assertAlmostEqual(result["assumed_turn_accel_m_s2"], 3.858,
                               places=3)
        self.assertAlmostEqual(rows[0.25]["turn_mismatch_m"], 17.3611,
                               places=4)
        self.assertAlmostEqual(
            rows[0.25]["step_residual_after_3_samples_m"], 42.1875)
        self.assertAlmostEqual(
            rows[0.25]["samples_to_shed_95pct_step"], 10.4133, places=4)
        with self.assertRaises(ValueError):
            smoothing_lag_sensitivity(assumed_gains=(0.0,))
        with self.assertRaises(ValueError):
            smoothing_lag_sensitivity(assumed_gains=(1.5,))


    def test_robust_contamination_mean_vs_median(self):
        result = robust_contamination_sensitivity()
        rows = {r["assumed_epsilon"]: r for r in result["rows"]}
        self.assertAlmostEqual(rows[0.0]["mean_sigma_m"], 2.0, places=4)
        self.assertAlmostEqual(rows[0.0]["median_sigma_m"], 2.5066, places=4)
        self.assertAlmostEqual(rows[0.10]["mean_sigma_m"], 6.6030, places=4)
        self.assertAlmostEqual(rows[0.10]["median_sigma_m"], 2.7545, places=4)
        self.assertAlmostEqual(rows[0.20]["mean_over_median_ratio"], 2.984, places=3)
        self.assertAlmostEqual(result["crossover_epsilon"], 0.0059, places=4)
        self.assertLess(result["crossover_epsilon"], 0.01)
        self.assertAlmostEqual(result["clean_median_penalty_ratio"], 1.2533, places=4)
        self.assertEqual(result["n_for_target_by_mean"], 273)
        self.assertEqual(result["n_for_target_by_median"], 48)
        self.assertAlmostEqual(result["single_outlier_mean_bias_n5_m"], 60.0)
        self.assertAlmostEqual(result["single_outlier_mean_bias_n25_m"], 12.0)
        with self.assertRaises(ValueError):
            robust_contamination_sensitivity(assumed_epsilons=(1.0,))
        with self.assertRaises(ValueError):
            robust_contamination_sensitivity(assumed_sigma0_m=0.0)


    def test_magnetic_declination_uncorrected_heading_is_a_bias(self):
        result = magnetic_declination_sensitivity()
        rows = {r["assumed_declination_deg"]: r for r in result["rows"]}
        self.assertAlmostEqual(rows[20.0]["cross_track_100m_m"], 34.202, places=3)
        self.assertAlmostEqual(rows[20.0]["cross_track_1000m_m"], 342.0201, places=4)
        self.assertAlmostEqual(
            rows[20.0]["along_track_shortfall_1000m_m"], 60.3074, places=4)
        self.assertAlmostEqual(rows[1.0]["cross_track_1000m_m"], 17.4524, places=4)
        self.assertAlmostEqual(
            rows[20.0]["distance_to_budget_m"]["30.0"], 87.7141, places=4)
        self.assertAlmostEqual(
            rows[10.0]["distance_to_budget_m"]["30.0"], 172.7631, places=4)
        residuals = {r["assumed_residual_deg"]: r
                     for r in result["residual_rows"]}
        self.assertAlmostEqual(residuals[0.5]["cross_track_1000m_m"], 8.7265, places=4)
        self.assertAlmostEqual(
            residuals[0.5]["distance_to_30m_budget_m"], 3437.7904, places=4)
        secular = {r["assumed_rate_deg_per_year"]: r
                   for r in result["secular_rows"]}
        self.assertAlmostEqual(secular[0.2]["years_to_1_deg_residual"], 5.0)
        self.assertAlmostEqual(secular[0.1]["residual_after_10_years_deg"], 1.0)
        gradient = {r["assumed_offset_km"]: r for r in result["gradient_rows"]}
        self.assertAlmostEqual(gradient[50.0]["residual_deg"], 0.25)
        self.assertAlmostEqual(gradient[50.0]["cross_track_1000m_m"], 4.3633, places=4)
        tilts = {r["assumed_tilt_deg"]: r for r in result["tilt_rows"]}
        self.assertAlmostEqual(tilts[5.0]["heading_error_deg"], 3.4923, places=4)
        self.assertAlmostEqual(tilts[5.0]["cross_track_1000m_m"], 60.9138, places=4)
        self.assertAlmostEqual(
            tilts[10.0]["distance_to_30m_budget_m"], 248.5485, places=4)
        with self.assertRaises(ValueError):
            magnetic_declination_sensitivity(assumed_declinations_deg=(90.0,))
        with self.assertRaises(ValueError):
            magnetic_declination_sensitivity(assumed_budgets_m=(0.0,))



    def test_barometer_altitude_calibration_age_dominates_noise(self):
        result = barometer_altitude_sensitivity()
        self.assertAlmostEqual(result["pa_per_metre"], 11.768, places=3)
        self.assertAlmostEqual(result["metres_per_hpa"], 8.4976, places=4)
        refs = {r["assumed_reference_error_hpa"]: r
                for r in result["reference_rows"]}
        self.assertAlmostEqual(refs[1.0]["altitude_error_m"], 8.4976, places=4)
        self.assertAlmostEqual(refs[10.0]["altitude_error_m"], 84.9764, places=4)
        self.assertAlmostEqual(refs[30.0]["altitude_error_m"], 254.9291, places=4)
        calib = {r["assumed_drift_hpa_per_hour"]: r
                 for r in result["calibration_rows"]}
        self.assertAlmostEqual(calib[0.5]["hours_to_budget"]["3.0"], 0.7061, places=4)
        self.assertAlmostEqual(calib[1.0]["hours_to_budget"]["3.0"], 0.353, places=4)
        self.assertAlmostEqual(calib[0.1]["hours_to_budget"]["3.0"], 3.5304, places=4)
        self.assertAlmostEqual(calib[0.5]["hours_to_budget"]["10.0"], 2.3536, places=4)
        temps = {r["assumed_height_difference_m"]: r
                 for r in result["temperature_rows"]}
        self.assertAlmostEqual(temps[30.0]["altitude_error_m"], 1.0411, places=4)
        self.assertAlmostEqual(temps[1000.0]["altitude_error_m"], 34.7041, places=4)
        indoor = {r["assumed_indoor_offset_pa"]: r
                  for r in result["indoor_rows"]}
        self.assertAlmostEqual(indoor[50.0]["altitude_error_m"], 4.2488, places=4)
        dist = {(r["assumed_gradient_hpa_per_100km"],
                 r["assumed_reference_distance_km"]): r
                for r in result["distance_rows"]}
        self.assertAlmostEqual(dist[(1.0, 10.0)]["altitude_error_m"], 0.8498, places=4)
        self.assertAlmostEqual(dist[(3.0, 100.0)]["altitude_error_m"], 25.4929, places=4)
        self.assertAlmostEqual(result["sensor_noise_m_per_sample"], 0.4249, places=4)
        self.assertAlmostEqual(result["sensor_noise_m_averaged"], 0.0425, places=4)
        with self.assertRaises(ValueError):
            barometer_altitude_sensitivity(assumed_budgets_m=(0.0,))
        with self.assertRaises(ValueError):
            barometer_altitude_sensitivity(assumed_drift_rates_hpa_per_hour=(0.0,))

    def test_aoa_bearing_precision_needs_distance(self):
        result = aoa_bearing_sensitivity()
        cross = {r["assumed_bearing_error_deg"]: r
                 for r in result["cross_track_rows"]}
        self.assertAlmostEqual(
            cross[5.0]["cross_track_error_m"]["100.0"], 8.7156, places=4)
        self.assertAlmostEqual(
            cross[5.0]["cross_track_error_m"]["1000.0"], 87.1557, places=4)
        self.assertAlmostEqual(
            cross[3.0]["cross_track_error_m"]["500.0"], 26.168, places=4)
        self.assertAlmostEqual(
            cross[5.0]["max_distance_for_budget_m"], 344.2114, places=4)
        budget = {r["assumed_distance_m"]: r for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budget[100.0]["max_bearing_error_deg"], 17.4576, places=4)
        self.assertAlmostEqual(
            budget[300.0]["max_bearing_error_deg"], 5.7392, places=4)
        self.assertAlmostEqual(
            budget[1000.0]["max_bearing_error_deg"], 1.7191, places=4)
        self.assertAlmostEqual(
            budget[3000.0]["max_bearing_error_deg"], 0.573, places=4)
        inter = {r["assumed_intersection_angle_deg"]: r
                 for r in result["intersection_rows"]}
        self.assertAlmostEqual(inter[90.0]["error_multiplier"], 1.0, places=4)
        self.assertAlmostEqual(inter[30.0]["error_multiplier"], 2.0, places=4)
        self.assertAlmostEqual(inter[15.0]["error_multiplier"], 3.8637, places=4)
        self.assertAlmostEqual(inter[10.0]["error_multiplier"], 5.7588, places=4)
        array = {(r["assumed_frequency_hz"], r["assumed_snr_db"]): r
                 for r in result["array_rows"]}
        self.assertAlmostEqual(
            array[(900e6, 10.0)]["aperture_m"], 0.3951, places=4)
        self.assertAlmostEqual(
            array[(900e6, 20.0)]["aperture_m"], 0.1249, places=4)
        self.assertAlmostEqual(
            array[(2.4e9, 10.0)]["aperture_m"], 0.1482, places=4)
        self.assertAlmostEqual(
            result["calibration_bias_cross_track_m"]["1000.0"], 34.8995,
            places=4)
        with self.assertRaises(ValueError):
            aoa_bearing_sensitivity(assumed_cross_track_budget_m=0.0)
        with self.assertRaises(ValueError):
            aoa_bearing_sensitivity(assumed_intersection_angles_deg=(0.0,))

    def test_rssi_ranging_error_is_multiplicative(self):
        result = rssi_ranging_sensitivity()
        rows = {(r["assumed_exponent"], r["assumed_sigma_db"]): r
                for r in result["factor_rows"]}
        self.assertAlmostEqual(
            rows[(2.0, 3.0)]["one_sigma_factor"], 1.4125, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 6.0)]["one_sigma_factor"], 1.9953, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 10.0)]["one_sigma_factor"], 3.1623, places=4)
        self.assertAlmostEqual(
            rows[(3.0, 6.0)]["one_sigma_factor"], 1.5849, places=4)
        self.assertAlmostEqual(
            rows[(4.0, 6.0)]["one_sigma_factor"], 1.4125, places=4)
        interval = rows[(2.0, 6.0)]["one_sigma_interval_m"]
        self.assertAlmostEqual(interval["100.0"][0], 50.1187, places=4)
        self.assertAlmostEqual(interval["100.0"][1], 199.5262, places=4)
        self.assertAlmostEqual(interval["1000.0"][0], 501.1872, places=4)
        self.assertAlmostEqual(interval["1000.0"][1], 1995.2623, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 6.0)]["rate_error_above_2x"], 0.3157, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 3.0)]["rate_error_above_2x"], 0.0448, places=4)
        self.assertAlmostEqual(
            rows[(3.0, 6.0)]["rate_error_above_2x"], 0.1323, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 6.0)]["mean_bias_factor"], 1.2695, places=4)
        self.assertAlmostEqual(
            rows[(2.0, 10.0)]["mean_bias_factor"], 1.9401, places=4)
        self.assertAlmostEqual(
            result["calibration_offset_factor"]["2.0"], 1.4125, places=4)
        self.assertAlmostEqual(
            result["calibration_offset_factor"]["3.0"], 1.2589, places=4)
        mismatch = {(r["assumed_true_exponent"],
                     r["assumed_read_exponent"]): r
                    for r in result["exponent_mismatch_rows"]}
        self.assertAlmostEqual(
            mismatch[(3.0, 2.0)]["estimated_over_true"]["10.0"], 3.1623,
            places=4)
        self.assertAlmostEqual(
            mismatch[(3.0, 2.0)]["estimated_over_true"]["100.0"], 10.0,
            places=4)
        self.assertAlmostEqual(
            mismatch[(2.0, 3.0)]["estimated_over_true"]["10.0"], 0.4642,
            places=4)
        self.assertAlmostEqual(
            result["independent_samples_to_average"], 36.0, places=4)
        self.assertAlmostEqual(
            result["averaged_one_sigma_factor"]["2.0"], 1.122, places=4)
        self.assertAlmostEqual(
            result["max_effective_sigma_db_for_factor_budget"]["2.0"],
            2.2789, places=4)
        self.assertAlmostEqual(
            result["max_effective_sigma_db_for_factor_budget"]["3.0"],
            3.4183, places=4)
        with self.assertRaises(ValueError):
            rssi_ranging_sensitivity(assumed_exponents=(0.0,))
        with self.assertRaises(ValueError):
            rssi_ranging_sensitivity(assumed_factor_budget=1.0)

    def test_map_matching_snap_hides_then_jumps(self):
        result = map_matching_sensitivity()
        rows = {(r["assumed_separation_m"],
                 r["assumed_cross_track_sigma_m"]): r
                for r in result["wrong_road_rows"]}
        self.assertAlmostEqual(rows[(30.0, 5.0)]["wrong_road_rate"],
                               0.0013, places=4)
        self.assertAlmostEqual(rows[(30.0, 10.0)]["wrong_road_rate"],
                               0.0668, places=4)
        self.assertAlmostEqual(rows[(30.0, 15.0)]["wrong_road_rate"],
                               0.1587, places=4)
        self.assertAlmostEqual(rows[(30.0, 30.0)]["wrong_road_rate"],
                               0.3085, places=4)
        self.assertAlmostEqual(rows[(20.0, 10.0)]["wrong_road_rate"],
                               0.1587, places=4)
        self.assertAlmostEqual(rows[(50.0, 10.0)]["wrong_road_rate"],
                               0.0062, places=4)
        self.assertAlmostEqual(
            rows[(30.0, 10.0)]["wrong_snap_jump_rms_m"], 7.7541, places=4)
        sigma_max = result["max_cross_track_sigma_m"]
        self.assertAlmostEqual(sigma_max["30.0"]["0.01"], 6.4479, places=4)
        self.assertAlmostEqual(sigma_max["30.0"]["0.001"], 4.854, places=4)
        self.assertAlmostEqual(sigma_max["50.0"]["0.01"], 10.7465, places=4)
        crossing = result["crossing_disambiguation_distance_m"]
        self.assertAlmostEqual(crossing["5.0"], 344.2114, places=4)
        self.assertAlmostEqual(crossing["10.0"], 172.7631, places=4)
        self.assertAlmostEqual(crossing["30.0"], 60.0, places=4)
        with self.assertRaises(ValueError):
            map_matching_sensitivity(assumed_separations_m=(0.0,))
        with self.assertRaises(ValueError):
            map_matching_sensitivity(assumed_wrong_road_budgets=(0.5,))

    def test_step_counting_systematic_stride_dominates(self):
        result = step_counting_sensitivity()
        rows = {r["assumed_scale_error_pct"]: r
                for r in result["systematic_scale_rows"]}
        self.assertAlmostEqual(rows[1.0]["distance_to_30m_budget_m"], 3000.0)
        self.assertAlmostEqual(rows[2.0]["distance_to_30m_budget_m"], 1500.0)
        self.assertAlmostEqual(rows[5.0]["distance_to_30m_budget_m"], 600.0)
        self.assertAlmostEqual(rows[10.0]["distance_to_30m_budget_m"], 300.0)
        self.assertAlmostEqual(rows[5.0]["distance_to_5m_budget_m"], 100.0)
        self.assertAlmostEqual(result["random_sigma_m"]["1000"], 1.1859,
                               places=4)
        self.assertAlmostEqual(result["random_sigma_m"]["10000"], 3.75,
                               places=4)
        # Systematic 5% over 750 m (37.5 m) dwarfs the random term.
        self.assertGreater(37.5, 30 * result["random_sigma_m"]["1000"])
        self.assertAlmostEqual(result["calibration_steps"]["0.5"], 100.0)
        self.assertAlmostEqual(result["calibration_steps"]["0.2"], 625.0)
        self.assertAlmostEqual(result["calibration_course_m"]["0.2"], 468.75)
        self.assertAlmostEqual(
            result["stationary_false_drift_m_per_h"]["1.0"], 45.0)
        self.assertAlmostEqual(
            result["stationary_false_drift_m_per_h"]["2.0"], 90.0)
        combined = result["combined_scale_heading_distance_to_30m_m"]
        self.assertAlmostEqual(combined["1.0"], 1130.1721, places=4)
        self.assertAlmostEqual(combined["3.0"], 535.24, places=2)
        with self.assertRaises(ValueError):
            step_counting_sensitivity(assumed_stride_m=0.0)
        with self.assertRaises(ValueError):
            step_counting_sensitivity(assumed_scale_errors_pct=(0.0,))

    def test_inertial_bias_grows_with_time_squared(self):
        result = inertial_bias_sensitivity()
        accel = {r["assumed_accel_bias_mg"]: r
                 for r in result["accelerometer_bias_rows"]}
        self.assertAlmostEqual(accel[0.1]["error_at_bridge_m"], 1.7652,
                               places=4)
        self.assertAlmostEqual(accel[1.0]["error_at_bridge_m"], 17.652,
                               places=4)
        self.assertAlmostEqual(accel[10.0]["error_at_bridge_m"], 176.5197,
                               places=4)
        self.assertAlmostEqual(accel[1.0]["time_to_30m_budget_s"], 78.2195,
                               places=4)
        self.assertAlmostEqual(accel[1.0]["time_to_5m_budget_s"], 31.933,
                               places=4)
        tilt = {r["assumed_tilt_error_deg"]: r
                for r in result["tilt_leakage_rows"]}
        self.assertAlmostEqual(tilt[0.1]["equivalent_bias_mg"], 1.7453,
                               places=4)
        self.assertAlmostEqual(tilt[0.1]["time_to_30m_budget_s"], 59.2075,
                               places=4)
        self.assertAlmostEqual(tilt[1.0]["time_to_30m_budget_s"], 18.7235,
                               places=4)
        # Gravity leakage dominates: 0.1 degree beats a 1 mg bias.
        self.assertLess(tilt[0.1]["time_to_30m_budget_s"],
                        accel[1.0]["time_to_30m_budget_s"])
        gyro = {r["assumed_gyro_bias_deg_per_h"]: r
                for r in result["gyro_bias_rows"]}
        self.assertAlmostEqual(gyro[10.0]["heading_error_10min_deg"], 1.6667,
                               places=4)
        self.assertAlmostEqual(gyro[10.0]["time_to_30m_at_1.4_m_s_s"],
                               940.2085, places=4)
        self.assertAlmostEqual(gyro[100.0]["time_to_30m_at_30_m_s_s"],
                               64.2285, places=4)
        self.assertEqual(result["doubling_time_error_factor"], 4.0)
        with self.assertRaises(ValueError):
            inertial_bias_sensitivity(assumed_accel_biases_mg=(0.0,))
        with self.assertRaises(ValueError):
            inertial_bias_sensitivity(assumed_speeds_m_s=(0.0,))

    def test_atmospheric_noise_above_kt_sizes_the_layer(self):
        result = atmospheric_noise_sensitivity()
        self.assertAlmostEqual(result["kt0_dbm_hz"], -173.9752, places=4)
        rows = {r["assumed_fa_db"]: r for r in result["fa_rows"]}
        self.assertAlmostEqual(rows[0.0]["required_power_dbm"], -138.9752,
                               places=4)
        self.assertAlmostEqual(rows[0.0]["total_noise_in_bandwidth_dbm"],
                               -130.9649, places=4)
        self.assertAlmostEqual(rows[20.0]["required_power_dbm"], -118.9752,
                               places=4)
        self.assertAlmostEqual(rows[20.0]["power_factor_vs_thermal"], 100.0)
        self.assertAlmostEqual(rows[20.0]["free_space_range_factor"], 0.1)
        self.assertAlmostEqual(rows[20.0]["free_space_site_factor"], 100.0)
        self.assertAlmostEqual(rows[20.0]["exponent_range_factor"], 0.26827,
                               places=6)
        self.assertAlmostEqual(rows[20.0]["exponent_site_factor"], 13.895,
                               places=4)
        self.assertAlmostEqual(rows[40.0]["power_factor_vs_thermal"], 10000.0)
        self.assertAlmostEqual(rows[40.0]["exponent_site_factor"], 193.0698,
                               places=4)
        self.assertAlmostEqual(rows[60.0]["power_factor_vs_thermal"],
                               1000000.0)
        self.assertAlmostEqual(rows[60.0]["free_space_range_factor"], 0.001)
        self.assertAlmostEqual(rows[60.0]["exponent_site_factor"], 2682.6958,
                               places=4)
        swings = {r["assumed_swing_db"]: r for r in result["swing_rows"]}
        self.assertAlmostEqual(swings[10.0]["power_factor"], 10.0)
        self.assertAlmostEqual(swings[10.0]["free_space_site_factor"], 10.0)
        self.assertAlmostEqual(swings[20.0]["free_space_site_factor"], 100.0)
        blank = {r["assumed_blanked_fraction"]: r
                 for r in result["blanking_rows"]}
        self.assertAlmostEqual(blank[0.01]["integration_loss_db"], 0.0436,
                               places=4)
        self.assertAlmostEqual(blank[0.10]["integration_loss_db"], 0.4576,
                               places=4)
        self.assertAlmostEqual(blank[0.10]["time_factor_to_compensate"],
                               1.1111, places=4)
        self.assertAlmostEqual(blank[0.50]["integration_loss_db"], 3.0103,
                               places=4)
        self.assertAlmostEqual(blank[0.50]["time_factor_to_compensate"], 2.0)
        with self.assertRaises(ValueError):
            atmospheric_noise_sensitivity(assumed_fa_db=(-1.0,))
        with self.assertRaises(ValueError):
            atmospheric_noise_sensitivity(assumed_blanking_fractions=(1.0,))

    def test_eloran_short_antenna_efficiency_sizes_the_site(self):
        result = eloran_antenna_efficiency_sensitivity()
        self.assertAlmostEqual(result["wavelength_m"], 2997.9246, places=4)
        self.assertAlmostEqual(result["quarter_wavelength_m"], 749.4811,
                               places=4)
        rows = {(r["assumed_height_m"], r["ideal_top_loading"]): r
                for r in result["rows"]}
        self.assertAlmostEqual(
            rows[(100.0, False)]["radiation_resistance_ohm"], 0.4393,
            places=4)
        self.assertAlmostEqual(
            rows[(100.0, False)]["efficiency_loss_2_ohm"], 0.180078,
            places=6)
        self.assertAlmostEqual(
            rows[(100.0, False)]["input_kw_loss_2_ohm"], 555.3147, places=4)
        self.assertAlmostEqual(
            rows[(100.0, False)]["base_current_rms_a"], 477.1345, places=4)
        # Ideal top loading is exactly 4x the radiation resistance.
        self.assertAlmostEqual(
            rows[(200.0, True)]["radiation_resistance_ohm"]
            / rows[(200.0, False)]["radiation_resistance_ohm"], 4.0, places=3)
        self.assertAlmostEqual(
            rows[(200.0, True)]["efficiency_loss_2_ohm"], 0.77847, places=6)
        self.assertAlmostEqual(
            rows[(300.0, True)]["efficiency_loss_5_ohm"], 0.759768, places=6)
        self.assertAlmostEqual(
            rows[(300.0, False)]["ground_area_ha_radius_equals_height"],
            28.2743, places=4)
        # Extreme assumed cases differ by more than 10x in input power.
        self.assertGreater(
            rows[(100.0, False)]["input_kw_loss_5_ohm"]
            / rows[(300.0, True)]["input_kw_loss_1_ohm"], 10.0)
        mobile = result["mobile_contrast_rows"]
        self.assertAlmostEqual(mobile[0]["quarter_wavelength_cm"], 8.3276,
                               places=4)
        self.assertAlmostEqual(
            mobile[0]["efficiency_at_assumed_2_ohm_loss"], 0.948052,
            places=6)
        with self.assertRaises(ValueError):
            eloran_antenna_efficiency_sensitivity(assumed_heights_m=(0.0,))
        with self.assertRaises(ValueError):
            eloran_antenna_efficiency_sensitivity(assumed_loss_ohms=(-1.0,))

    def test_seasonal_remeasurement_is_a_paired_design(self):
        result = seasonal_remeasurement_sensitivity()
        self.assertAlmostEqual(result["combined_factor"], 2.801585,
                               places=6)
        rows = {(r["assumed_paired_sd_ns"], r["assumed_shift_ns"]): r
                for r in result["rows"]}
        # Halving the shift to detect quadruples the points.
        self.assertEqual(rows[(20.0, 10.0)]["paired_points_required"], 32)
        self.assertEqual(rows[(20.0, 5.0)]["paired_points_required"], 126)
        self.assertEqual(rows[(50.0, 10.0)]["paired_points_required"], 197)
        self.assertAlmostEqual(
            rows[(20.0, 10.0)]["shift_range_equivalent_m"], 2.9979,
            places=4)
        # Assumed 20% attrition inflates recruitment, not analysis.
        self.assertEqual(
            rows[(20.0, 10.0)]["points_to_recruit_with_attrition"], 40)
        corr = {r["assumed_correlation"]: r
                for r in result["correlation_rows"]}
        self.assertEqual(
            corr[0.0]["paired_points_for_reference_shift"], 63)
        self.assertEqual(
            corr[0.8]["paired_points_for_reference_shift"], 13)
        self.assertEqual(result["unpaired_points_per_season_reference"], 63)
        # Twenty strata at 5% each manufacture false alarms; Bonferroni
        # correction roughly doubles the sample.
        self.assertAlmostEqual(
            result["false_alarm_probability_any_stratum"], 0.641514,
            places=6)
        self.assertAlmostEqual(result["bonferroni_sample_factor"], 1.903193,
                               places=6)
        self.assertAlmostEqual(
            result["minimum_detectable_shift_ns_at_25_points_sd20"],
            11.2063, places=4)
        self.assertAlmostEqual(
            result["minimum_detectable_shift_ns_at_100_points_sd20"],
            5.6032, places=4)
        with self.assertRaises(ValueError):
            seasonal_remeasurement_sensitivity(assumed_paired_sd_ns=(0.0,))
        with self.assertRaises(ValueError):
            seasonal_remeasurement_sensitivity(
                assumed_attrition_fraction=1.0)

    def test_brazilian_pricing_is_an_uncertainty_statement(self):
        result = brazilian_pricing_uncertainty_sensitivity()
        rows = {r["assumed_log_sigma"]: r for r in result["rows"]}
        # Budgeting the median underfunds: mean and P80 sit above it.
        self.assertAlmostEqual(rows[0.4]["mean_over_median"], 1.083287,
                               places=6)
        self.assertAlmostEqual(rows[0.4]["p80_over_median"], 1.400247,
                               places=6)
        self.assertAlmostEqual(rows[0.6]["p90_over_median"], 2.157459,
                               places=6)
        port = {r["assumed_correlation"]: r
                for r in result["portfolio_rows"]}
        # Independent sites diversify; common factors do not.
        self.assertAlmostEqual(port[0.0]["portfolio_cv"], 0.083309,
                               places=6)
        self.assertAlmostEqual(port[0.5]["p80_over_mean_approx"], 1.252803,
                               places=6)
        self.assertAlmostEqual(port[1.0]["portfolio_cv"],
                               rows[0.4]["site_cv"], places=6)
        fx = {(r["assumed_imported_share"], r["assumed_depreciation"]):
              r["total_cost_multiplier"] for r in result["currency_rows"]}
        self.assertAlmostEqual(fx[(0.6, 0.5)], 1.30, places=6)
        self.assertAlmostEqual(fx[(0.9, 0.2)], 1.18, places=6)
        tax = {r["assumed_included_tax_fraction"]: r["gross_over_net"]
               for r in result["tax_gross_up_rows"]}
        # Gross-up is 1/(1-t), not 1+t.
        self.assertAlmostEqual(tax[0.25], 1.333333, places=6)
        self.assertAlmostEqual(tax[0.4], 1.666667, places=6)
        esc = {(r["assumed_monthly_escalation"],
                r["assumed_delay_months"]): r["cost_multiplier"]
               for r in result["escalation_rows"]}
        self.assertAlmostEqual(esc[(0.01, 24)], 1.269735, places=6)
        self.assertAlmostEqual(esc[(0.005, 12)], 1.061678, places=6)
        with self.assertRaises(ValueError):
            brazilian_pricing_uncertainty_sensitivity(
                assumed_log_sigmas=(0.0,))
        with self.assertRaises(ValueError):
            brazilian_pricing_uncertainty_sensitivity(
                assumed_included_tax_fractions=(1.0,))

    def test_differential_correction_ages_past_its_budget(self):
        result = eloran_differential_correction_age_sensitivity()
        rows = {(r["assumed_correlation_time_hours"],
                 r["assumed_age_minutes"]): r for r in result["rows"]}
        # Reference sigma 50 ns, tau 6 h: residual grows with age.
        self.assertAlmostEqual(rows[(6.0, 5.0)]["hold_residual_sigma_ns"],
                               8.3045, places=4)
        self.assertAlmostEqual(rows[(6.0, 60.0)]["hold_residual_sigma_ns"],
                               27.7054, places=4)
        self.assertAlmostEqual(
            rows[(6.0, 60.0)]["decay_residual_sigma_ns"], 26.6209,
            places=4)
        # Holding past tau*ln(2) is worse than no correction at all;
        # the decay predictor never exceeds the uncorrected sigma.
        self.assertGreater(rows[(6.0, 360.0)]["hold_residual_sigma_ns"],
                           50.0)
        self.assertLessEqual(
            rows[(6.0, 360.0)]["decay_residual_sigma_ns"], 50.0)
        self.assertAlmostEqual(
            result["hold_worse_than_uncorrected_after_tau_fraction"],
            0.693147, places=6)
        max_age = {(r["assumed_stationary_sigma_ns"],
                    r["assumed_correlation_time_hours"]): r
                   for r in result["max_age_rows"]}
        # A 20 ns budget at sigma 50 ns, tau 6 h allows ~30 min of age.
        self.assertAlmostEqual(max_age[(50.0, 6.0)]["max_age_hold_minutes"],
                               30.02, places=2)
        self.assertAlmostEqual(
            max_age[(50.0, 6.0)]["max_age_decay_minutes"], 31.38,
            places=2)
        # Faster decorrelation or larger sigma shrinks the allowance.
        self.assertLess(max_age[(50.0, 1.0)]["max_age_hold_minutes"],
                        max_age[(50.0, 6.0)]["max_age_hold_minutes"])
        self.assertLess(max_age[(100.0, 6.0)]["max_age_hold_minutes"],
                        max_age[(50.0, 6.0)]["max_age_hold_minutes"])
        with self.assertRaises(ValueError):
            eloran_differential_correction_age_sensitivity(
                assumed_correlation_times_hours=(0.0,))
        with self.assertRaises(ValueError):
            eloran_differential_correction_age_sensitivity(
                assumed_ages_minutes=(-1.0,))

    def test_eloran_data_channel_frame_sets_update_cadence(self):
        result = eloran_data_channel_sensitivity()
        rows = {r["assumed_station_count"]: r for r in result["rows"]}
        # Assumed frame: 6 B header + 4 B/station + 16 B auth tag,
        # FEC factor 2. A 24-station frame is 118 B = 1,888 bits.
        self.assertEqual(rows[24]["frame_payload_bytes"], 118)
        self.assertAlmostEqual(rows[24]["frame_bits_with_fec"], 1888.0)
        self.assertAlmostEqual(
            rows[24]["tx_seconds_by_rate"]["10.0"], 188.8, places=4)
        self.assertAlmostEqual(
            rows[24]["tx_seconds_by_rate"]["50.0"], 37.76, places=4)
        # At the lowest assumed rate no frame fits a 60 s window;
        # header plus tag dominate the smallest frame.
        self.assertNotIn(60.0, rows[4]["fits_window_s_by_rate"]["10.0"])
        self.assertGreater(rows[4]["auth_and_header_share"], 0.5)
        # The authenticated alert alone takes 38.4 s at 10 bps: too
        # slow to be the only integrity path.
        self.assertAlmostEqual(
            result["alert_tx_seconds_by_rate"]["10.0"], 38.4, places=4)
        max_stations = {(r["assumed_bit_rate_bps"],
                         r["assumed_update_window_s"]):
                        r["max_stations_per_frame"]
                        for r in result["max_stations_rows"]}
        self.assertEqual(max_stations[(10.0, 60.0)], 3)
        self.assertEqual(max_stations[(50.0, 60.0)], 41)
        with self.assertRaises(ValueError):
            eloran_data_channel_sensitivity(assumed_bit_rates_bps=(0.0,))
        with self.assertRaises(ValueError):
            eloran_data_channel_sensitivity(
                assumed_fec_overhead_factor=0.5)

    def test_eloran_cycle_selection_is_a_cliff(self):
        result = eloran_cycle_selection_sensitivity()
        # Assumed 100 kHz carrier: 10 us cycle, 5 us half-cycle
        # margin, one wrong cycle is about 2,998 m of range.
        self.assertAlmostEqual(result["cycle_period_us"], 10.0)
        self.assertAlmostEqual(result["half_cycle_margin_us"], 5.0)
        self.assertAlmostEqual(
            result["wrong_cycle_range_error_m"], 2997.9, places=1)
        rows = {r["assumed_envelope_sigma_us"]: r
                for r in result["rows"]}
        # The cliff: unbiased wrong-cycle probability jumps from
        # about 5.7e-7 at assumed sigma 1.0 us to about 0.0124 at
        # assumed sigma 2.0 us and about 0.0956 at 3.0 us.
        self.assertAlmostEqual(
            rows[1.0]["wrong_cycle_probability_by_bias_us"]["0.0"],
            5.733e-7, delta=1e-9)
        self.assertAlmostEqual(
            rows[2.0]["wrong_cycle_probability_by_bias_us"]["0.0"],
            0.012419, places=6)
        self.assertAlmostEqual(
            rows[3.0]["wrong_cycle_probability_by_bias_us"]["0.0"],
            0.095581, places=6)
        # Bias eats the margin: at assumed sigma 1.0 us an assumed
        # 2 us ECD bias raises the probability to about 0.00135,
        # over 2,000 times the unbiased value.
        biased = rows[1.0]["wrong_cycle_probability_by_bias_us"]["2.0"]
        self.assertAlmostEqual(biased, 0.00135, places=5)
        self.assertGreater(
            biased,
            2000 * rows[1.0]["wrong_cycle_probability_by_bias_us"]["0.0"])
        # Sufficient sigma bound for an assumed 1e-6 target:
        # about 1.02 us unbiased, about 0.61 us at 2 us bias.
        max_sigma = {r["assumed_target_probability"]: r
                     for r in result["max_sigma_rows"]}
        self.assertAlmostEqual(
            max_sigma[1e-6]["sufficient_max_sigma_us_by_bias_us"]["0.0"],
            1.0222, places=4)
        self.assertAlmostEqual(
            max_sigma[1e-6]["sufficient_max_sigma_us_by_bias_us"]["2.0"],
            0.6133, places=4)
        # Averaging assumed 16 pulses brings assumed sigma 2.0 us
        # to 0.5 us, but the assumed 2 us bias keeps the
        # probability near 9.9e-10, far above the unbiased value.
        averaging = {r["assumed_pulse_count"]: r
                     for r in result["averaging_rows"]}
        self.assertAlmostEqual(averaging[16]["averaged_sigma_us"], 0.5)
        self.assertAlmostEqual(
            averaging[16]["wrong_cycle_probability_at_reference_bias"],
            9.866e-10, delta=1e-12)
        self.assertGreater(
            averaging[16]["wrong_cycle_probability_at_reference_bias"],
            1e6 * averaging[16]["wrong_cycle_probability_unbiased"])
        with self.assertRaises(ValueError):
            eloran_cycle_selection_sensitivity(
                assumed_envelope_sigmas_us=(0.0,))
        with self.assertRaises(ValueError):
            eloran_cycle_selection_sensitivity(
                assumed_ecd_biases_us=(5.0,))


    def test_eloran_emission_time_common_mode_hides(self):
        result = eloran_emission_time_sync_sensitivity()
        # About 0.3 m of pseudorange per nanosecond of emission-time
        # error: assumed sigma 10 ns is about 2.9979 m, 100 ns about
        # 29.9792 m.
        self.assertAlmostEqual(
            result["range_metres_per_nanosecond"], 0.2998, places=4)
        rows = {r["assumed_station_sigma_ns"]: r
                for r in result["rows"]}
        self.assertAlmostEqual(rows[10.0]["pseudorange_sigma_m"],
                               2.9979, places=4)
        self.assertAlmostEqual(rows[100.0]["pseudorange_sigma_m"],
                               29.9792, places=4)
        # The receiver clock absorbs only the mean: differential
        # sigma is sigma x sqrt(1 - 1/N), so more stations barely
        # shrink it (about 2.5963 m at assumed 4 stations, about
        # 2.9348 m at assumed 24, for assumed sigma 10 ns).
        diff = rows[10.0]["differential_sigma_m_by_station_count"]
        self.assertAlmostEqual(diff["4"], 2.5963, places=4)
        self.assertAlmostEqual(diff["24"], 2.9348, places=4)
        self.assertGreater(diff["24"], diff["4"])
        # Geometry multiplies what is left: assumed factor 1.5
        # turns the reference differential sigma into about
        # 3.8944 m of position RMS.
        geometry = {r["assumed_geometry_factor"]: r
                    for r in result["geometry_rows"]}
        self.assertAlmostEqual(
            geometry[1.5]["position_rms_m_at_reference"],
            3.8944, places=4)
        # Common mode: position effect exactly zero, timing user
        # inherits the whole assumed offset.
        common = {r["assumed_common_mode_offset_ns"]: r
                  for r in result["common_mode_rows"]}
        self.assertEqual(common[1000.0]["position_effect_m"], 0.0)
        self.assertEqual(common[1000.0]["timing_user_error_ns"], 1000.0)
        self.assertAlmostEqual(
            common[1000.0]["range_equivalent_if_differential_m"],
            299.7925, places=4)
        # Drift bills by the second: assumed 1 ppb is 1 ns/s, so an
        # assumed 10 ns budget allows only 10 s between steering
        # corrections; assumed 0.01 ppb allows 1,000 s.
        steering = {r["assumed_drift_ppb"]: r
                    for r in result["steering_rows"]}
        self.assertAlmostEqual(
            steering[1.0]["max_steering_interval_s_by_budget_ns"]["10.0"],
            10.0, places=4)
        self.assertAlmostEqual(
            steering[0.01]["max_steering_interval_s_by_budget_ns"]["10.0"],
            1000.0, places=4)
        self.assertAlmostEqual(
            steering[0.1]["offset_after_one_hour_ns"], 360.0, places=4)
        with self.assertRaises(ValueError):
            eloran_emission_time_sync_sensitivity(
                assumed_station_sigmas_ns=(0.0,))
        with self.assertRaises(ValueError):
            eloran_emission_time_sync_sensitivity(
                assumed_station_counts=(1,))
        with self.assertRaises(ValueError):
            eloran_emission_time_sync_sensitivity(
                assumed_drifts_ppb=(0.0,))


    def test_eloran_pulse_group_budget_prices_averaging(self):
        result = eloran_pulse_group_budget_sensitivity()
        # Assumed single-pulse sigma 300 ns: reaching assumed
        # targets of 30 / 10 ns needs 100 / 900 independent pulses.
        needed = result["pulses_needed_by_target_sigma_ns"]
        self.assertEqual(needed["30.0"], 100)
        self.assertEqual(needed["10.0"], 900)
        rows = {r["assumed_repetition_interval_ms"]: r
                for r in result["rows"]}
        # Assumed 8 pulses per group every assumed 100 ms is
        # 80 pulses/s: 1.25 s to the 30 ns target, 11.25 s to 10 ns.
        self.assertAlmostEqual(rows[100.0]["pulses_per_second"],
                               80.0, places=4)
        self.assertAlmostEqual(
            rows[100.0]["seconds_to_target_sigma_ns"]["30.0"],
            1.25, places=4)
        self.assertAlmostEqual(
            rows[100.0]["seconds_to_target_sigma_ns"]["10.0"],
            11.25, places=4)
        # Halving the assumed interval doubles rate and duty cycle
        # together: assumed 50 ms is 160 pulses/s at 3.2 percent
        # duty (assumed 200 us pulses), peak-to-average about
        # 14.9485 dB against about 17.9588 dB at 100 ms.
        self.assertAlmostEqual(rows[50.0]["pulses_per_second"],
                               160.0, places=4)
        self.assertAlmostEqual(rows[50.0]["duty_cycle_percent"],
                               3.2, places=4)
        self.assertAlmostEqual(rows[100.0]["duty_cycle_percent"],
                               1.6, places=4)
        self.assertAlmostEqual(
            rows[50.0]["peak_to_average_power_db"], 14.9485, places=4)
        self.assertAlmostEqual(
            rows[100.0]["peak_to_average_power_db"], 17.9588, places=4)
        # One assumed second at the reference rate averages 80
        # pulses: sigma about 33.541 ns, still above the assumed
        # 30 ns target; assumed 10 s reaches about 10.6066 ns.
        windows = {r["assumed_averaging_window_s"]: r
                   for r in result["window_rows"]}
        self.assertAlmostEqual(windows[1.0]["averaged_sigma_ns"],
                               33.541, places=4)
        self.assertAlmostEqual(windows[10.0]["averaged_sigma_ns"],
                               10.6066, places=4)
        with self.assertRaises(ValueError):
            eloran_pulse_group_budget_sensitivity(
                assumed_repetition_intervals_ms=(0.0,))
        with self.assertRaises(ValueError):
            eloran_pulse_group_budget_sensitivity(
                assumed_target_sigmas_ns=(300.0,))
        with self.assertRaises(ValueError):
            eloran_pulse_group_budget_sensitivity(
                assumed_pulses_per_group=(0,))

    def test_eloran_station_identification_taxes_pulses(self):
        result = eloran_station_identification_sensitivity()
        rows = {r["assumed_audible_stations"]: r
                for r in result["rows"]}
        # Assumed occupied fraction 1.6% per station, random phase:
        # overlap 1 - 0.984^(N-1) is about 4.7236% at an assumed 4
        # audible stations and about 30.9939% at an assumed 24.
        self.assertAlmostEqual(
            rows[4]["overlap_percent_at_reference"], 4.7236, places=4)
        self.assertAlmostEqual(
            rows[8]["overlap_percent_at_reference"], 10.6765, places=4)
        self.assertAlmostEqual(
            rows[24]["overlap_percent_at_reference"], 30.9939, places=4)
        # Blanking overlapped pulses at the assumed 24 stations
        # multiplies sigma by about 1.2038 and averaging time by
        # about 1.4491 (loss about 1.6111 dB); at an assumed
        # occupied fraction of 3.2% overlap reaches about 52.6704%.
        self.assertAlmostEqual(
            rows[24]["blanking_sigma_multiplier"], 1.2038, places=4)
        self.assertAlmostEqual(
            rows[24]["blanking_time_multiplier"], 1.4491, places=4)
        self.assertAlmostEqual(
            rows[24]["blanking_loss_db"], 1.6111, places=4)
        self.assertAlmostEqual(
            rows[24]["overlap_percent_by_occupied_fraction"]["0.032"],
            52.6704, places=4)
        # Assumed binary code of 16 signs: false match 2^-16 per
        # trial, correlation gain about 12.0412 dB; assumed search
        # of 10 groups/s against 24 stations is 864,000 trials per
        # hour, about 13.1836 false matches per hour, cut to about
        # 0.000201 by requiring 2 consecutive matching groups.
        codes = {r["assumed_code_length_signs"]: r
                 for r in result["code_rows"]}
        self.assertAlmostEqual(codes[8]["false_match_per_trial"],
                               0.00390625, places=8)
        self.assertAlmostEqual(codes[16]["correlation_gain_db"],
                               12.0412, places=4)
        self.assertAlmostEqual(result["trials_per_hour"],
                               864000.0, places=4)
        self.assertAlmostEqual(codes[16]["false_matches_per_hour"],
                               13.1836, places=4)
        confirm = {r["assumed_confirmation_groups"]: r
                   for r in result["confirmation_rows"]}
        self.assertAlmostEqual(
            confirm[2]["false_matches_per_hour_at_reference_code"],
            0.000201, places=6)
        with self.assertRaises(ValueError):
            eloran_station_identification_sensitivity(
                assumed_audible_station_counts=(1,))
        with self.assertRaises(ValueError):
            eloran_station_identification_sensitivity(
                assumed_occupied_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_station_identification_sensitivity(
                assumed_code_lengths=(0,))

    def test_eloran_notch_buys_depth_with_bandwidth(self):
        result = eloran_notch_interference_sensitivity()
        widths = {r["assumed_notch_width_hz"]: r
                  for r in result["width_rows"]}
        # Assumed flat spectrum over an assumed 20,000 Hz band: a
        # 1,000 Hz notch removes 5% of signal energy, loss about
        # 0.2228 dB, sigma about 1.026, averaging time about
        # 1.0526; a 5,000 Hz notch removes 25%, sigma about 1.1547.
        self.assertAlmostEqual(
            widths[1000.0]["removed_fraction_percent"], 5.0, places=4)
        self.assertAlmostEqual(
            widths[1000.0]["signal_loss_db"], 0.2228, places=4)
        self.assertAlmostEqual(
            widths[1000.0]["sigma_multiplier"], 1.026, places=4)
        self.assertAlmostEqual(
            widths[5000.0]["sigma_multiplier"], 1.1547, places=4)
        self.assertAlmostEqual(
            widths[5000.0]["averaging_time_multiplier"], 1.3333,
            places=4)
        rows = {r["assumed_interference_to_noise_db"]: r
                for r in result["interference_rows"]}
        # Assumed interferer 30 dB over noise multiplies sigma by
        # about 31.6386 unfiltered; an assumed 20 dB notch still
        # leaves about 3.3166, and reaching the assumed residual
        # target of -10 dB (sigma about 1.0488) needs 40 dB depth.
        self.assertAlmostEqual(
            rows[30.0]["sigma_multiplier_without_notch"], 31.6386,
            places=4)
        self.assertAlmostEqual(
            rows[30.0]["sigma_multiplier_by_depth_db"]["20.0"],
            3.3166, places=4)
        self.assertAlmostEqual(
            rows[30.0]["required_depth_db_for_target"], 40.0,
            places=4)
        self.assertAlmostEqual(
            result["sigma_multiplier_at_residual_target"], 1.0488,
            places=4)
        # Eight assumed 1,000 Hz notches remove 40% of the assumed
        # band: sigma about 1.291, averaging time about 1.6667.
        counts = {r["assumed_notch_count"]: r
                  for r in result["count_rows"]}
        self.assertAlmostEqual(
            counts[8]["removed_fraction_percent"], 40.0, places=4)
        self.assertAlmostEqual(
            counts[8]["sigma_multiplier"], 1.291, places=4)
        self.assertAlmostEqual(
            counts[8]["averaging_time_multiplier"], 1.6667, places=4)
        with self.assertRaises(ValueError):
            eloran_notch_interference_sensitivity(
                assumed_notch_widths_hz=(20000.0,))
        with self.assertRaises(ValueError):
            eloran_notch_interference_sensitivity(
                assumed_notch_depths_db=(-1.0,))
        with self.assertRaises(ValueError):
            eloran_notch_interference_sensitivity(
                assumed_notch_counts=(20,))


    def test_eloran_cross_rate_equal_intervals_fix_the_phase(self):
        result = eloran_cross_rate_interference_sensitivity()
        rows = {r["assumed_interferer_interval_ms"]: r
                for r in result["interval_rows"]}
        # Assumed wanted interval 100 ms: an assumed equal 100 ms
        # interferer and an assumed exact submultiple of 50 ms
        # never drift, so the relative phase is fixed forever.
        self.assertTrue(rows[100.0]["fixed_phase"])
        self.assertTrue(rows[50.0]["fixed_phase"])
        self.assertIsNone(rows[100.0]["beat_period_s"])
        # Near equality beats slowly: assumed 99.99 ms slips
        # 0.01 ms a group, needs 100 groups (10 s) to cross the
        # assumed 1 ms vulnerable window and beats over about
        # 999.9 s, so an assumed 10 s averaging window covers
        # only about 0.01 of the beat; assumed 99.9 ms beats
        # over about 99.9 s and assumed 90 ms over about 0.9 s.
        self.assertFalse(rows[99.99]["fixed_phase"])
        self.assertAlmostEqual(
            rows[99.99]["groups_to_cross_window"], 100.0, places=4)
        self.assertAlmostEqual(
            rows[99.99]["seconds_to_cross_window"], 10.0, places=4)
        self.assertAlmostEqual(
            rows[99.99]["beat_period_s"], 999.9, places=4)
        self.assertAlmostEqual(
            rows[99.99]["averaging_window_beat_fraction"], 0.01,
            places=4)
        self.assertAlmostEqual(
            rows[99.9]["beat_period_s"], 99.9, places=4)
        self.assertAlmostEqual(
            rows[90.0]["beat_period_s"], 0.9, places=4)
        # Rotating interference blanked at the assumed occupied
        # fraction of 1.6% costs sigma about 1.0081 for one
        # assumed chain and about 1.0666 for eight; a persistent
        # fixed-phase hit blanked from every assumed 8-pulse
        # group costs sigma about 1.069 and time about 1.1429.
        blanking = {r["assumed_interfering_chain_count"]: r
                    for r in result["blanking_rows"]}
        self.assertAlmostEqual(
            blanking[1]["blanked_fraction_percent"], 1.6, places=4)
        self.assertAlmostEqual(
            blanking[1]["sigma_multiplier"], 1.0081, places=4)
        self.assertAlmostEqual(
            blanking[8]["blanked_fraction_percent"], 12.1057,
            places=4)
        self.assertAlmostEqual(
            blanking[8]["sigma_multiplier"], 1.0666, places=4)
        self.assertAlmostEqual(
            result["persistent_hit_sigma_multiplier"], 1.069,
            places=4)
        self.assertAlmostEqual(
            result["persistent_hit_averaging_time_multiplier"],
            1.1429, places=4)

    def test_eloran_hfield_single_loop_has_a_null(self):
        result = eloran_hfield_orientation_sensitivity()
        angles = {r["assumed_misalignment_deg"]: r
                  for r in result["angle_rows"]}
        # Ideal cosine pattern under assumed premises: assumed
        # 45 degrees loses about 3.0103 dB (sigma about 1.4142),
        # assumed 60 degrees about 6.0206 dB (sigma 2), assumed
        # 85 degrees about 21.1941 dB (sigma about 11.4737) and
        # assumed 89 degrees about 35.1629 dB (sigma about
        # 57.2987): the damage sits near the null.
        self.assertAlmostEqual(
            angles[45.0]["power_loss_db"], 3.0103, places=4)
        self.assertAlmostEqual(
            angles[45.0]["sigma_multiplier"], 1.4142, places=4)
        self.assertAlmostEqual(
            angles[60.0]["power_loss_db"], 6.0206, places=4)
        self.assertAlmostEqual(
            angles[60.0]["sigma_multiplier"], 2.0, places=4)
        self.assertAlmostEqual(
            angles[85.0]["power_loss_db"], 21.1941, places=4)
        self.assertAlmostEqual(
            angles[85.0]["sigma_multiplier"], 11.4737, places=4)
        self.assertAlmostEqual(
            angles[89.0]["power_loss_db"], 35.1629, places=4)
        self.assertAlmostEqual(
            angles[89.0]["sigma_multiplier"], 57.2987, places=4)
        # Under assumed uniform azimuth, loss above an assumed
        # 10 dB covers about 20.4833 percent of orientations
        # (null half-width about 18.4349 degrees) and above an
        # assumed 20 dB about 6.3769 percent.
        thresholds = {r["assumed_loss_threshold_db"]: r
                      for r in result["threshold_rows"]}
        self.assertAlmostEqual(
            thresholds[10.0][
                "uniform_azimuth_fraction_above_percent"],
            20.4833, places=4)
        self.assertAlmostEqual(
            thresholds[10.0]["null_half_width_deg"], 18.4349,
            places=4)
        self.assertAlmostEqual(
            thresholds[20.0][
                "uniform_azimuth_fraction_above_percent"],
            6.3769, places=4)
        # Two orthogonal loops: ideal combining of equal loops
        # has no azimuth loss, selecting the stronger still
        # loses about 3.0103 dB at crossover, and an assumed
        # 3 dB gain mismatch reopens a 3 dB combining worst
        # case (selection about 4.7643 dB).
        mismatches = {r["assumed_gain_mismatch_db"]: r
                      for r in result["mismatch_rows"]}
        self.assertAlmostEqual(
            mismatches[0.0]["combining_worst_case_loss_db"], 0.0,
            places=4)
        self.assertAlmostEqual(
            mismatches[0.0]["selection_worst_case_loss_db"],
            3.0103, places=4)
        self.assertAlmostEqual(
            mismatches[3.0]["combining_worst_case_loss_db"], 3.0,
            places=4)
        self.assertAlmostEqual(
            mismatches[3.0]["selection_worst_case_loss_db"],
            4.7643, places=4)
        with self.assertRaises(ValueError):
            eloran_hfield_orientation_sensitivity(
                assumed_misalignment_angles_deg=(90.0,))

    def test_eloran_antenna_q_bills_bandwidth_and_detuning(self):
        result = eloran_antenna_q_sensitivity()
        q_rows = {r["assumed_q"]: r for r in result["q_rows"]}
        # Assumed carrier 100,000 Hz: assumed Q 5 gives assumed
        # 20,000 Hz bandwidth and about 34.9699 us envelope rise;
        # assumed Q 50 gives 2,000 Hz, about 349.6992 us rise
        # (about 34.9699 carrier cycles), sigma about 10 against
        # the assumed reference Q and averaging time about 100.
        self.assertAlmostEqual(
            q_rows[5.0]["bandwidth_hz"], 20000.0, places=4)
        self.assertAlmostEqual(
            q_rows[5.0]["envelope_rise_10_90_us"], 34.9699,
            places=4)
        self.assertAlmostEqual(
            q_rows[50.0]["bandwidth_hz"], 2000.0, places=4)
        self.assertAlmostEqual(
            q_rows[50.0]["envelope_rise_10_90_us"], 349.6992,
            places=4)
        self.assertAlmostEqual(
            q_rows[50.0]["rise_in_carrier_cycles"], 34.9699,
            places=4)
        self.assertAlmostEqual(
            q_rows[50.0]["sigma_multiplier_vs_reference_q"], 10.0,
            places=4)
        self.assertAlmostEqual(
            q_rows[50.0][
                "averaging_time_multiplier_vs_reference_q"], 100.0,
            places=4)
        self.assertAlmostEqual(
            q_rows[100.0]["envelope_rise_10_90_us"], 699.3983,
            places=4)
        # Detuning converts to timing bias through phase: assumed
        # Q 50 detuned an assumed 1% loses about 3.0103 dB with
        # 45 degrees of phase, about 1,250 ns or about 374.7406 m;
        # even an assumed 0.1% at Q 50 is about 158.6276 ns
        # (about 47.5554 m), while assumed Q 5 at 0.1% is about
        # 15.915 ns (about 4.7712 m).
        detuning = {(r["assumed_q"],
                     r["assumed_detuning_fraction"]): r
                    for r in result["detuning_rows"]}
        self.assertAlmostEqual(
            detuning[(50.0, 0.01)]["power_loss_db"], 3.0103,
            places=4)
        self.assertAlmostEqual(
            detuning[(50.0, 0.01)]["phase_shift_deg"], 45.0,
            places=4)
        self.assertAlmostEqual(
            detuning[(50.0, 0.01)]["timing_bias_ns"], 1250.0,
            places=4)
        self.assertAlmostEqual(
            detuning[(50.0, 0.01)]["timing_bias_m"], 374.7406,
            places=4)
        self.assertAlmostEqual(
            detuning[(50.0, 0.001)]["timing_bias_ns"], 158.6276,
            places=4)
        self.assertAlmostEqual(
            detuning[(50.0, 0.001)]["timing_bias_m"], 47.5554,
            places=4)
        self.assertAlmostEqual(
            detuning[(5.0, 0.001)]["timing_bias_ns"], 15.915,
            places=4)
        self.assertAlmostEqual(
            detuning[(5.0, 0.001)]["timing_bias_m"], 4.7712,
            places=4)
        # Inverted: an assumed 10 ns bias budget allows assumed
        # detuning of about 62.8327 Hz at Q 5 but only about
        # 6.2833 Hz at Q 50 and about 3.1416 Hz at Q 100.
        budgets = {(r["assumed_q"],
                    r["assumed_timing_bias_budget_ns"]): r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[(5.0, 10.0)]["max_detuning_hz"], 62.8327,
            places=4)
        self.assertAlmostEqual(
            budgets[(50.0, 10.0)]["max_detuning_hz"], 6.2833,
            places=4)
        self.assertAlmostEqual(
            budgets[(100.0, 10.0)]["max_detuning_hz"], 3.1416,
            places=4)
        with self.assertRaises(ValueError):
            eloran_antenna_q_sensitivity(assumed_q_values=(0.0,))

    def test_eloran_sferic_impulses_own_the_variance(self):
        result = eloran_sferic_impulse_sensitivity()
        rates = {r["assumed_rate_per_s"]: r
                 for r in result["rate_rows"]}
        # Assumed 200 us pulse window, assumed 8-pulse group:
        # assumed 100 impulses/s contaminate about 1.9801% of
        # pulses and about 14.7856% of groups; blanking them
        # costs sigma about 1.0101, assumed 1,000/s about 1.1052.
        self.assertAlmostEqual(
            rates[100.0]["contaminated_pulse_percent"], 1.9801,
            places=4)
        self.assertAlmostEqual(
            rates[100.0]["group_with_contamination_percent"],
            14.7856, places=4)
        self.assertAlmostEqual(
            rates[100.0]["expected_clean_pulses_per_group"],
            7.8416, places=4)
        self.assertAlmostEqual(
            rates[100.0]["blanked_sigma_multiplier"], 1.0101,
            places=4)
        self.assertAlmostEqual(
            rates[1000.0]["blanked_sigma_multiplier"], 1.1052,
            places=4)
        # Unblanked, the same assumed rate at assumed amplitude
        # ratio 100 multiplies variance by about 198.9935 and
        # sigma by about 14.1065; even assumed 1/s at ratio 100
        # already multiplies sigma by about 1.7319.
        mixture = {(r["assumed_rate_per_s"],
                    r["assumed_amplitude_ratio"]): r
                   for r in result["mixture_rows"]}
        self.assertAlmostEqual(
            mixture[(100.0, 100.0)][
                "unblanked_variance_multiplier"], 198.9935,
            places=4)
        self.assertAlmostEqual(
            mixture[(100.0, 100.0)]["unblanked_sigma_multiplier"],
            14.1065, places=4)
        self.assertAlmostEqual(
            mixture[(100.0, 100.0)]["unblanked_loss_db"], 22.9884,
            places=4)
        self.assertAlmostEqual(
            mixture[(1.0, 100.0)]["unblanked_sigma_multiplier"],
            1.7319, places=4)
        self.assertAlmostEqual(
            mixture[(10.0, 10.0)]["unblanked_sigma_multiplier"],
            1.0944, places=4)
        # Inverted at assumed sigma budget 1.1: blanking
        # tolerates about 953.1 assumed impulses/s, unblanked
        # only about 10.6173/s at ratio 10 and about 0.105/s
        # at ratio 100.
        budgets = result["budget_rows"]
        blanked = [r for r in budgets
                   if r["assumed_sigma_multiplier_budget"] == 1.1
                   and "blanked_max_rate_per_s" in r][0]
        self.assertAlmostEqual(
            blanked["blanked_max_rate_per_s"], 953.1018, places=4)
        unblanked = {(r["assumed_sigma_multiplier_budget"],
                      r.get("assumed_amplitude_ratio")): r
                     for r in budgets
                     if "unblanked_max_rate_per_s" in r}
        self.assertAlmostEqual(
            unblanked[(1.1, 10.0)]["unblanked_max_rate_per_s"],
            10.6173, places=4)
        self.assertAlmostEqual(
            unblanked[(1.1, 100.0)]["unblanked_max_rate_per_s"],
            0.105, places=4)
        with self.assertRaises(ValueError):
            eloran_sferic_impulse_sensitivity(
                assumed_amplitude_ratios=(0.5,))


    def test_eloran_pulse_shaping_keeps_energy_in_band(self):
        result = eloran_pulse_spectrum_sensitivity()
        rows = {r["assumed_rms_duration_us"]: r
                for r in result["rows"]}
        # Same assumed rms duration, assumed +/-10 kHz band: at
        # assumed 30 us rms the Gaussian envelope leaks about
        # 0.768214% of power out of band, the rectangular one
        # about 9.7139% -- even though the rectangular first null
        # (about 9.6225 kHz offset) already sits inside the band
        # and its edge density (about -28.4838 dB) looks better
        # than the Gaussian edge (about -15.4307 dB).
        self.assertAlmostEqual(
            rows[30.0]["gaussian_out_of_band_percent"], 0.768214,
            places=6)
        self.assertAlmostEqual(
            rows[30.0]["rectangular_out_of_band_percent"], 9.7139,
            places=4)
        self.assertAlmostEqual(
            rows[30.0]["rectangular_first_null_offset_khz"], 9.6225,
            places=4)
        self.assertAlmostEqual(
            rows[30.0]["rectangular_edge_density_db"], -28.4838,
            places=4)
        self.assertAlmostEqual(
            rows[30.0]["gaussian_edge_density_db"], -15.4307,
            places=4)
        # At assumed 50 us rms shaping wins by orders of
        # magnitude: about 0.000888% Gaussian against about
        # 5.3494% rectangular, bought with envelope timing sigma
        # about 5 times the assumed 10 us reference.
        self.assertAlmostEqual(
            rows[50.0]["gaussian_out_of_band_percent"], 0.000888,
            places=6)
        self.assertAlmostEqual(
            rows[50.0]["rectangular_out_of_band_percent"], 5.3494,
            places=4)
        self.assertAlmostEqual(
            rows[50.0][
                "envelope_timing_sigma_multiplier_vs_reference"],
            5.0, places=4)
        # Inverted: an assumed 0.1% out-of-band budget needs a
        # Gaussian rms duration of about 37.0314 us; assumed
        # 0.001% needs about 49.7107 us.
        budgets = {r["assumed_out_of_band_budget_percent"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[0.1]["gaussian_min_rms_duration_us"], 37.0314,
            places=4)
        self.assertAlmostEqual(
            budgets[0.001]["gaussian_min_rms_duration_us"], 49.7107,
            places=4)
        with self.assertRaises(ValueError):
            eloran_pulse_spectrum_sensitivity(
                assumed_rms_durations_us=(0.0,))

    def test_eloran_fixed_threshold_walks_with_amplitude(self):
        result = eloran_threshold_time_walk_sensitivity()
        rows = {r["assumed_amplitude_ratio"]: r
                for r in result["rows"]}
        # Assumed Gaussian envelope sigma 30 us, threshold at an
        # assumed tenth of the reference peak: doubling the
        # amplitude moves the fixed-threshold crossing about
        # 9.0534 us earlier (about 2714.15 m), past an assumed
        # half cycle of 5 us; halving it moves about 10.5553 us
        # later. A constant-fraction discriminator walks zero by
        # construction.
        self.assertAlmostEqual(
            rows[2.0]["fixed_threshold_walk_us"], -9.0534, places=4)
        self.assertAlmostEqual(
            rows[2.0]["fixed_threshold_walk_m"], -2714.15, places=2)
        self.assertAlmostEqual(
            rows[0.5]["fixed_threshold_walk_us"], 10.5553, places=4)
        self.assertAlmostEqual(
            rows[10.0]["fixed_threshold_walk_us"], -26.6666,
            places=4)
        self.assertEqual(rows[100.0]["constant_fraction_walk_us"], 0.0)
        # Inverted: an assumed 100 ns walk budget confines the
        # amplitude to about 0.9929--1.0072 of reference, and an
        # assumed 5000 ns (half-cycle) budget is spent by an
        # amplitude ratio of about 1.45.
        budgets = {r["assumed_walk_budget_ns"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[100.0]["max_amplitude_ratio"], 1.0072, places=4)
        self.assertAlmostEqual(
            budgets[100.0]["min_amplitude_ratio"], 0.9929, places=4)
        self.assertAlmostEqual(
            budgets[5000.0]["max_amplitude_ratio"], 1.45, places=4)
        # The constant-fraction price is peak-estimate error: an
        # assumed 1% error walks about 139.3 ns, an assumed 10%
        # error about 1346.5 ns; noise jitter at the fixed
        # threshold is about 139.8 ns at the assumed noise ratio.
        errors = {r["assumed_peak_estimate_error"]: r
                  for r in result["peak_error_rows"]}
        self.assertAlmostEqual(
            errors[0.01]["constant_fraction_walk_ns"], 139.3,
            places=1)
        self.assertAlmostEqual(
            errors[0.10]["constant_fraction_walk_ns"], 1346.5,
            places=1)
        self.assertAlmostEqual(
            result["fixed_threshold_noise_jitter_ns"], 139.8,
            places=2)
        with self.assertRaises(ValueError):
            eloran_threshold_time_walk_sensitivity(
                assumed_amplitude_ratios=(0.05,))

    def test_eloran_phase_code_must_be_decoded_before_averaging(self):
        result = eloran_phase_code_sensitivity()
        # Assumed balanced code over an assumed group of 8 pulses:
        # correct decoding gains 10*log10(8) = about 9.0309 dB of
        # SNR over one pulse, while averaging without decoding sums
        # the balanced signs to exactly zero.
        self.assertAlmostEqual(
            result["decoded_snr_gain_db"], 9.0309, places=4)
        self.assertEqual(result["undecoded_amplitude"], 0)
        signs = {r["assumed_sign_errors"]: r
                 for r in result["sign_error_rows"]}
        # One sign error leaves amplitude 6 of 8, an SNR ratio of
        # 0.5625 (about 2.4988 dB lost); two leave 0.25 (about
        # 6.0206 dB); four cancel the group entirely.
        self.assertAlmostEqual(
            signs[1]["snr_ratio_vs_decoded"], 0.5625, places=4)
        self.assertAlmostEqual(
            signs[1]["snr_loss_db"], 2.4988, places=4)
        self.assertAlmostEqual(
            signs[2]["snr_loss_db"], 6.0206, places=4)
        self.assertIsNone(signs[4]["snr_loss_db"])
        # Blanking is cheaper than flipping: blanking one assumed
        # pulse loses about 0.5799 dB, blanking two about 1.2494 dB,
        # because blanking removes the noise with the signal.
        blanked = {r["assumed_blanked_pulses"]: r
                   for r in result["blanked_rows"]}
        self.assertAlmostEqual(
            blanked[1]["snr_loss_db"], 0.5799, places=4)
        self.assertAlmostEqual(
            blanked[2]["snr_loss_db"], 1.2494, places=4)
        # A common assumed phase error of 30 degrees scales the
        # decoded amplitude by cos(30) = about 0.866 (about
        # 1.2494 dB) and equals about 0.8333 us, about 249.83 m, at
        # the assumed 10 us carrier period; 90 degrees nulls it.
        phases = {r["assumed_phase_error_deg"]: r
                  for r in result["phase_error_rows"]}
        self.assertAlmostEqual(
            phases[30.0]["amplitude_factor"], 0.866, places=4)
        self.assertAlmostEqual(
            phases[30.0]["snr_loss_db"], 1.2494, places=4)
        self.assertAlmostEqual(
            phases[30.0]["equivalent_delay_m"], 249.83, places=2)
        self.assertIsNone(phases[90.0]["snr_loss_db"])
        # Independent assumed phase jitter of 0.5 rad leaves an
        # expected factor exp(-0.125) = about 0.8825.
        jitter = {r["assumed_phase_jitter_rad"]: r
                  for r in result["phase_jitter_rows"]}
        self.assertAlmostEqual(
            jitter[0.5]["expected_amplitude_factor"], 0.8825,
            places=4)
        # Inverted: an assumed 1 dB loss budget allows a common
        # phase error of about 26.9691 degrees, and one sign error
        # fits inside it only from an assumed group of 19 pulses.
        budgets = {r["assumed_loss_budget_db"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[1.0]["max_common_phase_error_deg"], 26.9691,
            places=4)
        self.assertEqual(
            budgets[1.0]["min_group_for_one_sign_error"], 19)
        with self.assertRaises(ValueError):
            eloran_phase_code_sensitivity(assumed_group_size=7)

    def test_receiver_filter_group_delay_bills_calibration(self):
        result = eloran_receiver_filter_group_delay_sensitivity()
        rows = {r["assumed_bandwidth_hz"]: r
                for r in result["bandwidth_rows"]}
        # Single-resonator delay tau = 1/(pi*B): an assumed
        # 20,000 Hz bandwidth delays about 15.9155 us (about
        # 4,771.35 m uncalibrated); halving the bandwidth halves
        # the noise sigma against the reference and doubles tau.
        self.assertAlmostEqual(
            rows[20_000.0]["group_delay_us"], 15.9155, places=4)
        self.assertAlmostEqual(
            rows[20_000.0]["group_delay_m"], 4771.35, places=2)
        self.assertAlmostEqual(
            rows[5_000.0]["group_delay_us"], 63.662, places=4)
        self.assertAlmostEqual(
            rows[5_000.0]["noise_sigma_vs_reference"], 0.5,
            places=4)
        self.assertAlmostEqual(
            rows[40_000.0]["noise_sigma_vs_reference"], 1.4142,
            places=4)
        # What bills is the calibration residual: an assumed 1%
        # of tau at the assumed 20,000 Hz is about 159.1549 ns,
        # an assumed 0.1% about 15.9155 ns.
        residuals = rows[20_000.0]["calibration_residual_ns"]
        self.assertAlmostEqual(residuals["0.01"], 159.1549,
                               places=4)
        self.assertAlmostEqual(residuals["0.001"], 15.9155,
                               places=4)
        # Centre offset moves the delay: at the assumed reference
        # Q of 5, an assumed 1,000 Hz offset changes it by about
        # -157.5792 ns and an offset of half the assumed bandwidth
        # (10,000 Hz) halves the delay outright.
        offsets = {r["assumed_center_offset_hz"]: r
                   for r in result["center_offset_rows"]}
        self.assertAlmostEqual(
            offsets[1_000.0]["delay_change_ns"], -157.5792,
            places=4)
        self.assertAlmostEqual(
            offsets[10_000.0]["delay_factor"], 0.5, places=6)
        # Inverted: an assumed 10 ns budget at the assumed
        # 20,000 Hz reference allows a calibration residual of
        # about 0.062832% and a centre offset of about
        # 250.7416 Hz; an assumed 100 ns budget about 0.628319%
        # and about 795.1675 Hz.
        budgets = {r["assumed_delay_budget_ns"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[10.0]["max_calibration_residual_percent"],
            0.062832, places=6)
        self.assertAlmostEqual(
            budgets[10.0]["max_center_offset_hz"], 250.7416,
            places=4)
        self.assertAlmostEqual(
            budgets[100.0]["max_center_offset_hz"], 795.1675,
            places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_filter_group_delay_sensitivity(
                assumed_bandwidths_hz=(200_000.0,))

    def test_receiver_sampling_grid_is_not_the_timing(self):
        result = eloran_receiver_sampling_sensitivity()
        rows = {r["assumed_sample_rate_hz"]: r
                for r in result["sample_rows"]}
        # Raw-grid quantisation sigma 1/(fs*sqrt(12)): an assumed
        # 1,000,000 Hz rate still leaves about 288.6751 ns (about
        # 86.5426 m) if the pulse time is read off the grid, and
        # even an assumed 10,000,000 Hz leaves about 28.8675 ns.
        self.assertAlmostEqual(
            rows[1_000_000.0]["grid_timing_sigma_ns"], 288.6751,
            places=4)
        self.assertAlmostEqual(
            rows[1_000_000.0]["grid_timing_sigma_m"], 86.5426,
            places=4)
        self.assertAlmostEqual(
            rows[10_000_000.0]["grid_timing_sigma_ns"], 28.8675,
            places=4)
        self.assertAlmostEqual(
            rows[250_000.0]["samples_per_carrier_cycle"], 2.5,
            places=4)
        # Aperture jitter caps SNR at -20*log10(2*pi*f*sigma_j):
        # at the assumed 100,000 Hz carrier an assumed 1 ns caps
        # about 64.0364 dB, an assumed 100 ns only about
        # 24.0364 dB.
        jitter = {r["assumed_aperture_jitter_ns"]: r
                  for r in result["jitter_rows"]}
        self.assertAlmostEqual(
            jitter[1.0]["jitter_snr_cap_db"], 64.0364, places=4)
        self.assertAlmostEqual(
            jitter[100.0]["jitter_snr_cap_db"], 24.0364, places=4)
        self.assertAlmostEqual(
            jitter[100.0]["phase_sigma_deg"], 3.6, places=4)
        # Headroom is paid in bits: an assumed 12-bit converter
        # offers about 74.0081 dB at full scale, and an assumed
        # 40 dB of headroom leaves about 34.0081 dB and about
        # 5.3561 effective bits for the signal.
        bits = {r["assumed_bit_depth"]: r
                for r in result["bit_rows"]}
        self.assertAlmostEqual(
            bits[12]["full_scale_quantisation_snr_db"], 74.0081,
            places=4)
        self.assertAlmostEqual(
            bits[12]["signal_snr_by_headroom_db"]["40.0"],
            34.0081, places=4)
        self.assertAlmostEqual(
            bits[12]["effective_bits_by_headroom"]["40.0"],
            5.3561, places=4)
        # Inverted: an assumed 60 dB SNR budget allows aperture
        # jitter of about 1.5915 ns and needs at least 10 bits at
        # full scale; an assumed 10 ns timing sigma from the raw
        # grid alone would need about 28,867,513.4595 Hz.
        budgets = {r["assumed_snr_budget_db"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[60.0]["max_aperture_jitter_ns"], 1.5915,
            places=4)
        self.assertEqual(budgets[60.0]["min_bit_depth"], 10)
        grid = {r["assumed_timing_sigma_budget_ns"]: r
                for r in result["grid_budget_rows"]}
        self.assertAlmostEqual(
            grid[10.0]["min_sample_rate_for_raw_grid_hz"],
            28867513.4595, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_sampling_sensitivity(
                assumed_sample_rates_hz=(150_000.0,))

    def test_receiver_front_end_gain_early_saturate_late(self):
        result = eloran_receiver_front_end_sensitivity()
        # Thermal density k*T at an assumed 290 K is about
        # -173.9752 dBm/Hz; in an assumed 20,000 Hz bandwidth the
        # floor is about -130.9649 dBm before any noise figure,
        # and an assumed 6 dB figure lifts it to about
        # -124.9649 dBm.
        self.assertAlmostEqual(
            result["thermal_noise_density_dbm_per_hz"], -173.9752,
            places=4)
        self.assertAlmostEqual(
            result["reference_noise_floor_dbm"], -124.9649, places=4)
        rows = {r["assumed_bandwidth_hz"]: r
                for r in result["bandwidth_rows"]}
        self.assertAlmostEqual(
            rows[20_000.0]["thermal_noise_floor_dbm"], -130.9649,
            places=4)
        self.assertAlmostEqual(
            rows[5_000.0]["thermal_noise_floor_dbm"], -136.9855,
            places=4)
        # An assumed -110 dBm signal stands about 14.9649 dB over
        # that floor; an assumed -120 dBm one only about 4.9649 dB.
        signals = {r["assumed_signal_dbm"]: r
                   for r in result["signal_rows"]}
        self.assertAlmostEqual(signals[-110.0]["snr_db"], 14.9649,
                               places=4)
        self.assertAlmostEqual(signals[-120.0]["snr_db"], 4.9649,
                               places=4)
        # Friis: assumed first stage 3 dB, second 10 dB. No first
        # gain leaves about 10.4121 dB total; an assumed 20 dB of
        # first gain brings it to about 3.1916 dB.
        friis = {r["assumed_first_stage_gain_db"]: r
                 for r in result["friis_rows"]}
        self.assertAlmostEqual(
            friis[0.0]["total_noise_figure_db"], 10.4121, places=4)
        self.assertAlmostEqual(
            friis[20.0]["total_noise_figure_db"], 3.1916, places=4)
        # Gain spends the window from the top: an assumed 80 dB
        # of total gain against assumed 0 dBm saturation caps the
        # input at -80 dBm, a usable window of about 44.9649 dB
        # over the assumed floor, while the assumed -110 dBm
        # reference signal still arrives 30 dB below saturation.
        gains = {r["assumed_total_gain_db"]: r
                 for r in result["gain_rows"]}
        self.assertAlmostEqual(
            gains[80.0]["max_input_before_saturation_dbm"], -80.0,
            places=4)
        self.assertAlmostEqual(
            gains[80.0]["usable_window_db"], 44.9649, places=4)
        self.assertAlmostEqual(
            gains[100.0]["usable_window_db"], 24.9649, places=4)
        # Intermodulation referred to the input, 3*P - 2*IIP3:
        # assumed -40 dBm tones at an assumed -20 dBm intercept
        # land at -80 dBm, far over the floor; at an assumed
        # +20 dBm intercept they fall to -160 dBm, under it.
        tones = {r["assumed_tone_dbm"]: r
                 for r in result["intermod_rows"]}
        self.assertAlmostEqual(
            tones[-40.0]["im3_by_iip3_dbm"]["-20.0"], -80.0,
            places=4)
        self.assertAlmostEqual(
            tones[-40.0]["im3_by_iip3_dbm"]["20.0"], -160.0,
            places=4)
        sfdr = {r["assumed_iip3_dbm"]: r for r in result["sfdr_rows"]}
        self.assertAlmostEqual(
            sfdr[-20.0]["spurious_free_dynamic_range_db"], 69.9766,
            places=4)
        # Inverted: an assumed -120 dBm sensitivity target at an
        # assumed 10 dB required SNR in the assumed bandwidth
        # allows a noise figure of only about 0.9649 dB, and
        # keeping the cascade within an assumed 0.5 dB of the
        # first stage needs about 15.6782 dB of first gain.
        sens = {r["assumed_sensitivity_target_dbm"]: r
                for r in result["sensitivity_rows"]}
        self.assertAlmostEqual(
            sens[-120.0]["max_noise_figure_db"], 0.9649, places=4)
        budgets = {r["assumed_excess_over_first_stage_db"]: r
                   for r in result["friis_budget_rows"]}
        self.assertAlmostEqual(
            budgets[0.5]["min_first_stage_gain_db"], 15.6782,
            places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_front_end_sensitivity(
                assumed_bandwidths_hz=(0.0,))



    def test_receiver_agc_one_time_constant_cannot_serve_two_masters(self):
        result = eloran_receiver_agc_sensitivity()
        # First-order loop in decibels: an assumed 40 dB step
        # settles to an assumed 1 dB residual in tau*ln(40), so
        # an assumed 10 ms constant needs about 36.8888 ms and
        # an assumed 100 ms constant about 368.8879 ms -- whole
        # assumed 100 ms group intervals still mis-gained, with
        # about 14.7152 dB of residual after the first interval.
        settle = {r["assumed_step_db"]: r
                  for r in result["settle_rows"]}
        self.assertAlmostEqual(
            settle[40.0]["settle_ms_by_tau_and_residual"]
            ["10.0"]["1.0"], 36.8888, places=4)
        self.assertAlmostEqual(
            settle[40.0]["settle_ms_by_tau_and_residual"]
            ["100.0"]["1.0"], 368.8879, places=4)
        self.assertAlmostEqual(
            settle[40.0]["settle_ms_by_tau_and_residual"]
            ["100.0"]["0.1"], 599.1465, places=4)
        self.assertAlmostEqual(
            settle[40.0]
            ["residual_after_one_group_interval_db_by_tau"]
            ["100.0"], 14.7152, places=4)
        # The loop obeys total power: an assumed interferer
        # level with the assumed weak signal already costs
        # about 3.0103 dB of gain, and one an assumed 20 dB
        # above it about 20.0432 dB -- desensitisation by
        # almost the whole offset.
        desense = {r["assumed_offset_over_weak_db"]: r
                   for r in result["desensitisation_rows"]}
        self.assertAlmostEqual(
            desense[0.0]["gain_reduction_db"], 3.0103, places=4)
        self.assertAlmostEqual(
            desense[20.0]["gain_reduction_db"], 20.0432, places=4)
        self.assertAlmostEqual(
            desense[40.0]["gain_reduction_db"], 40.0004, places=4)
        # An assumed 20 dB impulse step blinds until recovery
        # within 1 dB: tau*ln(20), about 299.5732 ms at an
        # assumed 100 ms constant, which at an assumed
        # 10 impulses per second is a blind fraction of 0.95.
        blind = {r["assumed_time_constant_ms"]: r
                 for r in result["blind_rows"]}
        self.assertAlmostEqual(
            blind[100.0]["blind_ms_until_within_1_db"], 299.5732,
            places=4)
        self.assertAlmostEqual(
            blind[100.0]["blind_fraction_by_impulse_rate"]["10.0"],
            0.95, places=6)
        self.assertAlmostEqual(
            blind[10.0]["blind_fraction_by_impulse_rate"]["1.0"],
            0.029513, places=6)
        # A fast loop bends the pulse it measures: an assumed
        # 20 dB detector step moves the gain about 3.6254 dB
        # during an assumed 0.2 ms pulse at an assumed 1 ms
        # constant, and about 0.396 dB at an assumed 10 ms.
        within = {r["assumed_time_constant_ms"]: r
                  for r in result["within_pulse_rows"]}
        self.assertAlmostEqual(
            within[1.0]["gain_change_during_pulse_db"], 3.6254,
            places=4)
        self.assertAlmostEqual(
            within[10.0]["gain_change_during_pulse_db"], 0.396,
            places=4)
        # Inverted, the bounds cross: settling an assumed
        # 40 dB step to 1 dB inside one assumed 100 ms group
        # interval needs a constant of at most about
        # 27.1085 ms, while keeping the within-pulse gain
        # change under an assumed 0.1 dB needs at least about
        # 39.8999 ms -- no single constant satisfies both.
        self.assertAlmostEqual(
            result["max_time_constant_to_settle_in_one_group_ms"],
            27.1085, places=4)
        self.assertAlmostEqual(
            result["min_time_constant_for_within_pulse_budget_ms"],
            39.8999, places=4)
        self.assertFalse(
            result["single_time_constant_satisfies_both"])
        with self.assertRaises(ValueError):
            eloran_receiver_agc_sensitivity(
                assumed_time_constants_ms=(0.0,))


    def test_receiver_phase_noise_neighbour_mixes_itself_in(self):
        result = eloran_receiver_phase_noise_sensitivity()
        # Flat assumed L over an assumed 20,000 Hz bandwidth at
        # an assumed 100,000 Hz carrier: L of -80 dBc/Hz
        # integrates to sigma phase 0.02 rad, about 31.831 ns
        # and about 9.5427 m; -100 gives about 3.1831 ns.
        jitter = {r["assumed_phase_noise_dbc_per_hz"]: r
                  for r in result["jitter_rows"]}
        self.assertAlmostEqual(
            jitter[-80.0]["sigma_phase_rad"], 0.02, places=6)
        self.assertAlmostEqual(
            jitter[-80.0]["sigma_timing_ns"], 31.831, places=4)
        self.assertAlmostEqual(
            jitter[-80.0]["sigma_range_m"], 9.5427, places=4)
        self.assertAlmostEqual(
            jitter[-100.0]["sigma_timing_ns"], 3.1831, places=4)
        self.assertAlmostEqual(
            jitter[-120.0]["sigma_timing_ns"], 0.3183, places=4)
        # Reciprocal mixing is the large bill: an assumed
        # -40 dBm neighbour where the skirt is an assumed
        # -100 dBc/Hz deposits about -96.9897 dBm in band,
        # degrading the assumed -124.9649 dBm floor by about
        # 27.9821 dB; -120 still costs about 8.6175 dB and
        # only -140 falls to about 0.2643 dB.
        recip = {r["assumed_neighbour_dbm"]: r
                 for r in result["reciprocal_rows"]}
        self.assertAlmostEqual(
            recip[-40.0]["by_phase_noise"]["-100.0"]
            ["reciprocal_noise_dbm"], -96.9897, places=4)
        self.assertAlmostEqual(
            recip[-40.0]["by_phase_noise"]["-100.0"]
            ["floor_degradation_db"], 27.9821, places=4)
        self.assertAlmostEqual(
            recip[-40.0]["by_phase_noise"]["-120.0"]
            ["floor_degradation_db"], 8.6175, places=4)
        self.assertAlmostEqual(
            recip[-40.0]["by_phase_noise"]["-140.0"]
            ["floor_degradation_db"], 0.2643, places=4)
        self.assertAlmostEqual(
            recip[-20.0]["by_phase_noise"]["-100.0"]
            ["floor_degradation_db"], 47.9753, places=4)
        # Offset helps only as declared: an assumed slope of
        # 20 dB per decade from -100 dBc/Hz at an assumed
        # 10,000 Hz offset reaches -140 at 1,000,000 Hz.
        offsets = {r["assumed_offset_hz"]: r
                   for r in result["offset_rows"]}
        self.assertAlmostEqual(
            offsets[1000000.0]["phase_noise_dbc_per_hz"],
            -140.0, places=4)
        self.assertAlmostEqual(
            offsets[100000.0]["floor_degradation_db"],
            8.6175, places=4)
        # Inverted, an assumed 10 ns timing budget allows L
        # up to about -90.057 dBc/Hz, but keeping reciprocal
        # noise an assumed 10 dB below the assumed floor
        # against the assumed -40 dBm neighbour needs at most
        # about -137.9752 -- the neighbour binds harder by
        # about 47.9182 dB.
        self.assertAlmostEqual(
            result["max_phase_noise_for_timing_budget_dbc_per_hz"],
            -90.057, places=4)
        self.assertAlmostEqual(
            result[
                "max_phase_noise_for_reciprocal_margin_dbc_per_hz"],
            -137.9752, places=4)
        self.assertAlmostEqual(
            result["reciprocal_binds_harder_by_db"], 47.9182,
            places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_phase_noise_sensitivity(
                assumed_bandwidth_hz=0.0)

    def test_receiver_image_rejection_mirror_folds_in(self):
        result = eloran_receiver_image_rejection_sensitivity()
        # Quadrature imbalance caps image rejection: assumed
        # 0.1 dB and 1 degree give about 39.614 dB, so an
        # assumed -40 dBm image neighbour leaks at about
        # -79.614 dBm and degrades the assumed -124.9649 dBm
        # floor by about 45.351 dB; assumed 1 dB and 10
        # degrees give only about 19.6017 dB and about
        # 65.3632 dB of degradation.
        rows = {(r["assumed_gain_imbalance_db"],
                 r["assumed_phase_imbalance_degrees"]): r
                for r in result["imbalance_rows"]}
        self.assertAlmostEqual(
            rows[(0.01, 0.1)]["image_rejection_db"], 59.6141,
            places=4)
        self.assertAlmostEqual(
            rows[(0.1, 1.0)]["image_rejection_db"], 39.614,
            places=4)
        self.assertAlmostEqual(
            rows[(0.1, 1.0)]["image_leak_dbm"], -79.614, places=4)
        self.assertAlmostEqual(
            rows[(0.1, 1.0)]["floor_degradation_db"], 45.351,
            places=4)
        self.assertAlmostEqual(
            rows[(1.0, 10.0)]["image_rejection_db"], 19.6017,
            places=4)
        self.assertAlmostEqual(
            rows[(1.0, 10.0)]["floor_degradation_db"], 65.3632,
            places=4)
        # Preselection adds decibel for decibel: an assumed
        # 40 dB rejection alone degrades the floor by about
        # 44.965 dB, with an assumed 60 dB of preselection
        # the leak falls to -140 dBm and about 0.1341 dB.
        pre = {r["assumed_preselect_attenuation_db"]: r
               for r in result["preselect_rows"]}
        self.assertAlmostEqual(
            pre[0.0]["floor_degradation_db"], 44.965, places=4)
        self.assertAlmostEqual(
            pre[60.0]["image_leak_dbm"], -140.0, places=4)
        self.assertAlmostEqual(
            pre[60.0]["floor_degradation_db"], 0.1341, places=4)
        # Inverted, keeping the leak an assumed 10 dB below
        # the assumed floor against the assumed -40 dBm
        # neighbour needs about 94.9649 dB total, which
        # imbalance alone meets only at about 0.002046
        # degrees of phase error or about 0.00031 dB of gain
        # error: preselection and calibration split the total.
        self.assertAlmostEqual(
            result["required_total_rejection_db"], 94.9649,
            places=4)
        self.assertAlmostEqual(
            result["phase_only_degrees_for_required"], 0.002046,
            places=6)
        self.assertAlmostEqual(
            result["gain_only_db_for_required"], 0.00031, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_image_rejection_sensitivity(
                assumed_imbalance_pairs=((-0.1, 1.0),))

    def test_receiver_aliasing_sampler_folds_spectrum(self):
        result = eloran_receiver_aliasing_sensitivity()
        # Sampling at an assumed 1,000,000 Hz folds assumed
        # neighbours at 900,000/1,100,000/1,900,000/2,100,000
        # Hz exactly onto the assumed 100,000 Hz carrier; no
        # digital filter after the sampler can unfold them.
        self.assertEqual(
            result["alias_frequencies_hz"],
            [900000.0, 1100000.0, 1900000.0, 2100000.0])
        # Keeping the folded assumed -40 dBm neighbour an
        # assumed 10 dB below the assumed -124.9649 dBm floor
        # needs about 94.9649 dB of analogue attenuation
        # before the sampler.
        self.assertAlmostEqual(
            result["required_attenuation_db"], 94.9649,
            places=4)
        cut = {r["assumed_cutoff_hz"]: r
               for r in result["cutoff_rows"]}
        # Where the cutoff sits decides the order: assumed
        # cutoff at the 110,000 Hz band edge needs order
        # about 5.2016, at 200,000 Hz about 7.2691, and at
        # the 500,000 Hz Nyquist frequency about 18.6007.
        self.assertAlmostEqual(
            cut[110000.0]["required_order_for_margin"],
            5.2016, places=4)
        self.assertAlmostEqual(
            cut[200000.0]["required_order_for_margin"],
            7.2691, places=4)
        self.assertAlmostEqual(
            cut[500000.0]["required_order_for_margin"],
            18.6007, places=4)
        # Assumed order 4 at the band-edge cutoff attenuates
        # the first alias by about 73.028 dB, leaking at
        # about -113.028 dBm and degrading the floor by
        # about 12.2064 dB, while drooping the band edge
        # itself by about 3.0103 dB.
        self.assertAlmostEqual(
            cut[110000.0]["attenuation_by_order_db"]["4"],
            73.028, places=4)
        self.assertAlmostEqual(
            cut[110000.0]["band_edge_droop_by_order_db"]["4"],
            3.0103, places=4)
        self.assertAlmostEqual(
            result["reference_order_4_band_edge_cutoff_leak_dbm"],
            -113.028, places=4)
        self.assertAlmostEqual(
            result["reference_floor_degradation_db"],
            12.2064, places=4)
        # Oversampling alone barely helps when the cutoff
        # follows Nyquist: required order falls only from
        # about 59.9668 at an assumed 250,000 Hz to about
        # 16.3713 at an assumed 4,000,000 Hz.
        over = {r["assumed_sample_rate_hz"]: r
                for r in result["oversampling_rows"]}
        self.assertAlmostEqual(
            over[250000.0]["required_order_nyquist_cutoff"],
            59.9668, places=4)
        self.assertAlmostEqual(
            over[4000000.0]["required_order_nyquist_cutoff"],
            16.3713, places=4)
        self.assertAlmostEqual(
            over[1000000.0]["transition_width_hz"],
            780000.0, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_aliasing_sensitivity(
                assumed_sample_rates_hz=(200000.0,))

    def test_receiver_dc_offset_oscillator_mixes_with_itself(self):
        result = eloran_receiver_dc_offset_sensitivity()
        rows = {r["assumed_offset_ratio"]: r
                for r in result["offset_rows"]}
        # A DC offset vector of assumed ratio r to the wanted
        # signal rotates phase by up to arcsin(r): assumed
        # r 0.01 (-40 dB) is about 0.573 degrees, about
        # 15.9158 ns and about 4.7714 m at the assumed
        # 100,000 Hz carrier; assumed 0.1 is about
        # 159.4214 ns and assumed 0.5 about 833.3333 ns.
        self.assertAlmostEqual(
            rows[0.01]["max_phase_error_degrees"], 0.573,
            places=4)
        self.assertAlmostEqual(
            rows[0.01]["max_timing_bias_ns"], 15.9158, places=4)
        self.assertAlmostEqual(
            rows[0.01]["max_range_bias_m"], 4.7714, places=4)
        self.assertAlmostEqual(
            rows[0.1]["max_timing_bias_ns"], 159.4214, places=4)
        self.assertAlmostEqual(
            rows[0.5]["max_timing_bias_ns"], 833.3333, places=4)
        # Bias does not average away: an assumed 10 ns budget
        # caps residual offset at r about 0.006283, about
        # -44.0365 dB below the wanted signal.
        self.assertAlmostEqual(
            result["max_offset_ratio_for_budget"], 0.006283,
            places=6)
        self.assertAlmostEqual(
            result["max_offset_below_signal_db_for_budget"],
            -44.0365, places=4)
        # Second-order product 2*Pin - IIP2: assumed -40 dBm
        # neighbour, assumed IIP2 40 dBm deposits about
        # -120 dBm, degrading the assumed floor by about
        # 6.1667 dB; required IIP2 about 54.9649 dBm, and
        # about 94.9649 dBm against an assumed -20 dBm
        # neighbour.
        neigh = {r["assumed_neighbour_dbm"]: r
                 for r in result["neighbour_rows"]}
        self.assertAlmostEqual(
            neigh[-40.0]["product_by_iip2_dbm"]["40.0"],
            -120.0, places=4)
        self.assertAlmostEqual(
            neigh[-40.0]["floor_degradation_by_iip2_db"]["40.0"],
            6.1667, places=4)
        self.assertAlmostEqual(
            neigh[-40.0]["floor_degradation_by_iip2_db"]["20.0"],
            24.9787, places=4)
        self.assertAlmostEqual(
            neigh[-40.0]["required_iip2_dbm"], 54.9649,
            places=4)
        self.assertAlmostEqual(
            neigh[-20.0]["required_iip2_dbm"], 94.9649,
            places=4)
        # High-pass cure crosses itself: assumed 100 Hz
        # settles to 1 percent in about 7.3294 ms but sags
        # an assumed 100 us envelope by about 6.0899
        # percent; assumed 10 Hz sags about 0.6263 percent
        # but needs about 73.2936 ms. Settling within an
        # assumed 10 ms window needs cutoff at least about
        # 73.2936 Hz, sag at most 1 percent at most about
        # 15.9956 Hz.
        hp = {r["assumed_cutoff_hz"]: r
              for r in result["highpass_rows"]}
        self.assertAlmostEqual(
            hp[100.0]["settle_to_fraction_ms"], 7.3294,
            places=4)
        self.assertAlmostEqual(
            hp[100.0]["envelope_sag_percent"], 6.0899,
            places=4)
        self.assertAlmostEqual(
            hp[10.0]["envelope_sag_percent"], 0.6263, places=4)
        self.assertAlmostEqual(
            hp[10.0]["settle_to_fraction_ms"], 73.2936,
            places=4)
        self.assertAlmostEqual(
            result["min_cutoff_for_settling_hz"], 73.2936,
            places=4)
        self.assertAlmostEqual(
            result["max_cutoff_for_sag_hz"], 15.9956, places=4)
        self.assertGreater(
            result["min_cutoff_for_settling_hz"],
            result["max_cutoff_for_sag_hz"])
        with self.assertRaises(ValueError):
            eloran_receiver_dc_offset_sensitivity(
                assumed_offset_ratios=(1.0,))

    def test_receiver_compression_neighbour_steals_the_gain(self):
        result = eloran_receiver_compression_sensitivity()
        # Cubic model: input P1dB about 9.6357 dB below IIP3,
        # 1 dB desensitization of a weak wanted signal with the
        # blocker about 12.646 dB below IIP3, cubic null at
        # about 3.0103 dB below IIP3.
        self.assertAlmostEqual(
            result["p1db_below_iip3_db"], 9.6357, places=4)
        self.assertAlmostEqual(
            result["blocker_for_1db_desensitization_below_iip3_db"],
            12.646, places=4)
        self.assertAlmostEqual(
            result["cubic_null_below_iip3_db"], 3.0103, places=4)
        rows = {r["assumed_blocker_below_iip3_db"]: r
                for r in result["blocker_rows"]}
        # Blocker assumed 20 dB below IIP3: wanted gain factor
        # 0.98, desensitization about 0.1755 dB, while the
        # blocker compresses itself only about 0.0873 dB.
        self.assertAlmostEqual(
            rows[-20.0]["wanted_gain_factor"], 0.98, places=6)
        self.assertAlmostEqual(
            rows[-20.0]["desensitization_db"], 0.1755, places=4)
        self.assertAlmostEqual(
            rows[-20.0]["self_compression_db"], 0.0873, places=4)
        # Assumed 10 dB below IIP3: about 1.9382 dB stolen;
        # assumed 6 dB below: about 6.062 dB.
        self.assertAlmostEqual(
            rows[-10.0]["desensitization_db"], 1.9382, places=4)
        self.assertAlmostEqual(
            rows[-6.0]["desensitization_db"], 6.062, places=4)
        # AM-PM: assumed 2 degrees per dB turns the assumed
        # 1.9382 dB compression into about 107.6778 ns at the
        # assumed 100,000 Hz carrier; an assumed 10 ns budget
        # allows 0.36 degrees, i.e. 0.18 dB at that coefficient.
        self.assertAlmostEqual(
            rows[-10.0]["am_pm_timing_bias_ns_by_coefficient"]
            ["2.0"], 107.6778, places=4)
        self.assertAlmostEqual(
            result["max_phase_degrees_for_budget"], 0.36, places=4)
        self.assertAlmostEqual(
            result["max_compression_db_by_am_pm_coefficient"]
            ["2.0"], 0.18, places=4)
        # Required IIP3: assumed -40 dBm blocker, assumed
        # 0.5 dB budget demands about -24.4669 dBm; assumed
        # -20 dBm blocker and 0.1 dB budget about 2.4234 dBm.
        req = {r["assumed_blocker_dbm"]: r
               for r in result["required_iip3_rows"]}
        self.assertAlmostEqual(
            req[-40.0]["required_iip3_by_budget_dbm"]["0.5"],
            -24.4669, places=4)
        self.assertAlmostEqual(
            req[-20.0]["required_iip3_by_budget_dbm"]["0.1"],
            2.4234, places=4)
        # Crest: assumed -50 dBm average blocker against
        # assumed IIP3 -20 dBm desensitizes about 0.0174 dB
        # read at average, about 0.1755 dB at an assumed
        # 10 dB crest peak.
        crest = {r["assumed_crest_factor_db"]: r
                 for r in result["crest_rows"]}
        self.assertAlmostEqual(
            crest[0.0]["desensitization_db"], 0.0174, places=4)
        self.assertAlmostEqual(
            crest[10.0]["desensitization_db"], 0.1755, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_compression_sensitivity(
                assumed_blocker_relative_to_iip3_db=(-3.0,))


    def test_receiver_intermodulation_two_neighbours_invent_a_third(self):
        result = eloran_receiver_intermodulation_sensitivity()
        rows = {r["assumed_tone_power_dbm"]: r for r in result["equal_tone_rows"]}
        # Assumed -40 dBm tones, assumed IIP3 -20 dBm: IM3 -80 dBm,
        # floor degradation about 44.965 dB; IIP3 0 dBm: -120, 6.1667.
        self.assertAlmostEqual(rows[-40.0]["im3_by_iip3_dbm"]["-20.0"], -80.0, places=4)
        self.assertAlmostEqual(rows[-40.0]["floor_degradation_by_iip3_db"]["-20.0"], 44.965, places=4)
        self.assertAlmostEqual(rows[-40.0]["floor_degradation_by_iip3_db"]["0.0"], 6.1667, places=4)
        self.assertAlmostEqual(rows[-60.0]["floor_degradation_by_iip3_db"]["-20.0"], 0.1341, places=4)
        self.assertAlmostEqual(result["im3_slope_db_per_db_both_tones"], 3.0, places=4)
        self.assertAlmostEqual(rows[-40.0]["required_iip3_dbm"], 7.4825, places=4)
        self.assertAlmostEqual(rows[-50.0]["required_iip3_dbm"], -7.5175, places=4)
        self.assertAlmostEqual(rows[-40.0]["required_preselection_each_tone_by_iip3_db"]["-20.0"], 18.3216, places=4)
        unequal = {(r["assumed_tone1_dbm"], r["assumed_tone2_dbm"]): r for r in result["unequal_tone_rows"]}
        self.assertAlmostEqual(unequal[(-40.0,-50.0)]["im3_2f1_minus_f2_dbm"], -90.0, places=4)
        self.assertAlmostEqual(unequal[(-40.0,-50.0)]["floor_degradation_2f1_minus_f2_db"], 34.9663, places=4)
        self.assertAlmostEqual(unequal[(-40.0,-50.0)]["floor_degradation_2f2_minus_f1_db"], 24.9787, places=4)
        sfdr = {r["assumed_iip3_dbm"]: r for r in result["sfdr_rows"]}
        self.assertAlmostEqual(sfdr[-20.0]["spurious_free_dynamic_range_db"], 69.9766, places=4)
        self.assertAlmostEqual(sfdr[-20.0]["max_tone_power_im3_at_floor_dbm"], -54.9883, places=4)
        self.assertAlmostEqual(result["max_coherent_product_below_wanted_db"], -44.0365, places=4)
        self.assertAlmostEqual(result["max_coherent_product_by_wanted_dbm"]["-100.0"], -144.0365, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_intermodulation_sensitivity(assumed_margin_below_floor_db=-1.0)

    def test_receiver_cross_modulation_neighbour_lends_its_envelope(self):
        result = eloran_receiver_cross_modulation_sensitivity()
        rows = {r["assumed_blocker_power_dbm"]: r for r in result["rows"]}
        # Assumed -40 dBm neighbour, AM depth 0.3, IIP3 -20 dBm:
        # transferred depth 4*p*m/(1-2p), p=0.01, about 0.012245.
        self.assertAlmostEqual(rows[-40.0]["transferred_depth_at_iip3_-20"], 0.012245, places=6)
        self.assertAlmostEqual(rows[-40.0]["sideband_below_carrier_db_at_iip3_-20"], -44.2615, places=4)
        self.assertAlmostEqual(rows[-40.0]["envelope_timing_shift_ns_at_iip3_-20"], 122.449, places=4)
        self.assertAlmostEqual(rows[-50.0]["transferred_depth_at_iip3_-20"], 0.001202, places=6)
        self.assertAlmostEqual(rows[-30.0]["transferred_depth_at_iip3_-20"], 0.15, places=6)
        self.assertAlmostEqual(rows[-40.0]["transferred_depth_at_iip3_0"], 0.00012, places=6)
        depths = {r["assumed_blocker_am_depth"]: r for r in result["depth_rows"]}
        self.assertAlmostEqual(depths[1.0]["transferred_depth"], 0.040816, places=6)
        budgets = {r["assumed_transferred_depth_budget"]: r for r in result["budget_rows"]}
        self.assertAlmostEqual(budgets[0.001]["max_blocker_below_iip3_db"], 30.799, places=4)
        self.assertAlmostEqual(budgets[0.001]["required_iip3_for_reference_blocker_dbm"], -9.201, places=4)
        self.assertAlmostEqual(budgets[0.001]["required_preselection_at_reference_iip3_db"], 10.799, places=4)
        self.assertAlmostEqual(budgets[0.01]["required_preselection_at_reference_iip3_db"], 0.8636, places=4)
        self.assertAlmostEqual(result["max_transferred_depth_for_timing_budget"], 0.001, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_cross_modulation_sensitivity(assumed_blocker_am_depth=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_cross_modulation_sensitivity(assumed_blocker_powers_dbm=(-20.0,))

    def test_receiver_flicker_noise_averaging_stops_helping(self):
        result = eloran_receiver_flicker_noise_sensitivity()
        corners = {r["assumed_corner_hz"]: r
                   for r in result["corner_rows"]}
        # Assumed corner 1000 Hz, assumed band 1..10000 Hz:
        # ratio 1 + 1000*ln(10000)/9999, about 1.921126.
        self.assertAlmostEqual(
            corners[1000.0]["integrated_noise_ratio"], 1.921126, places=6)
        self.assertAlmostEqual(
            corners[1000.0]["degradation_db"], 2.8356, places=4)
        self.assertAlmostEqual(
            corners[1000.0]["sigma_multiplier"], 1.386047, places=6)
        self.assertAlmostEqual(
            corners[1000.0]["sigma_ns_from_assumed_white_only"],
            13.8605, places=4)
        self.assertAlmostEqual(
            corners[100.0]["degradation_db"], 0.3827, places=4)
        self.assertAlmostEqual(
            corners[10000.0]["degradation_db"], 10.0908, places=4)
        lows = {r["assumed_low_edge_hz"]: r
                for r in result["low_edge_rows"]}
        # Lower assumed edge (longer averaging) degrades more:
        # flicker adds equal power per decade.
        self.assertAlmostEqual(lows[0.01]["degradation_db"], 3.7686,
                               places=4)
        self.assertAlmostEqual(lows[100.0]["degradation_db"], 1.6589,
                               places=4)
        budgets = {r["assumed_degradation_budget_db"]: r
                   for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budgets[0.5]["max_corner_hz_at_reference_low_edge"],
            132.4666, places=4)
        self.assertAlmostEqual(
            budgets[1.0]["max_corner_hz_at_reference_low_edge"],
            281.0966, places=4)
        chops = {r["assumed_chop_frequency_hz"]: r
                 for r in result["chop_rows"]}
        self.assertAlmostEqual(chops[10000.0]["density_excess_db"],
                               0.4139, places=4)
        self.assertAlmostEqual(
            result["flicker_power_per_decade_equivalent_white_hz"],
            2302.5851, places=4)
        self.assertAlmostEqual(
            result["corner_where_flicker_equals_white_hz"],
            1085.6276, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_flicker_noise_sensitivity(
                assumed_corner_hz=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_flicker_noise_sensitivity(
                assumed_low_edges_hz=(10000.0,))

    def test_receiver_noise_bandwidth_minus3db_undercounts(self):
        result = eloran_receiver_noise_bandwidth_sensitivity()
        orders = {r["assumed_butterworth_order"]: r
                  for r in result["order_rows"]}
        # Assumed single pole: ENBW/f3 = pi/2, about 1.570796,
        # so an assumed nominal 20000 Hz width passes noise
        # like about 31415.9265 Hz and an assumed white-only
        # sigma of 10 ns becomes about 12.5331 ns.
        self.assertAlmostEqual(
            orders[1]["enbw_over_f3_ratio"], 1.570796, places=6)
        self.assertAlmostEqual(
            orders[1]["excess_db_over_nominal_width"], 1.9612,
            places=4)
        self.assertAlmostEqual(
            orders[1]["sigma_ns_from_assumed_white_only"], 12.5331,
            places=4)
        self.assertAlmostEqual(
            orders[1]["enbw_hz_at_assumed_nominal_f3"], 31415.9265,
            places=4)
        self.assertAlmostEqual(
            orders[1]["required_f3_hz_for_assumed_nominal_enbw"],
            12732.3954, places=4)
        self.assertAlmostEqual(
            orders[2]["enbw_over_f3_ratio"], 1.110721, places=6)
        self.assertAlmostEqual(
            orders[2]["excess_db_over_nominal_width"], 0.456,
            places=4)
        self.assertAlmostEqual(
            orders[4]["enbw_over_f3_ratio"], 1.026172, places=6)
        self.assertAlmostEqual(
            orders[8]["excess_db_over_nominal_width"], 0.0279,
            places=4)
        # Shape beyond order: assumed cascaded identical
        # single-pole stages carry more ENBW over their overall
        # -3 dB width than an assumed Butterworth of that order.
        cascades = {r["assumed_identical_single_pole_stages"]: r
                    for r in result["cascade_rows"]}
        self.assertAlmostEqual(
            cascades[2]["enbw_over_overall_f3_ratio"], 1.220331,
            places=6)
        self.assertGreater(
            cascades[2]["enbw_over_overall_f3_ratio"],
            orders[2]["enbw_over_f3_ratio"])
        self.assertAlmostEqual(
            cascades[2]["overall_f3_shrink_factor"], 0.643594,
            places=6)
        budgets = {r["assumed_excess_budget_db"]: r
                   for r in result["budget_rows"]}
        self.assertEqual(
            budgets[0.5]["min_assumed_butterworth_order"], 2)
        self.assertEqual(
            budgets[0.1]["min_assumed_butterworth_order"], 5)
        self.assertEqual(
            budgets[2.0]["min_assumed_butterworth_order"], 1)
        # One-sided/two-sided mixup: exactly a factor of two.
        self.assertAlmostEqual(
            result["one_sided_two_sided_mixup"]["excess_db"],
            3.0103, places=4)
        self.assertAlmostEqual(
            result["one_sided_two_sided_mixup"]["sigma_multiplier"],
            1.414214, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_noise_bandwidth_sensitivity(
                assumed_orders=(0,))
        with self.assertRaises(ValueError):
            eloran_receiver_noise_bandwidth_sensitivity(
                assumed_nominal_bandwidth_hz=0.0)


    def test_receiver_selectivity_minus3db_hides_skirt(self):
        result = eloran_receiver_selectivity_sensitivity()
        orders = {r["assumed_butterworth_order"]: r
                  for r in result["order_rows"]}
        # Assumed single pole at assumed twice the -3 dB point:
        # 10*log10(1 + 2**2) is under 7 dB of rejection, and the
        # assumed 60 dB shape factor is near a thousand.
        self.assertAlmostEqual(
            orders[1]["rejection_db_by_offset_ratio"]["2.0"],
            6.9897, places=4)
        self.assertAlmostEqual(
            orders[1]["shape_factor_60db"], 999.9995, places=4)
        self.assertAlmostEqual(
            orders[4]["shape_factor_60db"], 5.623413, places=6)
        self.assertAlmostEqual(
            orders[4]["rejection_db_by_offset_ratio"]["2.0"],
            24.0993, places=4)
        self.assertAlmostEqual(
            orders[2]["rejection_db_by_offset_ratio"]["3.0"],
            19.1381, places=4)
        # Neighbour assumed 40 dB above the floor: assumed
        # order 4 at assumed ratio 2 still leaves it about
        # 15.9007 dB above the floor, sigma about 6.317476x.
        residuals = {(r["assumed_butterworth_order"],
                      r["assumed_offset_ratio"]): r
                     for r in result["residual_rows"]}
        self.assertAlmostEqual(
            residuals[(4, 2.0)]["residual_above_floor_db"],
            15.9007, places=4)
        self.assertAlmostEqual(
            residuals[(4, 2.0)]["sigma_multiplier"],
            6.317476, places=6)
        self.assertAlmostEqual(
            residuals[(2, 3.0)]["sigma_multiplier"],
            11.088337, places=6)
        # Inverted: assumed 40 dB at assumed ratio 2 needs
        # assumed order 7; assumed 60 dB there needs 10.
        targets = {(r["assumed_rejection_target_db"],
                    r["assumed_offset_ratio"]): r
                   for r in result["target_rows"]}
        self.assertEqual(
            targets[(40.0, 2.0)]["min_assumed_butterworth_order"], 7)
        self.assertEqual(
            targets[(60.0, 2.0)]["min_assumed_butterworth_order"], 10)
        self.assertEqual(
            targets[(60.0, 3.0)]["min_assumed_butterworth_order"], 7)
        with self.assertRaises(ValueError):
            eloran_receiver_selectivity_sensitivity(
                assumed_orders=(0,))
        with self.assertRaises(ValueError):
            eloran_receiver_selectivity_sensitivity(
                assumed_offset_ratios=(1.0,))

    def test_receiver_half_if_spur_lands_inside(self):
        result = eloran_receiver_half_if_sensitivity()
        rows = {r["assumed_iip2_dbm"]: r for r in result["iip2_rows"]}
        # Assumed neighbour -40 dBm, no preselection: spur is
        # 2*(-40) - IIP2, so assumed IIP2 20 dBm leaves it about
        # 24.9649 dB over the assumed floor, sigma about 17.7x.
        self.assertAlmostEqual(
            rows[20.0]["half_if_spur_dbm"], -100.0, places=4)
        self.assertAlmostEqual(
            rows[20.0]["spur_above_floor_db"], 24.9649, places=4)
        self.assertAlmostEqual(
            rows[20.0]["sigma_multiplier"], 17.739287, places=6)
        self.assertAlmostEqual(
            rows[40.0]["sigma_multiplier"], 2.033918, places=6)
        # Each assumed preselection decibel buys 2 dB of spur:
        # assumed IIP2 20 dBm needs about 17.4825 dB of it to hold
        # the spur an assumed 10 dB under the assumed floor, and
        # with none the required assumed IIP2 is about 54.9649 dBm.
        self.assertAlmostEqual(
            rows[20.0]["required_preselect_attenuation_db"],
            17.4825, places=4)
        self.assertAlmostEqual(
            rows[60.0]["required_preselect_attenuation_db"],
            0.0, places=4)
        self.assertAlmostEqual(
            result["required_iip2_without_preselection_dbm"],
            54.9649, places=4)
        preselect = {r["assumed_preselect_attenuation_db"]: r
                     for r in result["preselect_rows"]}
        self.assertAlmostEqual(
            preselect[10.0]["half_if_spur_dbm"], -120.0, places=4)
        self.assertAlmostEqual(
            preselect[20.0]["sigma_multiplier"], 1.015563, places=6)
        # A low assumed intermediate frequency parks the half-IF
        # neighbour inside the assumed preselector passband; a
        # higher assumed one moves it onto the skirt.
        ifs = {r["assumed_intermediate_frequency_hz"]: r
               for r in result["intermediate_frequency_rows"]}
        self.assertAlmostEqual(
            ifs[20_000.0]["preselect_attenuation_db"], 0.0, places=4)
        self.assertAlmostEqual(
            ifs[100_000.0]["half_if_spur_dbm"], -106.0206, places=4)
        self.assertAlmostEqual(
            ifs[200_000.0]["preselect_attenuation_db"],
            24.0993, places=4)
        self.assertAlmostEqual(
            ifs[200_000.0]["spur_above_floor_db"], -23.2338, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_half_if_sensitivity(
                assumed_preselect_attenuations_db=(-1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_half_if_sensitivity(
                assumed_intermediate_frequencies_hz=(0.0,))

    def test_receiver_lo_harmonics_are_doors(self):
        result = eloran_receiver_lo_harmonic_sensitivity()
        rows = {r["assumed_harmonic"]: r
                for r in result["harmonic_rows"]}
        # Odd harmonics convert at about 1/n even at perfect duty
        # cycle; the assumed duty error 0.01 reopens the even ones.
        # Assumed neighbour -40 dBm at the harmonic, assumed
        # fundamental 100,000 Hz, assumed preselector order 4 with
        # half-width 50,000 Hz, assumed floor -124.9649 dBm.
        self.assertAlmostEqual(
            rows[2]["conversion_rejection_db"], 30.0584, places=4)
        self.assertAlmostEqual(
            rows[2]["total_rejection_db"], 54.1578, places=4)
        self.assertAlmostEqual(
            rows[2]["residue_dbm"], -94.1578, places=4)
        self.assertAlmostEqual(
            rows[2]["sigma_multiplier"], 34.716594, places=6)
        self.assertAlmostEqual(
            rows[3]["conversion_rejection_db"], 9.5768, places=4)
        self.assertAlmostEqual(
            rows[3]["residue_above_floor_db"], 27.2233, places=4)
        self.assertAlmostEqual(
            rows[3]["sigma_multiplier"], 22.991869, places=6)
        # Non-monotonic: harmonic 4 sits below the assumed floor
        # while the odd harmonic 5, farther away, sits closer to
        # it; harmonics 6 and 7 owe nothing more.
        self.assertAlmostEqual(
            rows[4]["residue_above_floor_db"], -7.3628, places=4)
        self.assertAlmostEqual(
            rows[5]["residue_above_floor_db"], -1.365, places=4)
        self.assertGreater(rows[5]["sigma_multiplier"],
                           rows[4]["sigma_multiplier"])
        self.assertAlmostEqual(
            rows[6]["extra_rejection_still_owed_db"], 0.0, places=4)
        self.assertAlmostEqual(
            rows[7]["extra_rejection_still_owed_db"], 0.0, places=4)
        # Second-harmonic relative amplitude is exactly
        # sin(pi*delta): assumed delta 0.001/0.01/0.05.
        duty = {r["assumed_duty_cycle_error"]: r
                for r in result["duty_cycle_rows"]}
        self.assertAlmostEqual(
            duty[0.001]["second_harmonic_relative_amplitude"],
            0.003142, places=6)
        self.assertAlmostEqual(
            duty[0.01]["second_harmonic_relative_amplitude"],
            0.031411, places=6)
        self.assertAlmostEqual(
            duty[0.05]["conversion_rejection_db"], 16.1134, places=4)
        self.assertAlmostEqual(
            duty[0.05]["residue_above_floor_db"], 44.7522, places=4)
        # Inverted: residue an assumed 10 dB below the assumed
        # floor needs about 94.9649 dB total; assumed extra
        # harmonic rejection of 20 dB still leaves the third
        # harmonic over the floor, 40 dB puts it below.
        self.assertAlmostEqual(
            result["required_total_rejection_db"], 94.9649, places=4)
        self.assertAlmostEqual(
            rows[2]["extra_rejection_still_owed_db"], 40.8071,
            places=4)
        self.assertAlmostEqual(
            rows[3]["extra_rejection_still_owed_db"], 37.2233,
            places=4)
        extra = {r["assumed_extra_harmonic_rejection_db"]: r
                 for r in result["extra_rejection_rows"]}
        self.assertAlmostEqual(
            extra[20.0]["residue_above_floor_db"], 7.2233, places=4)
        self.assertAlmostEqual(
            extra[40.0]["sigma_multiplier"], 1.026042, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_lo_harmonic_sensitivity(
                assumed_harmonics=(1,))
        with self.assertRaises(ValueError):
            eloran_receiver_lo_harmonic_sensitivity(
                assumed_duty_cycle_error=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_lo_harmonic_sensitivity(
                assumed_extra_harmonic_rejections_db=(-1.0,))



    def test_receiver_supply_ripple_transmits(self):
        result = eloran_receiver_supply_ripple_sensitivity()
        rows = {r["assumed_ripple_frequency_hz"]: r
                for r in result["ripple_rows"]}
        # Assumed ripple 0.01 V peak, assumed LO pushing
        # 1,000 Hz/V (deviation 10 Hz), assumed neighbour
        # -40 dBm one ripple frequency away, assumed preselector
        # order 4 half-width 50,000 Hz, assumed floor
        # -124.9649 dBm. Beta falls as 1/f_ripple: slow ripple
        # is the expensive kind per volt.
        self.assertAlmostEqual(
            rows[100.0]["modulation_index_beta"], 0.1, places=6)
        self.assertAlmostEqual(
            rows[100.0]["sideband_suppression_db"], 26.0097,
            places=4)
        self.assertAlmostEqual(
            rows[100.0]["residue_above_floor_db"], 58.9552,
            places=4)
        self.assertAlmostEqual(
            rows[100.0]["sigma_multiplier"], 886.663263, places=6)
        self.assertAlmostEqual(
            rows[100.0]["peak_timing_wobble_ns"], 159.1549,
            places=4)
        self.assertAlmostEqual(
            rows[10000.0]["sideband_suppression_db"], 66.0206,
            places=4)
        self.assertAlmostEqual(
            rows[10000.0]["residue_above_floor_db"], 18.9443,
            places=4)
        # Fast ripple pays both ways: beta 0.0001 and the
        # preselector finally pays 24.0993 dB at that offset.
        self.assertAlmostEqual(
            rows[100000.0]["preselect_attenuation_db"], 24.0993,
            places=4)
        self.assertAlmostEqual(
            rows[100000.0]["residue_above_floor_db"], -25.155,
            places=4)
        self.assertAlmostEqual(
            rows[100000.0]["sigma_multiplier"], 1.001525, places=6)
        # Exact Bessel, no small-beta shortcut: at assumed
        # 0.1 V peak and assumed 100 Hz ripple beta is 1 and
        # suppression reads 4.8054 dB, not the beta/2 reading
        # of 6.0206 dB.
        volts = {r["assumed_ripple_peak_volts"]: r
                 for r in result["volts_rows"]}
        self.assertAlmostEqual(
            volts[0.1]["modulation_index_beta"], 1.0, places=6)
        self.assertAlmostEqual(
            volts[0.1]["sideband_suppression_db"], 4.8054,
            places=4)
        self.assertAlmostEqual(
            volts[0.1]["small_beta_suppression_db"], 6.0206,
            places=4)
        self.assertAlmostEqual(
            volts[0.001]["residue_above_floor_db"], 38.9444,
            places=4)
        # Gain modulation does not improve with ripple
        # frequency: assumed 10 dB/V at assumed 0.01 V peak
        # suppresses only 44.7969 dB however fast the ripple.
        gain = {r["assumed_gain_sensitivity_db_per_volt"]: r
                for r in result["gain_rows"]}
        self.assertAlmostEqual(
            gain[10.0]["amplitude_modulation_index"], 0.011513,
            places=6)
        self.assertAlmostEqual(
            gain[10.0]["sideband_suppression_db"], 44.7969,
            places=4)
        self.assertAlmostEqual(
            gain[1.0]["residue_above_floor_db"], 20.168, places=4)
        # Inverted: residue an assumed 10 dB below the assumed
        # floor needs 94.9649 dB total; at assumed 100 Hz that
        # caps pushing at 0.3571 Hz/V for the assumed ripple,
        # at assumed 100,000 Hz at 5,724.6845 Hz/V.
        self.assertAlmostEqual(
            result["required_total_suppression_db"], 94.9649,
            places=4)
        budget = {r["assumed_ripple_frequency_hz"]: r
                  for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budget[100.0]["max_lo_pushing_hz_per_volt"], 0.3571,
            places=4)
        self.assertAlmostEqual(
            budget[100.0]["max_gain_sensitivity_db_per_volt"],
            0.031, places=4)
        self.assertAlmostEqual(
            budget[100000.0]["sideband_suppression_owed_db"],
            70.8656, places=4)
        self.assertAlmostEqual(
            budget[100000.0]["max_lo_pushing_hz_per_volt"],
            5724.6845, places=4)
        with self.assertRaises(ValueError):
            eloran_receiver_supply_ripple_sensitivity(
                assumed_ripple_frequencies_hz=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_supply_ripple_sensitivity(
                assumed_ripple_peak_volts=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_supply_ripple_sensitivity(
                assumed_gain_sensitivities_db_per_volt=(-1.0,))


    def test_receiver_common_mode_balance_is_a_budget(self):
        result = (
            eloran_receiver_common_mode_rejection_sensitivity())
        rows = {r["assumed_cmrr_db"]: r
                for r in result["cmrr_rows"]}
        # Assumed in-band common-mode interferer at -40 dBm, no
        # preselection credit, assumed floor -124.9649 dBm: a
        # rejection figure means nothing without the level it
        # must reject -- even an assumed 80 dB leaves the
        # residue above the floor.
        self.assertAlmostEqual(
            rows[60.0]["residue_above_floor_db"], 24.9649,
            places=4)
        self.assertAlmostEqual(
            rows[60.0]["sigma_multiplier"], 17.739287, places=6)
        self.assertAlmostEqual(
            rows[80.0]["residue_above_floor_db"], 4.9649,
            places=4)
        self.assertAlmostEqual(
            rows[100.0]["residue_above_floor_db"], -15.0351,
            places=4)
        self.assertAlmostEqual(
            rows[100.0]["sigma_multiplier"], 1.015563, places=6)
        # Exact leg-balance conversion 2*|g1-g2|/|g1+g2|:
        # amplitude imbalance alone converts at exactly eps,
        # phase imbalance alone at 2*tan(phi/2), and together
        # the weaker balance sets the conversion.
        imb = {(r["assumed_amplitude_imbalance"],
                r["assumed_phase_imbalance_deg"]): r
               for r in result["imbalance_rows"]}
        self.assertAlmostEqual(
            imb[(0.01, 0.0)]["cmrr_db"], 40.0, places=4)
        self.assertAlmostEqual(
            imb[(0.0, 1.0)]["cmrr_db"], 35.1622, places=4)
        self.assertAlmostEqual(
            imb[(0.01, 1.0)]["conversion_ratio"], 0.020115,
            places=6)
        self.assertAlmostEqual(
            imb[(0.01, 1.0)]["cmrr_db"], 33.9294, places=4)
        self.assertAlmostEqual(
            imb[(0.01, 1.0)]["residue_above_floor_db"], 51.0355,
            places=4)
        self.assertAlmostEqual(
            imb[(0.01, 1.0)]["sigma_multiplier"], 356.268396,
            places=6)
        # A delay mismatch is a phase imbalance growing with
        # frequency: an assumed 10 ns mismatch rejects
        # 64.0364 dB at an assumed 10,000 Hz but only
        # 24.0335 dB at an assumed 1,000,000 Hz.
        delay = {(r["assumed_delay_mismatch_ns"],
                  r["assumed_frequency_hz"]): r
                 for r in result["delay_rows"]}
        self.assertAlmostEqual(
            delay[(10.0, 10000.0)]["cmrr_db"], 64.0364,
            places=4)
        self.assertAlmostEqual(
            delay[(10.0, 100000.0)]["cmrr_db"], 44.0364,
            places=4)
        self.assertAlmostEqual(
            delay[(10.0, 1000000.0)]["cmrr_db"], 24.0335,
            places=4)
        self.assertAlmostEqual(
            delay[(100.0, 100000.0)]["residue_above_floor_db"],
            60.9314, places=4)
        # Inverted: residue an assumed 10 dB below the floor
        # needs 94.9649 dB of rejection, an amplitude balance
        # of about 0.0018 percent or a delay match of about
        # 0.028417 ns at the assumed 100,000 Hz carrier;
        # assumed attenuation of the common-mode level before
        # conversion buys the same decibels.
        self.assertAlmostEqual(
            result["required_cmrr_db"], 94.9649, places=4)
        budget = {r["assumed_pre_attenuation_db"]: r
                  for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budget[0.0]["max_delay_mismatch_ns_at_carrier"],
            0.028417, places=6)
        self.assertAlmostEqual(
            budget[40.0]["required_cmrr_db"], 54.9649, places=4)
        self.assertAlmostEqual(
            budget[40.0]["max_amplitude_imbalance"], 0.00178548,
            places=8)
        self.assertAlmostEqual(
            budget[40.0]["max_phase_imbalance_deg"], 0.1023,
            places=4)
        self.assertAlmostEqual(
            budget[60.0]["max_delay_mismatch_ns_at_carrier"],
            28.416797, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_common_mode_rejection_sensitivity(
                assumed_amplitude_imbalances=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_common_mode_rejection_sensitivity(
                assumed_phase_imbalances_deg=(180.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_common_mode_rejection_sensitivity(
                assumed_pre_attenuations_db=(-1.0,))

    def test_receiver_shielding_the_hole_is_the_shield(self):
        result = eloran_receiver_shielding_sensitivity()
        mat = {(r["assumed_material"],
                r["assumed_frequency_hz"]): r
               for r in result["material_rows"]}
        # Absorption only, no reflection credit: skin depth
        # sqrt(1/(pi*f*mu0*mu_r*sigma)), absorption
        # 8.6859*t/delta at an assumed 0.5 mm -- a nonmagnetic
        # high-conductivity wall absorbs little at an assumed
        # low carrier, and assumed permeability, not
        # conductivity alone, shortens the skin depth.
        self.assertAlmostEqual(
            mat[("nonmagnetic high-conductivity", 10000.0)]
            ["skin_depth_mm"], 0.660855, places=6)
        self.assertAlmostEqual(
            mat[("nonmagnetic high-conductivity", 10000.0)]
            ["absorption_db_at_assumed_thickness"], 6.5717,
            places=4)
        self.assertAlmostEqual(
            mat[("nonmagnetic high-conductivity", 100000.0)]
            ["absorption_db_at_assumed_thickness"], 20.7816,
            places=4)
        self.assertAlmostEqual(
            mat[("nonmagnetic high-conductivity", 1000000.0)]
            ["absorption_db_at_assumed_thickness"], 65.7171,
            places=4)
        self.assertAlmostEqual(
            mat[("magnetic moderate-conductivity", 100000.0)]
            ["absorption_db_at_assumed_thickness"], 86.2907,
            places=4)
        # A slot caps the enclosure: declared assumed model
        # 20*log10(lambda/(2*L)), 20 dB less per decade of
        # frequency or slot length.
        slot = {(r["assumed_frequency_hz"],
                 r["assumed_slot_length_m"]): r
                for r in result["slot_rows"]}
        self.assertAlmostEqual(
            slot[(100000.0, 0.1)]["slot_se_db"], 83.5158,
            places=4)
        self.assertAlmostEqual(
            slot[(1000000.0, 0.1)]["slot_se_db"], 63.5158,
            places=4)
        self.assertAlmostEqual(
            slot[(100000.0, 1.0)]["slot_se_db"], 63.5158,
            places=4)
        # Wall and aperture are parallel leakage paths whose
        # powers add: equal paths lose 3.0103 dB, and raising
        # the wall past the aperture buys almost nothing.
        leak = {(r["assumed_wall_se_db"],
                 r["assumed_aperture_se_db"]): r
                for r in result["leakage_rows"]}
        self.assertAlmostEqual(
            leak[(60.0, 60.0)]["effective_se_db"], 56.9897,
            places=4)
        self.assertAlmostEqual(
            leak[(120.0, 60.0)]["effective_se_db"], 60.0,
            places=4)
        self.assertAlmostEqual(
            leak[(120.0, 60.0)]["residue_above_floor_db"],
            24.9649, places=4)
        self.assertAlmostEqual(
            leak[(120.0, 60.0)]["sigma_multiplier"], 17.739295,
            places=6)
        self.assertAlmostEqual(
            leak[(95.0, 80.0)]["effective_se_db"], 79.8648,
            places=4)
        self.assertAlmostEqual(
            leak[(120.0, 100.0)]["residue_above_floor_db"],
            -14.9919, places=4)
        # Inverted: residue an assumed 10 dB below the assumed
        # floor against an assumed -40 dBm interferer needs
        # 94.9649 dB effective, and absorption alone at the
        # assumed 100,000 Hz carrier needs millimetres of
        # nonmagnetic wall against a fraction of a millimetre
        # of the assumed magnetic material.
        self.assertAlmostEqual(
            result["required_effective_se_db"], 94.9649,
            places=4)
        budget = {r["assumed_material"]: r
                  for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budget["nonmagnetic high-conductivity"]
            ["thickness_mm_for_required_absorption"], 2.284836,
            places=6)
        self.assertAlmostEqual(
            budget["nonmagnetic lower-conductivity"]
            ["thickness_mm_for_required_absorption"], 2.94127,
            places=6)
        self.assertAlmostEqual(
            budget["magnetic moderate-conductivity"]
            ["thickness_mm_for_required_absorption"], 0.550261,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_shielding_sensitivity(
                assumed_thickness_mm=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_shielding_sensitivity(
                assumed_materials=(("assumed", 0.0, 1.0),))
        with self.assertRaises(ValueError):
            eloran_receiver_shielding_sensitivity(
                assumed_aperture_se_db_cases=(-1.0,))

    def test_receiver_grounding_the_ground_is_a_conductor(self):
        result = eloran_receiver_grounding_sensitivity()
        shared = {(r["assumed_ground_current_a"],
                   r["assumed_shared_resistance_ohm"]): r
                  for r in result["shared_rows"]}
        # V = I*R into an assumed 50 ohm load: every decade of
        # assumed current or shared resistance is 20 dB, and
        # even an assumed microamp through an assumed ohm sits
        # far over the assumed floor.
        self.assertAlmostEqual(
            shared[(1e-6, 0.01)]["residue_above_floor_db"],
            -22.0248, places=4)
        self.assertAlmostEqual(
            shared[(1e-6, 1.0)]["residue_above_floor_db"],
            17.9752, places=4)
        self.assertAlmostEqual(
            shared[(1e-4, 0.1)]["residue_dbm"], -86.9897,
            places=4)
        self.assertAlmostEqual(
            shared[(1e-4, 0.1)]["sigma_multiplier"], 79.212662,
            places=6)
        self.assertAlmostEqual(
            shared[(1e-3, 10.0)]["residue_above_floor_db"],
            97.9752, places=4)
        # A lead is not its DC resistance: assumed 1 uH/m makes
        # reactance pass the assumed 0.1 ohm, so length and
        # frequency set the coupling at the assumed carrier.
        lead = {(r["assumed_lead_length_m"],
                 r["assumed_frequency_hz"]): r
                for r in result["lead_rows"]}
        self.assertAlmostEqual(
            lead[(0.1, 100000.0)]["lead_impedance_ohm"],
            0.118101, places=6)
        self.assertAlmostEqual(
            lead[(1.0, 100000.0)]["lead_impedance_ohm"],
            0.636227, places=6)
        self.assertAlmostEqual(
            lead[(10.0, 100000.0)]["lead_impedance_ohm"],
            6.283981, places=6)
        self.assertAlmostEqual(
            lead[(10.0, 100000.0)]["residue_above_floor_db"],
            73.9399, places=4)
        # Equal parallel paths divide resistance by count:
        # 20*log10(n) decibels, no more.
        par = {r["assumed_parallel_path_count"]: r
               for r in result["parallel_rows"]}
        self.assertAlmostEqual(
            par[2]["improvement_db_vs_single_path"], 6.0206,
            places=4)
        self.assertAlmostEqual(
            par[10]["residue_dbm_at_reference_current"],
            -86.9897, places=4)
        # Inverted: residue an assumed 10 dB below the assumed
        # floor caps I*|Z| at about 39.9 nV into the assumed
        # load, so allowed assumed current falls as 1/|Z|.
        self.assertAlmostEqual(
            result["max_coupled_voltage_v"], 3.992455e-8,
            delta=1e-13)
        budget = {r["assumed_shared_resistance_ohm"]: r
                  for r in result["budget_rows"]}
        self.assertAlmostEqual(
            budget[0.1]["max_ground_current_a"], 3.992455e-7,
            delta=1e-12)
        lead_budget = {r["assumed_lead_length_m"]: r
                       for r in result["lead_budget_rows"]}
        self.assertAlmostEqual(
            lead_budget[10.0]["max_ground_current_a"],
            6.353384e-9, delta=1e-14)
        with self.assertRaises(ValueError):
            eloran_receiver_grounding_sensitivity(
                assumed_ground_resistances_ohm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_grounding_sensitivity(
                assumed_lead_lengths_m=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_grounding_sensitivity(
                assumed_parallel_path_counts=(0,))



    def test_receiver_mismatch_the_echo_is_in_phase(self):
        result = eloran_receiver_mismatch_sensitivity()
        single = {r["assumed_vswr"]: r
                  for r in result["single_rows"]}
        # Gamma = (VSWR-1)/(VSWR+1): return loss sounds large
        # while mismatch loss stays small, so a power budget
        # forgives what a phase budget does not.
        self.assertAlmostEqual(
            single[1.5]["reflection_coefficient"], 0.2, places=6)
        self.assertAlmostEqual(
            single[1.5]["return_loss_db"], 13.9794, places=4)
        self.assertAlmostEqual(
            single[1.5]["mismatch_loss_db"], 0.177288, places=6)
        self.assertAlmostEqual(
            single[3.0]["mismatch_loss_db"], 1.249387, places=6)
        self.assertAlmostEqual(
            single[10.0]["reflected_power_fraction"], 0.669421,
            places=6)
        # Two facing mismatches re-reflect: ripple
        # 20*log10((1+G1*G2)/(1-G1*G2)), phase bound
        # asin(G1*G2) priced in ns and metres at the assumed
        # carrier.
        pair = {r["assumed_vswr_pair"]: r
                for r in result["pair_rows"]}
        self.assertAlmostEqual(
            pair[(1.5, 1.5)]["ripple_peak_to_peak_db"], 0.6952,
            places=4)
        self.assertAlmostEqual(
            pair[(1.5, 1.5)]["phase_error_bound_ns"], 63.679,
            places=3)
        self.assertAlmostEqual(
            pair[(2.0, 2.0)]["phase_error_bound_ns"], 177.2047,
            places=4)
        self.assertAlmostEqual(
            pair[(3.0, 3.0)]["phase_error_bound_m"], 120.5625,
            places=4)
        # Ripple period v/(2L): a short assumed cable hides a
        # fixed bias, a long one sweeps the ripple in-band.
        cable = {r["assumed_cable_length_m"]: r
                 for r in result["cable_rows"]}
        self.assertAlmostEqual(
            cable[1.0]["phase_sweep_across_band_deg"], 0.072,
            places=4)
        self.assertAlmostEqual(
            cable[1000.0]["phase_sweep_across_band_deg"], 72.0,
            places=4)
        # Inverted: an assumed 10 ns phase budget caps equal
        # VSWR near 1.1722, far tighter than an assumed 0.1 dB
        # mismatch-loss budget near 1.355361.
        self.assertAlmostEqual(
            result["max_gamma_product_for_phase_budget"], 0.006283,
            places=6)
        self.assertAlmostEqual(
            result["max_equal_vswr_for_phase_budget"], 1.172181,
            places=6)
        self.assertAlmostEqual(
            result["max_vswr_for_loss_budget"], 1.355361, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_mismatch_sensitivity(
                assumed_vswr_cases=(0.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_mismatch_sensitivity(
                assumed_cable_lengths_m=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_mismatch_sensitivity(
                assumed_phase_budget_ns=0.0)

    def test_receiver_self_desense_the_neighbour_is_inside(self):
        result = eloran_receiver_self_desense_sensitivity()
        iso = {r["assumed_total_isolation_db"]: r
               for r in result["isolation_rows"]}
        # Assumed 23 dBm transmitter, assumed floor
        # -124.9649 dBm: even an assumed 120 dB of total
        # isolation leaves residue about 27.9649 dB over.
        self.assertAlmostEqual(iso[80.0]["leakage_dbm"], -57.0,
                               places=4)
        self.assertAlmostEqual(iso[80.0]["over_floor_db"], 67.9649,
                               places=4)
        self.assertAlmostEqual(
            iso[120.0]["sigma_multiplier_if_continuous"],
            25.037541, places=6)
        # Inverted: residue an assumed 10 dB below the floor
        # needs about 157.9649 dB total; assumed preselection
        # buys its decibels one for one.
        self.assertAlmostEqual(
            result["required_total_isolation_db"], 157.9649,
            places=4)
        pre = {r["assumed_preselection_db"]: r
               for r in result["preselection_rows"]}
        self.assertAlmostEqual(
            pre[80.0]["required_remaining_isolation_db"], 77.9649,
            places=4)
        # Time pays what decibels cannot: blanking at assumed
        # duty 0.1 costs sigma about 1.054093, while unblanked
        # averaging buys only 10 dB.
        duty = {r["assumed_tx_duty_fraction"]: r
                for r in result["duty_rows"]}
        self.assertAlmostEqual(
            duty[0.10]["blanking_sigma_multiplier"], 1.054093,
            places=6)
        self.assertAlmostEqual(
            duty[0.50]["blanking_time_multiplier"], 2.0, places=6)
        self.assertAlmostEqual(
            duty[0.90]["blanking_loss_db"], 10.0, places=4)
        self.assertAlmostEqual(
            duty[0.10]["unblanked_average_reduction_db"], 10.0,
            places=4)
        # Recovery extends the blanked fraction:
        # rate*(burst + recovery).
        burst = {(r["assumed_burst_rate_hz"],
                  r["assumed_recovery_s"]): r
                 for r in result["burst_rows"]}
        self.assertAlmostEqual(
            burst[(100.0, 0.001)]["effective_blanked_fraction"],
            0.2, places=6)
        self.assertAlmostEqual(
            burst[(100.0, 0.004)]["sigma_multiplier"], 1.414214,
            places=6)
        self.assertAlmostEqual(
            result["max_blanked_fraction_for_sigma_budget"],
            0.173554, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_self_desense_sensitivity(
                assumed_isolation_db=(-1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_self_desense_sensitivity(
                assumed_tx_duty_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_self_desense_sensitivity(
                assumed_burst_cases=((1000.0, 0.001, 0.001),))


    def test_receiver_quantization_dither_noise_that_tells_truth(self):
        result = eloran_receiver_quantization_dither_sensitivity()
        dither = {r["dither"]: r for r in result["dither_rows"]}
        # Declared total error variances: none LSB^2/12, RPDF
        # LSB^2/6, TPDF LSB^2/4 -- penalties about 3.0103 and
        # 4.7712 dB against the ideal floor.
        self.assertAlmostEqual(
            dither["tpdf"]["total_error_variance_lsb2"], 0.25,
            places=6)
        self.assertAlmostEqual(
            dither["rpdf"]["penalty_vs_ideal_db"], 3.0103, places=4)
        self.assertAlmostEqual(
            dither["tpdf"]["penalty_vs_ideal_db"], 4.7712, places=4)
        self.assertAlmostEqual(
            dither["tpdf"]["sigma_lsb"], 0.5, places=6)
        bits = {r["assumed_bit_depth"]: r
                for r in result["bit_rows"]}
        # Assumed 12 bits: ideal about 74.0081 dB, TPDF-dithered
        # about 69.2369 dB.
        self.assertAlmostEqual(
            bits[12]["ideal_quantization_snr_db"], 74.0081, places=4)
        self.assertAlmostEqual(
            bits[12]["tpdf_dithered_snr_db"], 69.2369, places=4)
        # Undithered mid-tread: an assumed constant 0.25 LSB
        # reads exactly zero, a 100% error; dithered expectation
        # is the signal itself.
        sub = {r["assumed_signal_fraction_lsb"]: r
               for r in result["sub_lsb_rows"]}
        self.assertEqual(
            sub[0.25]["undithered_constant_reading_lsb"], 0.0)
        self.assertAlmostEqual(
            sub[0.25]["undithered_error_fraction_of_signal"], 1.0,
            places=6)
        self.assertAlmostEqual(
            sub[0.25]["dithered_expectation_lsb"], 0.25, places=6)
        # Averaging pays only once dithered: assumed 65,536
        # samples gain 8 bits, sigma about 0.001953 LSB; the
        # stuck undithered code gains nothing.
        avg = {r["assumed_average_count"]: r
               for r in result["average_rows"]}
        self.assertAlmostEqual(avg[65_536]["bits_gained"], 8.0,
                               places=6)
        self.assertAlmostEqual(avg[65_536]["tpdf_sigma_lsb"],
                               0.001953, places=6)
        self.assertEqual(
            avg[65_536]["undithered_stuck_bits_gained"], 0.0)
        # Oversampling: assumed ratio 16 buys about 12.0412 dB,
        # 2 bits, in band.
        osr = {r["assumed_oversampling_ratio"]: r
               for r in result["oversampling_rows"]}
        self.assertAlmostEqual(osr[16.0]["in_band_gain_db"],
                               12.0412, places=4)
        self.assertAlmostEqual(osr[256.0]["bits_gained"], 4.0,
                               places=6)
        # ENOB is SINAD in bits; assumed 70 dB is about
        # 11.33427 bits, and an assumed 12-bit ENOB target
        # requires about 74.0081 dB of SINAD.
        sinad = {r["assumed_sinad_db"]: r
                 for r in result["sinad_rows"]}
        self.assertAlmostEqual(sinad[70.0]["enob"], 11.33427,
                               places=5)
        self.assertAlmostEqual(
            result["required_sinad_db_for_enob_target"], 74.0081,
            places=4)
        # Independent sources add by power: an equal second
        # source costs 3.0103 dB, half a bit; 10 dB below costs
        # about 0.4139 dB.
        second = {r["assumed_second_source_below_db"]: r
                  for r in result["second_source_rows"]}
        self.assertAlmostEqual(second[0.0]["combined_loss_db"],
                               3.0103, places=4)
        self.assertAlmostEqual(second[0.0]["enob_loss_bits"], 0.5,
                               places=6)
        self.assertAlmostEqual(second[10.0]["combined_loss_db"],
                               0.4139, places=4)
        # Inverted: assumed 0.01 LSB resolution needs 2,500
        # TPDF samples; undithered, no count suffices.
        res = {r["assumed_resolution_target_lsb"]: r
               for r in result["resolution_rows"]}
        self.assertEqual(res[0.01]["tpdf_samples_required"], 2500)
        self.assertEqual(res[0.001]["tpdf_samples_required"], 250000)
        self.assertIsNone(res[0.01]["undithered_samples_required"])
        with self.assertRaises(ValueError):
            eloran_receiver_quantization_dither_sensitivity(
                assumed_bit_depths=(0,))
        with self.assertRaises(ValueError):
            eloran_receiver_quantization_dither_sensitivity(
                assumed_average_counts=(0,))
        with self.assertRaises(ValueError):
            eloran_receiver_quantization_dither_sensitivity(
                assumed_oversampling_ratios=(0.5,))

    def test_receiver_static_linearity_bent_staircase(self):
        result = eloran_receiver_static_linearity_sensitivity()
        inl = {r["assumed_inl_peak_lsb"]: r
               for r in result["inl_rows"]}
        # Declared reading: trustworthy step is the full error
        # band 2*INL, so assumed 12 bits with assumed INL of
        # 1/2/4 LSB are accurate to only 11/10/9 bits, and the
        # peak error bounds distortion against a full-scale
        # sine peak.
        self.assertAlmostEqual(
            inl[1.0]["accurate_bits_at_reference_depth"], 11.0,
            places=6)
        self.assertAlmostEqual(
            inl[4.0]["accurate_bits_at_reference_depth"], 9.0,
            places=6)
        self.assertAlmostEqual(
            inl[2.0]["peak_error_vs_full_scale_sine_db"],
            -60.206, places=4)
        # Averaging divides only the random part: assumed INL
        # bias of 2 LSB floors the total error at 2 LSB however
        # many samples are averaged.
        floor = inl[2.0]["error_floor_after_averaging_lsb"]
        self.assertAlmostEqual(floor["1"], 2.061553, places=6)
        self.assertAlmostEqual(floor["65536"], 2.000001, places=6)
        # DNL at or below -1 is a missing code; under the
        # declared Gaussian independent-code reading an assumed
        # sigma of 0.3 LSB expects about 1.757431 missing codes
        # among the assumed 4,096, sigma 0.2 about 0.001174.
        dnl = {r["assumed_dnl_sigma_lsb"]: r
               for r in result["dnl_rows"]}
        self.assertAlmostEqual(
            dnl[0.3]["expected_missing_codes_at_reference_depth"],
            1.757431, places=6)
        self.assertAlmostEqual(
            dnl[0.3]["probability_at_least_one_missing"],
            0.827578, places=6)
        self.assertAlmostEqual(
            dnl[0.2]["expected_missing_codes_at_reference_depth"],
            0.001174, places=6)
        # Two-point calibration removes gain and offset, not
        # INL: half an LSB at full scale needs gain held to
        # about 122.070312 ppm at assumed 12 bits, about
        # 7.629395 ppm at 16; an assumed 0.1% gain error is
        # 4.096 LSB at full scale at 12 bits.
        gain = {r["assumed_bit_depth"]: r
                for r in result["gain_rows"]}
        self.assertAlmostEqual(
            gain[12]["gain_ppm_for_half_lsb_at_full_scale"],
            122.070312, places=6)
        self.assertAlmostEqual(
            gain[16]["gain_ppm_for_half_lsb_at_full_scale"],
            7.629395, places=6)
        self.assertAlmostEqual(
            gain[12][
                "full_scale_error_lsb_at_assumed_0_1_percent_gain"],
            4.096, places=6)
        # Drift reopens what calibration closed: assumed
        # 10 ppm/K over an assumed 40 K swing is 400 ppm,
        # about 1.6384 LSB at full scale at assumed 12 bits.
        drift = {(r["assumed_gain_drift_ppm_per_k"],
                  r["assumed_temperature_swing_k"]): r
                 for r in result["drift_rows"]}
        self.assertAlmostEqual(
            drift[(10.0, 40.0)][
                "full_scale_error_lsb_at_reference_depth"],
            1.6384, places=6)
        # An amplitude bias at a zero crossing is a timing
        # bias: assumed 1 LSB of INL at the assumed carrier is
        # about 0.777124 ns at full scale but about 77.712375 ns
        # with the assumed signal 40 dB below full scale, so an
        # assumed 10 ns budget allows about 12.867964 LSB there
        # against only about 0.12868 LSB at the low level.
        timing = {r["assumed_signal_level_dbfs"]: r
                  for r in result["timing_rows"]}
        self.assertAlmostEqual(
            timing[0.0]["timing_bias_ns_per_inl_lsb"],
            0.777124, places=6)
        self.assertAlmostEqual(
            timing[-40.0]["timing_bias_ns_per_inl_lsb"],
            77.712375, places=6)
        self.assertAlmostEqual(
            timing[0.0]["max_inl_lsb_for_timing_budget"],
            12.867964, places=6)
        self.assertAlmostEqual(
            timing[-40.0]["max_inl_lsb_for_timing_budget"],
            0.12868, places=5)
        with self.assertRaises(ValueError):
            eloran_receiver_static_linearity_sensitivity(
                assumed_inl_peak_lsb=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_static_linearity_sensitivity(
                assumed_dnl_sigma_lsb=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_static_linearity_sensitivity(
                assumed_carrier_hz=0.0)


    def test_receiver_settling_memory_last_sample_lingers(self):
        result = eloran_receiver_settling_memory_sensitivity()
        settling = {r["assumed_bit_depth"]: r
                    for r in result["settling_rows"]}
        # Declared single-pole reading: half an LSB after a
        # full-scale step needs (N+1)*ln(2) time constants.
        self.assertAlmostEqual(
            settling[12]["time_constants_to_half_lsb"],
            9.010913, places=6)
        self.assertAlmostEqual(
            settling[16]["time_constants_to_half_lsb"],
            11.783502, places=6)
        cap = {r["assumed_capacitance_pf"]: r
               for r in result["capacitor_rows"]}
        # The capacitor trades errors: assumed 100 pF behind
        # an assumed 1,000 ohm source leaves about 27.598631
        # LSB of the previous sample after an assumed 500 ns,
        # while assumed 10 pF settles but droops about 0.2048
        # LSB in an assumed 1 us at assumed 1 nA and takes
        # about 20.48 LSB of assumed 0.1 pC injection.
        self.assertAlmostEqual(
            cap[100.0]["unsettled_full_scale_step_lsb"],
            27.598631, places=6)
        self.assertAlmostEqual(
            cap[10.0]["droop_lsb_in_hold"], 0.2048, places=6)
        self.assertAlmostEqual(
            cap[10.0]["charge_injection_lsb"], 20.48, places=6)
        self.assertAlmostEqual(
            cap[1.0]["sampled_thermal_noise_lsb"],
            0.12959, places=5)
        req = result["requirements"]
        # Half-LSB injection at the assumed charge wants
        # about 409.6 pF, which then caps the source near
        # 135.469411 ohm for the assumed acquisition.
        self.assertAlmostEqual(
            req["capacitance_pf_for_half_lsb_injection"],
            409.6, places=6)
        self.assertAlmostEqual(
            req["max_source_ohm_at_that_capacitance"],
            135.469411, places=3)
        # Slew is an arrival limit: the assumed carrier at
        # full scale demands about 0.628319 V/us, above an
        # assumed 0.5 V/us stage whose full-power bandwidth
        # sits below the carrier.
        self.assertAlmostEqual(
            req["required_slew_v_per_us_at_carrier"],
            0.628319, places=6)
        slew = {r["assumed_slew_rate_v_per_us"]: r
                for r in result["slew_rows"]}
        self.assertAlmostEqual(
            slew[0.5]["full_power_bandwidth_hz"],
            79577.471546, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_settling_memory_sensitivity(
                assumed_capacitances_pf=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_settling_memory_sensitivity(
                assumed_acquisition_s=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_settling_memory_sensitivity(
                assumed_slew_rates_v_per_us=(0.0,))


    def test_receiver_reference_ruler_breathes(self):
        result = eloran_receiver_reference_sensitivity()
        scale = {r["assumed_bit_depth"]: r
                 for r in result["scale_rows"]}
        # Multiplicative error: half an LSB at full scale is
        # about 122.070312 ppm at assumed 12 bits, only about
        # 7.629395 ppm at assumed 16.
        self.assertAlmostEqual(
            scale[12]["half_lsb_at_full_scale_ppm"],
            122.070312, places=6)
        self.assertAlmostEqual(
            scale[16]["half_lsb_at_full_scale_ppm"],
            7.629395, places=6)
        self.assertAlmostEqual(
            scale[12][
                "max_drift_ppm_per_k_for_half_lsb_over_excursion"],
            3.051758, places=6)
        drift = {r["assumed_drift_ppm_per_k"]: r
                 for r in result["drift_rows"]}
        # Assumed 25 ppm/K over assumed 40 K is 1,000 ppm:
        # about 4.096 LSB at full scale, about 0.04096 LSB at
        # assumed -40 dBFS, and about 30 ns of envelope timing
        # under the declared assumed 30 us reading.
        self.assertAlmostEqual(
            drift[25.0]["total_ppm_over_excursion"], 1000.0,
            places=6)
        self.assertAlmostEqual(
            drift[25.0]["full_scale_error_lsb"], 4.096, places=6)
        self.assertAlmostEqual(
            drift[25.0]["error_lsb_by_level_dbfs"]["-40.0"],
            0.04096, places=6)
        self.assertAlmostEqual(
            drift[25.0]["envelope_timing_shift_ns"], 30.0,
            places=6)
        self.assertAlmostEqual(
            result["requirements"]["max_ppm_for_timing_budget"],
            333.333333, places=6)
        noise = {r["assumed_noise_uv_rms"]: r
                 for r in result["noise_rows"]}
        # Assumed 50 uV rms on assumed 2 V is 25 ppm rms,
        # about 0.1024 LSB rms at full scale -- common gain
        # noise, not divided by averaging samples.
        self.assertAlmostEqual(
            noise[50.0]["full_scale_error_lsb_rms"], 0.1024,
            places=6)
        load = {r["assumed_output_impedance_ohm"]: r
                for r in result["load_rows"]}
        # Assumed 1 mA behind assumed 0.1 ohm dips about
        # 100 uV, about 0.2048 LSB at full scale.
        self.assertAlmostEqual(
            load[0.1]["dip_uv_for_load_step"], 100.0, places=6)
        self.assertAlmostEqual(
            load[0.1]["full_scale_error_lsb"], 0.2048, places=6)
        kick = {r["assumed_kickback_charge_pc"]: r
                for r in result["kickback_rows"]}
        # Assumed 100 pC on assumed 0.1 uF dips about 2.048
        # LSB at full scale; assumed 10 uF leaves 0.02048.
        self.assertAlmostEqual(
            kick[100.0][
                "full_scale_error_lsb_by_decoupling_uf"]["0.1"],
            2.048, places=6)
        self.assertAlmostEqual(
            kick[100.0][
                "full_scale_error_lsb_by_decoupling_uf"]["10.0"],
            0.02048, places=6)
        long_term = {r["assumed_long_term_ppm_per_1000h"]: r
                     for r in result["long_term_rows"]}
        # Assumed 50 ppm per 1,000 h is about 438 ppm in an
        # assumed year, about 1.794048 LSB at full scale.
        self.assertAlmostEqual(
            long_term[50.0]["total_ppm_by_years"]["1.0"], 438.0,
            places=6)
        self.assertAlmostEqual(
            long_term[50.0][
                "full_scale_error_lsb_by_years"]["10.0"],
            17.94048, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_reference_sensitivity(
                assumed_decoupling_uf=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_reference_sensitivity(
                assumed_temperature_excursion_k=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_reference_sensitivity(
                assumed_noise_uv_rms=(-1.0,))

    def test_receiver_digital_interface_ones_are_analogue(self):
        result = eloran_receiver_digital_interface_sensitivity()
        thresholds = {r["assumed_supply_v"]: r
                      for r in result["threshold_rows"]}
        # Declared reading VIH/VIL at 0.7/0.3 of supply, outputs
        # an assumed 0.1 V short of the rails: at assumed 3.3 V
        # the forbidden band is about 1.32 V and each noise
        # margin about 0.89 V.
        self.assertAlmostEqual(
            thresholds[3.3]["forbidden_band_v"], 1.32, places=6)
        self.assertAlmostEqual(
            thresholds[3.3]["high_noise_margin_v"], 0.89, places=6)
        self.assertAlmostEqual(
            thresholds[1.8]["high_noise_margin_v"], 0.44, places=6)
        edges = {r["assumed_slew_v_per_ns"]: r
                 for r in result["edge_rows"]}
        # Slow edges linger undecided and turn assumed 50 mV of
        # noise into timing jitter noise/slew.
        self.assertAlmostEqual(
            edges[0.01]["forbidden_band_crossing_ns"], 132.0,
            places=6)
        self.assertAlmostEqual(
            edges[0.01]["noise_timing_jitter_ns"], 5.0, places=6)
        self.assertAlmostEqual(
            edges[10.0]["noise_timing_jitter_ns"], 0.005, places=6)
        self.assertAlmostEqual(
            edges[0.1]["hysteresis_crossing_shift_ns"], 1.0,
            places=6)
        bounce = {r["assumed_switching_outputs"]: r
                  for r in result["bounce_rows"]}
        # Assumed 5 nH, 20 mA in 2 ns: one output lifts ground
        # about 0.05 V, an assumed sixteen about 0.8 V -- most
        # of the assumed 0.89 V margin.
        self.assertAlmostEqual(
            bounce[1]["ground_bounce_v"], 0.05, places=6)
        self.assertAlmostEqual(
            bounce[16]["ground_bounce_v"], 0.8, places=6)
        self.assertAlmostEqual(
            bounce[16]["share_of_reference_margin"], 0.898876,
            places=6)
        rc = {r["assumed_source_resistance_ohm"]: r
              for r in result["rc_rows"]}
        # Assumed 1,000 ohm into assumed 10 pF: tau 10 ns,
        # threshold delay about 6.931472 ns, rise 22 ns.
        self.assertAlmostEqual(rc[1000.0]["tau_ns"], 10.0, places=6)
        self.assertAlmostEqual(
            rc[1000.0]["threshold_delay_ns"], 6.931472, places=6)
        self.assertAlmostEqual(
            rc[1000.0]["rise_10_90_ns"], 22.0, places=6)
        levels = {r["assumed_driver_supply_v"]: r
                  for r in result["level_rows"]}
        # An assumed 1.8 V output high never reaches the assumed
        # 3.3 V VIH: margin about -0.61 V.
        self.assertAlmostEqual(
            levels[1.8]["margin_against_reference_vih_v"], -0.61,
            places=6)
        meta = {r["assumed_resolution_time_ns"]: r
                for r in result["metastability_rows"]}
        # Declared model: no resolution time fails about once a
        # second; an assumed 1 ns to resolve gives MTBF about
        # 15.373957 years at assumed tau 50 ps.
        self.assertAlmostEqual(
            meta[0.0]["failure_rate_per_s"], 1.0, places=6)
        self.assertAlmostEqual(
            meta[1.0]["mtbf_years"], 15.373957, places=6)
        required = {r["assumed_tau_ps"]: r
                    for r in result["required_rows"]}
        self.assertAlmostEqual(
            required[50.0][
                "required_resolution_ns_for_target_mtbf"],
            0.978496, places=6)
        self.assertAlmostEqual(
            required[200.0][
                "required_resolution_ns_for_target_mtbf"],
            3.913982, places=6)
        pulses = {r["assumed_pulse_width_ns"]: r
                  for r in result["pulse_rows"]}
        # Assumed 100 ns receiving period: narrower pulses can
        # fall entirely between samples.
        self.assertAlmostEqual(
            pulses[10.0]["miss_probability"], 0.9, places=6)
        self.assertAlmostEqual(
            pulses[90.0]["miss_probability"], 0.1, places=6)
        self.assertAlmostEqual(
            pulses[100.0]["miss_probability"], 0.0, places=6)
        pullups = {r["assumed_pullup_ohm"]: r
                   for r in result["pullup_rows"]}
        # The pull-up that saves power spends edge rate and
        # margin: assumed 100,000 ohm, tau 1,000 ns, leakage
        # drop about 0.1 V at assumed 1 uA.
        self.assertAlmostEqual(
            pullups[100000.0]["tau_ns"], 1000.0, places=6)
        self.assertAlmostEqual(
            pullups[100000.0]["held_low_dissipation_mw"], 0.1089,
            places=6)
        self.assertAlmostEqual(
            pullups[100000.0]["leakage_drop_v"], 0.1, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_digital_interface_sensitivity(
                assumed_edge_slews_v_per_ns=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_digital_interface_sensitivity(
                assumed_vih_fraction=0.3, assumed_vil_fraction=0.7)
        with self.assertRaises(ValueError):
            eloran_receiver_digital_interface_sensitivity(
                assumed_metastability_taus_ps=(0.0,))

    def test_receiver_thermal_heat_is_a_drift_budget(self):
        result = eloran_receiver_thermal_sensitivity()
        junctions = {(r["assumed_ambient_c"], r["assumed_power_w"],
                      r["assumed_theta_c_per_w"]): r
                     for r in result["junction_rows"]}
        self.assertAlmostEqual(
            junctions[(25.0, 2.0, 50.0)]["junction_c"], 125.0,
            places=6)
        self.assertAlmostEqual(
            junctions[(55.0, 1.0, 20.0)]["junction_c"], 75.0,
            places=6)
        self.assertAlmostEqual(
            junctions[(55.0, 1.0, 100.0)]["margin_to_max_c"], -30.0,
            places=6)
        allowed = {r["assumed_ambient_c"]: r
                   for r in result["allowed_rows"]}
        self.assertAlmostEqual(
            allowed[55.0]["allowed_power_w_at_reference_theta"],
            1.4, places=6)
        self.assertAlmostEqual(
            allowed[70.0]["allowed_power_w_at_reference_theta"],
            1.1, places=6)
        life = {r["assumed_junction_c"]: r
                for r in result["lifetime_rows"]}
        self.assertAlmostEqual(
            life[45.0]["life_factor_vs_reference"], 4.0, places=6)
        self.assertAlmostEqual(
            life[105.0]["life_factor_vs_reference"], 0.0625,
            places=6)
        drift = {r["assumed_junction_c"]: r
                 for r in result["drift_rows"]}
        self.assertAlmostEqual(drift[105.0]["drift_ppm"], 2000.0,
                               places=6)
        self.assertAlmostEqual(
            drift[105.0]["envelope_timing_ns"], 60.0, places=6)
        self.assertAlmostEqual(
            result["requirements"][
                "allowed_excursion_k_for_envelope_budget"],
            13.333333, places=6)
        warmup = {r["assumed_thermal_capacitance_j_per_k"]: r
                  for r in result["warmup_rows"]}
        self.assertAlmostEqual(warmup[10.0]["thermal_tau_s"], 500.0,
                               places=6)
        self.assertAlmostEqual(
            warmup[10.0]["time_to_90_percent_s"], 1151.292546,
            places=6)
        gradients = {r["assumed_gradient_k"]: r
                     for r in result["gradient_rows"]}
        self.assertAlmostEqual(
            gradients[5.0]["differential_envelope_timing_ns"], 3.75,
            places=6)
        enclosure = {r["assumed_total_power_w"]: r
                     for r in result["enclosure_rows"]}
        self.assertAlmostEqual(
            enclosure[10.0]["internal_ambient_c_theta_0"], 75.0,
            places=6)
        self.assertAlmostEqual(
            enclosure[20.0]["internal_rise_k_theta_1"], 100.0,
            places=6)
        capacitors = {r["assumed_temperature_c"]: r
                      for r in result["capacitor_rows"]}
        self.assertAlmostEqual(
            capacitors[85.0]["life_hours"], 20000.0, places=6)
        self.assertAlmostEqual(
            capacitors[105.0]["life_years"], 0.570386, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_sensitivity(
                assumed_junction_cases=((25.0, 1.0, 0.0),))
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_sensitivity(
                assumed_thermal_capacitances_j_per_k=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_sensitivity(
                assumed_ambients_c=(125.0,))

    def test_receiver_power_integrity_sag_is_a_reset(self):
        result = eloran_receiver_power_integrity_sensitivity()
        sag = {r["assumed_load_current_a"]: r
               for r in result["sag_rows"]}
        self.assertAlmostEqual(sag[0.5]["rail_v"], 3.2, places=6)
        self.assertAlmostEqual(sag[2.0]["rail_v"], 2.9, places=6)
        self.assertAlmostEqual(
            sag[2.0]["margin_remaining_v"], -0.1, places=6)
        self.assertAlmostEqual(
            sag[0.1]["max_source_resistance_ohm"], 3.0, places=6)
        holdup = {r["assumed_capacitance_f"]: r
                  for r in result["holdup_rows"]}
        self.assertAlmostEqual(
            holdup[10000e-6]["holdup_ms"], 6.0, places=6)
        self.assertAlmostEqual(
            holdup[100000e-6]["holdup_ms"], 60.0, places=6)
        required = {r["assumed_holdup_time_s"]: r
                    for r in result["required_capacitance_rows"]}
        self.assertAlmostEqual(
            required[1.0]["required_capacitance_f"], 1.666667,
            places=6)
        esr = {r["assumed_esr_ohm"]: r for r in result["esr_rows"]}
        self.assertAlmostEqual(
            esr[1.0]["instant_drop_v"], 0.5, places=6)
        self.assertAlmostEqual(
            esr[1.0]["margin_remaining_v"], -0.2, places=6)
        inrush = {r["assumed_resistance_ohm"]: r
                  for r in result["inrush_rows"]}
        self.assertAlmostEqual(
            inrush[0.1]["peak_current_a"], 33.0, places=6)
        self.assertAlmostEqual(
            inrush[0.1]["i_squared_t_a2s"], 0.5445, places=6)
        self.assertAlmostEqual(
            inrush[10.0]["tau_ms"], 100.0, places=6)
        linear = {r["assumed_input_v"]: r
                  for r in result["linear_rows"]}
        self.assertAlmostEqual(
            linear[12.0]["dissipation_w"], 4.35, places=6)
        self.assertAlmostEqual(
            linear[5.0]["efficiency_percent"], 66.0, places=6)
        switching = {r["assumed_efficiency"]: r
                     for r in result["switching_rows"]}
        self.assertAlmostEqual(
            switching[0.85]["loss_w"], 0.291176, places=6)
        headroom = {r["assumed_source_v"]: r
                    for r in result["headroom_rows"]}
        self.assertAlmostEqual(
            headroom[3.7]["headroom_beyond_dropout_v"], 0.1,
            places=6)
        self.assertAlmostEqual(
            headroom[3.2]["headroom_beyond_dropout_v"], -0.4,
            places=6)
        constant_power = {r["assumed_voltage_v"]: r
                          for r in result["constant_power_rows"]}
        self.assertAlmostEqual(
            constant_power[0.5]["current_a"], 3.3, places=6)
        triggers = {r["assumed_sag_amplitude_v"]: r
                    for r in result["sag_trigger_rows"]}
        self.assertFalse(triggers[0.15]["exceeds_hysteresis"])
        self.assertTrue(triggers[0.3]["exceeds_hysteresis"])
        interruptions = {
            r["assumed_interruptions_per_day"]: r
            for r in result["interruption_rows"]}
        self.assertAlmostEqual(
            interruptions[100.0]["availability_percent"],
            98.599537, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["min_source_v_stacked"], 4.05, places=6)
        self.assertAlmostEqual(
            requirements["min_voltage_at_current_limit_v"], 1.65,
            places=6)
        self.assertAlmostEqual(
            requirements["reboot_to_bulk_usable_ratio"],
            349.206349, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_power_integrity_sensitivity(
                assumed_min_operating_v=3.3)
        with self.assertRaises(ValueError):
            eloran_receiver_power_integrity_sensitivity(
                assumed_switching_efficiencies=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_power_integrity_sensitivity(
                assumed_brownout_rising_v=2.9)

    def test_receiver_esd_clamp_is_a_load_too(self):
        result = eloran_receiver_esd_protection_sensitivity()
        strikes = {r["assumed_strike_v"]: r
                   for r in result["strike_rows"]}
        self.assertAlmostEqual(
            strikes[2000.0]["peak_current_a"], 1.333333, places=6)
        self.assertAlmostEqual(
            strikes[2000.0]["energy_mj"], 0.2, places=6)
        self.assertAlmostEqual(
            strikes[4000.0]["energy_mj"], 0.8, places=6)
        self.assertAlmostEqual(strikes[500.0]["tau_ns"], 150.0, places=6)
        sharing = {r["assumed_input_capacitance_f"]: r
                   for r in result["sharing_rows"]}
        self.assertAlmostEqual(
            sharing[10e-12]["shared_voltage_v"], 1818.181818, places=6)
        clamp = {r["assumed_dynamic_resistance_ohm"]: r
                 for r in result["clamp_rows"]}
        self.assertAlmostEqual(
            clamp[1.0]["residual_voltage_v"], 6.329114, places=6)
        self.assertAlmostEqual(
            clamp[10.0]["residual_voltage_v"], 18.211921, places=6)
        low = {r["assumed_dynamic_resistance_ohm"]: r
               for r in result["low_impedance_rows"]}
        self.assertAlmostEqual(
            low[0.5]["residual_voltage_v"], 104.0, places=6)
        self.assertAlmostEqual(
            low[5.0]["residual_voltage_v"], 358.571429, places=6)
        series = {r["assumed_series_resistance_ohm"]: r
                  for r in result["series_rows"]}
        self.assertAlmostEqual(
            series[10000.0]["clamp_current_a"], 0.173478, places=6)
        self.assertAlmostEqual(
            series[10000.0]["signal_attenuation"], 0.909091, places=6)
        self.assertAlmostEqual(
            series[100000.0]["johnson_noise_uv"], 5.659599, places=6)
        caps = {r["assumed_protection_capacitance_f"]: r
                for r in result["capacitance_rows"]}
        self.assertAlmostEqual(caps[10e-12]["detune_ppm"], -5000.0,
                               places=6)
        self.assertAlmostEqual(caps[100e-12]["detune_hz"], -5000.0,
                               places=6)
        leakage = {r["assumed_leakage_a"]: r
                   for r in result["leakage_rows"]}
        self.assertAlmostEqual(
            leakage[1e-8]["offset_at_max_source_mv"], 1.0, places=6)
        self.assertAlmostEqual(
            leakage[1e-6]["offset_to_signal_ratio"], 10000.0, places=6)
        self.assertAlmostEqual(
            leakage[1e-8]["shot_noise_nv"], 0.008005, places=6)
        offsets = {r["assumed_source_resistance_ohm"]: r
                   for r in result["source_offset_rows"]}
        self.assertAlmostEqual(offsets[50.0]["offset_uv"], 0.5, places=6)
        self.assertAlmostEqual(
            offsets[100000.0]["offset_uv"], 1000.0, places=6)
        bounce = {r["assumed_ground_inductance_h"]: r
                  for r in result["bounce_rows"]}
        self.assertAlmostEqual(
            bounce[5e-9]["bounce_v_rise_1e-09s"], 6.666667, places=6)
        self.assertAlmostEqual(
            bounce[10e-9]["bounce_v_rise_1e-08s"], 1.333333, places=6)
        required = {r["assumed_clamp_current_limit_a"]: r
                    for r in result["required_series_rows"]}
        self.assertAlmostEqual(
            required[0.1]["required_series_resistance_ohm"], 18450.0,
            places=6)
        self.assertAlmostEqual(
            required[0.01]["signal_attenuation"], 0.33557, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["max_dynamic_resistance_ohm"], 1.505268,
            places=6)
        self.assertAlmostEqual(
            requirements["max_protection_capacitance_pf"], 0.2, places=6)
        self.assertAlmostEqual(
            requirements["max_leakage_pa"], 10.0, places=6)
        self.assertAlmostEqual(
            requirements["clamp_energy_uj"], 0.9975, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_esd_protection_sensitivity(
                assumed_reference_strike_v=5.0)
        with self.assertRaises(ValueError):
            eloran_receiver_esd_protection_sensitivity(
                assumed_residual_limit_v=5.0)
        with self.assertRaises(ValueError):
            eloran_receiver_esd_protection_sensitivity(
                assumed_source_capacitance_f=0.0)

    def test_receiver_connector_contact_ages(self):
        result = eloran_receiver_connector_sensitivity()
        contact = {r["assumed_contact_resistance_ohm"]: r
                   for r in result["contact_rows"]}
        self.assertAlmostEqual(contact[1.0]["attenuation"], 0.990099,
                               places=6)
        self.assertAlmostEqual(contact[10.0]["loss_db"], 0.827854,
                               places=6)
        self.assertAlmostEqual(contact[100.0]["loss_db"], 6.0206,
                               places=6)
        self.assertAlmostEqual(contact[0.1]["johnson_noise_nv"],
                               5.659599, places=6)
        power = {(r["assumed_current_a"],
                  r["assumed_contact_resistance_ohm"]): r
                 for r in result["power_rows"]}
        self.assertAlmostEqual(power[(2.0, 0.1)]["drop_mv"], 200.0,
                               places=6)
        self.assertAlmostEqual(power[(2.0, 1.0)]["heating_mw"], 4000.0,
                               places=6)
        self.assertAlmostEqual(power[(0.5, 0.01)]["drop_mv"], 5.0,
                               places=6)
        fluctuation = {r["assumed_fluctuation_ohm"]: r
                       for r in result["fluctuation_rows"]}
        self.assertAlmostEqual(fluctuation[0.1]["sideband_dbc"],
                               -66.0206, places=6)
        self.assertAlmostEqual(fluctuation[1.0]["modulation_depth"],
                               0.01, places=6)
        dropout = {r["assumed_dropout_fraction"]: r
                   for r in result["dropout_rows"]}
        self.assertAlmostEqual(dropout[0.1]["sigma_multiplier"],
                               1.054093, places=6)
        self.assertAlmostEqual(dropout[0.9]["sigma_multiplier"],
                               3.162278, places=6)
        burst = {r["assumed_burst_duration_s"]: r
                 for r in result["burst_rows"]}
        self.assertAlmostEqual(burst[1.0]["groups_spanned"], 10.0,
                               places=6)
        thermo = {r["assumed_seebeck_uv_per_k"]: r
                  for r in result["thermoelectric_rows"]}
        self.assertAlmostEqual(thermo[10.0]["offset_uv_delta_t_5k"],
                               50.0, places=6)
        self.assertAlmostEqual(
            thermo[40.0]["offset_to_signal_at_reference_delta_t"],
            20.0, places=6)
        shunt = {r["assumed_shunt_resistance_ohm"]: r
                 for r in result["shunt_rows"]}
        self.assertAlmostEqual(shunt[100000.0]["relative_attenuation"],
                               0.666667, places=6)
        self.assertAlmostEqual(shunt[1000.0]["relative_attenuation"],
                               0.019608, places=6)
        wear = {r["assumed_target_ohm"]: r for r in result["wear_rows"]}
        self.assertAlmostEqual(wear[0.025]["cycles_to_target"], 15.0,
                               places=6)
        self.assertAlmostEqual(wear[1.0]["cycles_to_target"], 990.0,
                               places=6)
        loss = {r["assumed_loss_budget_db"]: r
                for r in result["loss_budget_rows"]}
        self.assertAlmostEqual(loss[0.1]["max_contact_resistance_ohm"],
                               1.157945, places=6)
        self.assertAlmostEqual(loss[1.0]["max_contact_resistance_ohm"],
                               12.201845, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(requirements["max_contact_for_drop_ohm"],
                               0.025, places=6)
        self.assertAlmostEqual(
            requirements["drop_to_loss_budget_ratio"], 46.3178,
            places=6)
        self.assertAlmostEqual(requirements["max_dropout_fraction"],
                               0.173554, places=6)
        self.assertAlmostEqual(requirements["max_delta_t_k"], 0.1,
                               places=6)
        self.assertAlmostEqual(requirements["min_shunt_resistance_ohm"],
                               4950000.0, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_connector_sensitivity(
                assumed_sigma_budget=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_connector_sensitivity(
                assumed_dropout_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_connector_sensitivity(
                assumed_wear_targets_ohm=(0.01,))

    def test_receiver_cable_is_a_delay_line(self):
        result = eloran_receiver_cable_sensitivity()
        delay = {r["assumed_length_m"]: r for r in result["delay_rows"]}
        self.assertAlmostEqual(delay[30.0]["delay_ns"], 151.620043,
                               places=6)
        self.assertAlmostEqual(delay[100.0]["phase_degrees"], 18.194405,
                               places=6)
        self.assertAlmostEqual(delay[10.0]["apparent_range_m"], 15.151515,
                               places=6)
        velocity = {r["assumed_velocity_factor"]: r
                    for r in result["velocity_rows"]}
        self.assertAlmostEqual(velocity[0.8]["delay_ns"], 125.086536,
                               places=6)
        attenuation = {r["assumed_attenuation_db_per_m"]: r
                       for r in result["attenuation_rows"]}
        self.assertAlmostEqual(attenuation[0.05]["loss_db_100m"], 5.0,
                               places=6)
        self.assertAlmostEqual(
            attenuation[0.01]["voltage_factor_longest"], 0.891251,
            places=6)
        frequency = {r["assumed_frequency_hz"]: r
                     for r in result["frequency_rows"]}
        self.assertAlmostEqual(frequency[1000000.0]["loss_db"], 0.948683,
                               places=6)
        capacitance = {r["assumed_length_m"]: r
                       for r in result["capacitance_rows"]}
        self.assertAlmostEqual(capacitance[10.0]["pole_hz"], 1591.549431,
                               places=6)
        self.assertAlmostEqual(capacitance[30.0]["attenuation"], 0.005305,
                               places=6)
        source = {r["assumed_source_resistance_ohm"]: r
                  for r in result["source_rows"]}
        self.assertAlmostEqual(source[50.0]["attenuation"], 0.999507,
                               places=6)
        self.assertAlmostEqual(source[100000.0]["attenuation"], 0.015913,
                               places=6)
        temperature = {r["assumed_delay_tempco_ppm_per_k"]: r
                       for r in result["temperature_rows"]}
        self.assertAlmostEqual(temperature[200.0]["drift_ns"], 1.21296,
                               places=6)
        strain = {r["assumed_strain_fraction"]: r
                  for r in result["strain_rows"]}
        self.assertAlmostEqual(strain[0.01]["delay_change_ns"], 1.5162,
                               places=6)
        water = {r["assumed_capacitance_increase_fraction"]: r
                 for r in result["water_rows"]}
        self.assertAlmostEqual(water[0.2]["extra_delay_ns"], 14.471392,
                               places=6)
        dc = {(r["assumed_dc_resistance_ohm_per_m"],
               r["assumed_length_m"], r["assumed_current_a"]): r
              for r in result["dc_rows"]}
        self.assertAlmostEqual(dc[(0.1, 100.0, 0.1)]["drop_mv"], 2000.0,
                               places=6)
        delay_budget = {r["assumed_delay_budget_ns"]: r
                        for r in result["delay_budget_rows"]}
        self.assertAlmostEqual(delay_budget[10.0]["max_length_m"],
                               1.97863, places=6)
        cap_budget = {r["assumed_attenuation_budget"]: r
                      for r in result["capacitance_budget_rows"]}
        self.assertAlmostEqual(cap_budget[0.99]["max_capacitance_pf"],
                               2.267835, places=6)
        self.assertAlmostEqual(cap_budget[0.99]["max_length_m"],
                               0.022678, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(requirements["velocity_factor_error_ns"],
                               26.533507, places=6)
        self.assertAlmostEqual(
            requirements["max_delay_tempco_ppm_per_k"], 164.885852,
            places=6)
        self.assertAlmostEqual(requirements["max_strain_fraction"],
                               0.006595, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_cable_sensitivity(
                assumed_velocity_factor=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_cable_sensitivity(
                assumed_attenuation_budgets=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_cable_sensitivity(
                assumed_lengths_m=(0.0,))

    def test_receiver_lightning_earth_lead_is_an_inductor(self):
        result = eloran_receiver_lightning_sensitivity()
        peak = {r["assumed_peak_current_a"]: r
                for r in result["peak_rows"]}
        self.assertAlmostEqual(peak[10000.0]["lead_volts_per_m"],
                               1000.0, places=6)
        self.assertAlmostEqual(peak[100000.0]["i2t_a2s"], 200000.0,
                               places=6)
        self.assertAlmostEqual(peak[50000.0]["charge_c"], 1.0,
                               places=6)
        rise = {r["assumed_rise_time_s"]: r for r in result["rise_rows"]}
        self.assertAlmostEqual(rise[1e-6]["lead_volts_per_m"], 10000.0,
                               places=6)
        self.assertAlmostEqual(rise[100e-6]["lead_volts_per_m"], 100.0,
                               places=6)
        lead = {r["assumed_lead_length_m"]: r
                for r in result["lead_rows"]}
        self.assertAlmostEqual(lead[0.1]["let_through_v"], 700.0,
                               places=6)
        self.assertAlmostEqual(lead[10.0]["let_through_v"], 10600.0,
                               places=6)
        ground = {r["assumed_ground_resistance_ohm"]: r
                  for r in result["ground_rows"]}
        self.assertAlmostEqual(ground[10.0]["ground_rise_v"], 100000.0,
                               places=6)
        clamp = {r["assumed_clamp_current_a"]: r
                 for r in result["clamp_rows"]}
        self.assertAlmostEqual(clamp[1000.0]["energy_j"], 12.0,
                               places=6)
        self.assertAlmostEqual(clamp[10000.0]["charge_mc"], 200.0,
                               places=6)
        sharing = {r["assumed_bond_path_ohm"]: r
                   for r in result["sharing_rows"]}
        self.assertAlmostEqual(sharing[10.0]["receiver_fraction"], 0.5,
                               places=6)
        self.assertAlmostEqual(sharing[0.1]["receiver_current_a"],
                               99.009901, places=6)
        isolation = {r["assumed_isolation_capacitance_pf"]: r
                     for r in result["isolation_rows"]}
        self.assertAlmostEqual(isolation[100.0]["coupled_current_a"],
                               1.0, places=6)
        self.assertAlmostEqual(isolation[1000.0]["residual_v"], 500.0,
                               places=6)
        let_through = {r["assumed_let_through_budget_v"]: r
                       for r in result["let_through_rows"]}
        self.assertAlmostEqual(let_through[1000.0]["max_lead_length_m"],
                               0.4, places=6)
        self.assertAlmostEqual(let_through[5000.0]["max_lead_length_m"],
                               4.4, places=6)
        ground_budget = {r["assumed_ground_rise_budget_v"]: r
                         for r in result["ground_budget_rows"]}
        self.assertAlmostEqual(
            ground_budget[1000.0]["max_ground_resistance_ohm"], 0.1,
            places=6)
        residual = {r["assumed_residual_budget_v"]: r
                    for r in result["residual_rows"]}
        self.assertAlmostEqual(
            residual[10.0]["max_isolation_capacitance_pf"], 20.0,
            places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["lead_equals_clamp_length_m"], 0.6, places=6)
        self.assertAlmostEqual(
            requirements["min_clamp_energy_rating_j"], 24.0, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_lightning_sensitivity(
                assumed_rise_time_s=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_lightning_sensitivity(
                assumed_let_through_budgets_v=(600.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_lightning_sensitivity(
                assumed_peak_currents_a=(0.0,))

    def test_receiver_humidity_dry_on_paper_condenses_at_dawn(self):
        result = eloran_receiver_humidity_sensitivity()
        dew = {(r["assumed_temperature_c"],
                r["assumed_relative_humidity_percent"]): r
               for r in result["dew_rows"]}
        self.assertAlmostEqual(dew[(30.0, 85.0)]["dew_point_c"],
                               27.200543, places=6)
        self.assertAlmostEqual(dew[(30.0, 85.0)]["margin_k"],
                               2.799457, places=6)
        self.assertAlmostEqual(dew[(30.0, 95.0)]["margin_k"],
                               0.889792, places=6)
        self.assertAlmostEqual(dew[(30.0, 50.0)]["margin_k"],
                               11.553005, places=6)
        cooling = {r["assumed_cooling_drop_c"]: r
                   for r in result["cooling_rows"]}
        self.assertAlmostEqual(cooling[1.0]["rh_after_percent"],
                               90.046029, places=6)
        self.assertFalse(cooling[1.0]["condenses"])
        self.assertAlmostEqual(cooling[3.0]["rh_after_percent"],
                               101.184115, places=6)
        self.assertTrue(cooling[3.0]["condenses"])
        leakage = {r["assumed_surface_resistance_ohm"]: r
                   for r in result["leakage_rows"]}
        self.assertAlmostEqual(leakage[1e12]["leakage_pa"], 3.3,
                               places=6)
        self.assertAlmostEqual(leakage[1e8]["error_mv"], 33.0,
                               places=6)
        self.assertAlmostEqual(leakage[1e6]["error_mv"], 3300.0,
                               places=6)
        self.assertAlmostEqual(leakage[1e8]["charge_per_year_c"],
                               1.041401, places=6)
        guard = {r["assumed_guard_residual_fraction"]: r
                 for r in result["guard_rows"]}
        self.assertAlmostEqual(guard[0.01]["error_mv"], 0.33,
                               places=6)
        self.assertAlmostEqual(guard[0.001]["reduction_factor"],
                               1000.0, places=6)
        heater = {r["assumed_dew_margin_k"]: r
                  for r in result["heater_rows"]}
        self.assertAlmostEqual(heater[5.0]["heater_power_w"], 2.5,
                               places=6)
        self.assertAlmostEqual(heater[5.0]["energy_wh_per_day"],
                               60.0, places=6)
        self.assertAlmostEqual(
            heater[3.0]["battery_days_heater_alone"], 6.666667,
            places=6)
        desiccant = {r["assumed_moisture_ingress_g_per_day"]: r
                     for r in result["desiccant_rows"]}
        self.assertAlmostEqual(desiccant[0.1]["days_to_saturation"],
                               200.0, places=6)
        self.assertAlmostEqual(desiccant[10.0]["days_to_saturation"],
                               2.0, places=6)
        budget = {r["assumed_error_budget_mv"]: r
                  for r in result["error_budget_rows"]}
        self.assertAlmostEqual(budget[1.0]["max_leakage_na"], 1.0,
                               places=6)
        self.assertAlmostEqual(
            budget[0.1]["min_surface_resistance_gohm"], 33.0,
            places=6)
        service = {r["assumed_service_interval_days"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(service[180.0]["max_ingress_g_per_day"],
                               0.111111, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(requirements["reference_margin_k"],
                               2.799457, places=6)
        self.assertAlmostEqual(
            requirements["max_guard_residual_fraction_for_1mv"],
            0.030303, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_humidity_sensitivity(
                assumed_reference_rh_percent=101.0)
        with self.assertRaises(ValueError):
            eloran_receiver_humidity_sensitivity(
                assumed_surface_resistances_ohm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_humidity_sensitivity(
                assumed_guard_residual_fractions=(0.0,))

    def test_receiver_vibration_shake_detunes_before_it_displaces(self):
        result = eloran_receiver_vibration_sensitivity()
        oscillator = {(r["assumed_gamma_ppb_per_g"],
                       r["assumed_vibration_hz"]): r
                      for r in result["oscillator_rows"]}
        self.assertAlmostEqual(
            oscillator[(10.0, 1.0)]["time_amplitude_ns"],
            1.591549, places=6)
        self.assertAlmostEqual(
            oscillator[(10.0, 10.0)]["time_amplitude_ns"],
            0.159155, places=6)
        self.assertAlmostEqual(
            oscillator[(1.0, 10.0)]["sideband_dbc"],
            -66.0206, places=6)
        self.assertAlmostEqual(
            oscillator[(0.1, 10.0)]["lo_deviation_hz"],
            0.001, places=6)
        displacement = {r["assumed_displacement_mm"]: r
                        for r in result["displacement_rows"]}
        self.assertAlmostEqual(displacement[10.0]["time_ns"],
                               0.033356, places=6)
        self.assertAlmostEqual(
            displacement[10.0]["velocity_m_per_s_at_reference"],
            0.628319, places=6)
        detuning = {(r["assumed_tuned_q"],
                     r["assumed_capacitance_fraction"]): r
                    for r in result["detuning_rows"]}
        self.assertAlmostEqual(
            detuning[(50.0, 0.001)]["resonance_shift_ppm"],
            -499.625312, places=6)
        self.assertAlmostEqual(detuning[(50.0, 0.001)]["time_ns"],
                               79.451771, places=6)
        self.assertAlmostEqual(detuning[(50.0, 0.01)]["time_ns"],
                               733.175843, places=6)
        self.assertAlmostEqual(detuning[(100.0, 0.01)]["time_ns"],
                               1244.058927, places=6)
        self.assertAlmostEqual(detuning[(10.0, 0.0001)]["time_ns"],
                               1.59143, places=6)
        resonance = {r["assumed_damping_ratio"]: r
                     for r in result["resonance_rows"]}
        self.assertAlmostEqual(
            resonance[0.01]["transmissibility_at_resonance"],
            50.009999, places=6)
        self.assertAlmostEqual(
            resonance[0.2]["transmissibility_at_sqrt2"],
            1.0, places=6)
        self.assertAlmostEqual(
            resonance[0.1]["transmissibility_at_ratio_3"],
            0.145366, places=6)
        mount = {r["assumed_natural_hz"]: r
                 for r in result["mount_rows"]}
        self.assertAlmostEqual(mount[5.0]["static_deflection_mm"],
                               9.936214, places=6)
        self.assertAlmostEqual(
            mount[50.0]["transmissibility_at_excitation"],
            5.09902, places=6)
        self.assertAlmostEqual(
            mount[10.0]["transmissibility_at_excitation"],
            0.058874, places=6)
        shock = {r["assumed_shock_peak_g"]: r
                 for r in result["shock_rows"]}
        self.assertAlmostEqual(shock[10.0]["velocity_change_m_per_s"],
                               0.624311, places=6)
        self.assertAlmostEqual(
            shock[50.0]["oscillator_time_hit_ns_at_10_ppb_per_g"],
            3.183099, places=6)
        psd = {r["assumed_psd_g2_per_hz"]: r
               for r in result["psd_rows"]}
        self.assertAlmostEqual(psd[0.01]["rms_g"], 1.0, places=6)
        self.assertAlmostEqual(psd[0.1]["peak_3_sigma_g"],
                               9.486833, places=6)
        fatigue = {r["assumed_frequency_hz"]: r
                   for r in result["fatigue_rows"]}
        self.assertAlmostEqual(fatigue[50.0]["cycles_per_day"],
                               4320000.0, places=6)
        damage = {r["assumed_sn_exponent"]: r
                  for r in result["damage_rows"]}
        self.assertAlmostEqual(
            damage[8.0]["damage_multiplier_doubling_stress"],
            256.0, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["max_gamma_ppb_per_g_at_10_hz"],
            628.318531, places=6)
        self.assertAlmostEqual(requirements["max_displacement_m"],
                               2.997925, places=6)
        self.assertAlmostEqual(
            requirements["max_capacitance_fraction_by_q"]["q_50"],
            0.00012568, places=8)
        self.assertAlmostEqual(
            requirements["max_natural_hz_to_isolate_excitation"],
            35.355339, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_vibration_sensitivity(
                assumed_gamma_ppb_per_g=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_vibration_sensitivity(
                assumed_damping_ratios=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_vibration_sensitivity(
                assumed_capacitance_fractions=(0.0,))

    def test_receiver_magnetic_bias_magnet_detunes_first(self):
        result = eloran_receiver_magnetic_bias_sensitivity()
        bias = {(r["assumed_knee_ut"], r["assumed_bias_ut"]): r
                for r in result["bias_rows"]}
        self.assertAlmostEqual(bias[(10000.0, 25.0)]["mu_fraction"],
                               0.999994, places=6)
        self.assertAlmostEqual(
            bias[(10000.0, 100.0)]["time_ns_at_reference_q"],
            7.957482, places=6)
        self.assertAlmostEqual(
            bias[(1000.0, 100.0)]["time_ns_at_reference_q"],
            736.333659, places=6)
        self.assertAlmostEqual(
            bias[(100000.0, 100.0)]["time_ns_at_reference_q"],
            0.079577, places=6)
        self.assertAlmostEqual(
            bias[(10000.0, 10000.0)]["sensitivity_db"],
            -6.0206, places=6)
        self.assertAlmostEqual(
            bias[(10000.0, 100000.0)]["time_ns_at_reference_q"],
            2498.241358, places=6)
        orientation = {r["assumed_orientation_degrees"]: r
                       for r in result["orientation_rows"]}
        self.assertAlmostEqual(
            orientation[45.0]["component_along_rod_ut"],
            17.67767, places=6)
        self.assertAlmostEqual(
            orientation[0.0]["time_ns_at_reference_q"],
            0.497358, places=6)
        wire = {(r["assumed_current_a"], r["assumed_distance_m"]): r
                for r in result["wire_rows"]}
        self.assertAlmostEqual(wire[(10.0, 0.01)]["field_ut"],
                               200.0, places=6)
        self.assertAlmostEqual(
            wire[(100.0, 0.01)]["time_ns_at_reference_q"],
            1755.790626, places=6)
        self.assertAlmostEqual(wire[(100.0, 0.01)]["sensitivity_db"],
                               -0.340667, places=6)
        magnet = {r["assumed_distance_m"]: r
                  for r in result["magnet_rows"]}
        self.assertAlmostEqual(magnet[0.02]["field_ut"],
                               12500.0, places=6)
        self.assertAlmostEqual(
            magnet[0.05]["time_ns_at_reference_q"],
            492.170611, places=6)
        self.assertAlmostEqual(
            magnet[0.1]["time_ns_at_reference_q"],
            7.957482, places=6)
        shield = {r["assumed_shield_factor"]: r
                  for r in result["shield_rows"]}
        self.assertAlmostEqual(
            shield[10.0]["time_ns_at_reference_q"],
            736.333659, places=6)
        self.assertAlmostEqual(
            shield[1000.0]["time_ns_at_reference_q"],
            0.079577, places=6)
        remanence = {r["assumed_remanence_fraction"]: r
                     for r in result["remanence_rows"]}
        self.assertAlmostEqual(
            remanence[0.01]["time_ns_at_reference_q"],
            736.333659, places=6)
        degauss = {r["assumed_target_residual_fraction"]: r
                   for r in result["degauss_rows"]}
        self.assertEqual(degauss[0.01]["cycles"], 7)
        self.assertEqual(degauss[0.0001]["cycles"], 14)
        ac = {r["assumed_dc_bias_ratio"]: r
              for r in result["ac_modulation_rows"]}
        self.assertEqual(ac[0.0]["order"], "second")
        self.assertAlmostEqual(
            ac[0.0]["time_ns_at_reference_q"], 3.979015, places=6)
        self.assertAlmostEqual(
            ac[0.5]["time_ns_at_reference_q"], 608.906912, places=6)
        differential = {r["assumed_residual_fraction"]: r
                        for r in result["differential_rows"]}
        self.assertAlmostEqual(
            differential[0.01]["time_ns_at_reference_q"],
            7.957084, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["max_inductance_fraction_by_q"]["q_50"],
            0.00012568, places=8)
        self.assertAlmostEqual(
            requirements["max_bias_ratio_by_q"]["q_50"],
            0.011211, places=6)
        self.assertAlmostEqual(
            requirements["max_bias_ut_at_reference"],
            112.11289, places=6)
        self.assertAlmostEqual(
            requirements["min_magnet_distance_m"],
            0.096261, places=6)
        self.assertAlmostEqual(
            requirements["min_wire_distance_m_by_current"]["a_100"],
            0.178392, places=6)
        self.assertAlmostEqual(
            requirements["min_shield_factor_for_external"],
            89.19581, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_magnetic_bias_sensitivity(
                assumed_knee_fields_ut=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_magnetic_bias_sensitivity(
                assumed_shield_factors=(0.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_magnetic_bias_sensitivity(
                assumed_degauss_factor=1.0)

    def test_receiver_aging_calendar_detunes_first(self):
        result = eloran_receiver_aging_sensitivity()
        drift = {(r["assumed_component_drift_ppm_per_year"],
                  r["assumed_years"]): r
                 for r in result["drift_rows"]}
        self.assertAlmostEqual(
            drift[(10.0, 10.0)]["time_ns_at_reference_q"],
            15.914964, places=6)
        self.assertAlmostEqual(
            drift[(100.0, 10.0)]["time_ns_at_reference_q"],
            158.627587, places=6)
        self.assertAlmostEqual(
            drift[(100.0, 10.0)]
            ["sensitivity_db_at_reference_q"],
            -0.043214, places=6)
        self.assertAlmostEqual(
            drift[(1000.0, 10.0)]["time_ns_at_reference_q"],
            1250.0, places=6)
        self.assertAlmostEqual(
            drift[(1000.0, 20.0)]["time_ns_at_reference_q"],
            1762.081912, places=6)
        sign = {(r["assumed_drift_l_ppm"],
                 r["assumed_drift_c_ppm"]): r
                for r in result["sign_rows"]}
        self.assertAlmostEqual(
            sign[(100.0, -100.0)]["resonance_shift_ppm"],
            0.0, places=6)
        self.assertAlmostEqual(
            sign[(100.0, 100.0)]["time_ns_at_reference_q"],
            15.914964, places=6)
        self.assertAlmostEqual(
            sign[(100.0, -50.0)]["time_ns_at_reference_q"],
            3.978865, places=6)
        crystal = {(r["assumed_first_year_ppb"],
                    r["assumed_years"]): r
                   for r in result["crystal_rows"]}
        self.assertAlmostEqual(
            crystal[(100.0, 15.0)]["cumulative_ppb"],
            400.0, places=6)
        self.assertAlmostEqual(
            crystal[(100.0, 1.0)]["free_run_ms_per_day"],
            8.64, places=6)
        self.assertAlmostEqual(
            crystal[(1000.0, 1.0)]
            ["seconds_to_time_budget_free_run"],
            0.01, places=6)
        increment = {r["assumed_start_years"]: r
                     for r in result["crystal_increment_rows"]}
        self.assertAlmostEqual(
            increment[1.0]["next_year_increment_ppb"],
            58.49625, places=6)
        self.assertAlmostEqual(
            increment[20.0]["next_year_increment_ppb"],
            6.71142, places=6)
        arrhenius = {r["assumed_temperature_c"]: r
                     for r in result["arrhenius_rows"]}
        self.assertAlmostEqual(
            arrhenius[65.0]["acceleration_factor"],
            25.099709, places=6)
        self.assertAlmostEqual(
            arrhenius[85.0]["acceleration_factor"],
            95.997846, places=6)
        activation = {r["assumed_activation_energy_ev"]: r
                      for r in result["activation_energy_rows"]}
        self.assertAlmostEqual(
            activation[0.3]["acceleration_factor"],
            3.97977, places=6)
        self.assertAlmostEqual(
            activation[1.0]["acceleration_factor"],
            99.891079, places=6)
        voltage = {r["assumed_voltage_ratio"]: r
                   for r in result["voltage_rows"]}
        self.assertAlmostEqual(
            voltage[1.2]["aging_rate_factor"], 1.728, places=6)
        self.assertAlmostEqual(
            voltage[0.8]["life_fraction"], 1.953125, places=6)
        weibull = {(r["assumed_beta"], r["assumed_years"]): r
                   for r in result["weibull_rows"]}
        self.assertAlmostEqual(
            weibull[(1.0, 1.0)]["failed_fraction"],
            0.048771, places=6)
        self.assertAlmostEqual(
            weibull[(3.0, 10.0)]["failed_fraction"],
            0.117503, places=6)
        self.assertAlmostEqual(
            weibull[(3.0, 20.0)]["median_life_years"],
            17.699941, places=6)
        walk = {(r["assumed_sigma_ppm_at_one_year"],
                 r["assumed_years"]): r
                for r in result["random_walk_rows"]}
        self.assertAlmostEqual(walk[(10.0, 25.0)]["sigma_ppm"],
                               50.0, places=6)
        calibration = {r["assumed_residual_fraction"]: r
                       for r in result["calibration_rows"]}
        self.assertAlmostEqual(
            calibration[0.01]["time_ns_at_reference_q"],
            1.591549, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["max_resonance_shift_ppm_by_q"]["q_50"],
            62.83268, places=6)
        self.assertAlmostEqual(
            requirements["years_to_budget_by_drift_rate"]
            ["ppm_per_year_100"], 0.628327, places=6)
        self.assertAlmostEqual(
            requirements
            ["max_drift_ppm_per_year_by_service_years"]
            ["years_10"], 6.283268, places=6)
        self.assertAlmostEqual(
            requirements["max_calibration_residual"],
            0.062833, places=6)
        self.assertAlmostEqual(
            requirements
            ["max_temperature_c_by_acceleration_budget"]
            ["factor_10"], 52.523785, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_aging_sensitivity(
                assumed_component_drift_ppm_per_year=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_aging_sensitivity(
                assumed_weibull_betas=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_aging_sensitivity(
                assumed_calibration_residuals=(1.5,))

    def test_receiver_thermal_cycling_swing_spends_joint(self):
        result = eloran_receiver_thermal_cycling_sensitivity()
        swing = {(r["assumed_cte_mismatch_ppm_per_k"],
                  r["assumed_swing_k"]): r
                 for r in result["swing_rows"]}
        self.assertAlmostEqual(
            swing[(10.0, 40.0)]["shear_strain"], 0.04, places=6)
        self.assertAlmostEqual(
            swing[(10.0, 40.0)]["life_cycles"], 312.5, places=6)
        self.assertAlmostEqual(
            swing[(1.0, 40.0)]["life_cycles"], 31250.0, places=6)
        self.assertAlmostEqual(
            swing[(10.0, 80.0)]["life_cycles"], 78.125, places=6)
        self.assertAlmostEqual(
            swing[(10.0, 10.0)]["life_cycles"], 5000.0, places=6)
        calendar = {r["assumed_cycles_per_day"]: r
                    for r in result["calendar_rows"]}
        self.assertAlmostEqual(
            calendar[1.0]["life_years"], 0.856164, places=6)
        self.assertAlmostEqual(
            calendar[24.0]["life_years"], 0.035674, places=6)
        exponent = {r["assumed_exponent"]: r
                    for r in result["exponent_rows"]}
        self.assertAlmostEqual(
            exponent[1.5]["life_cycles"], 62.5, places=6)
        self.assertAlmostEqual(
            exponent[2.5]["life_cycles"], 1562.5, places=6)
        spectrum = {r["assumed_swing_k"]: r
                    for r in result["spectrum_rows"]}
        self.assertAlmostEqual(
            spectrum[10.0]["damage_share"], 0.384615, places=6)
        self.assertAlmostEqual(
            result["spectrum_total_damage_per_day"], 0.01248,
            places=6)
        self.assertAlmostEqual(
            result["spectrum_life_years"], 0.219529, places=6)
        dwell = {r["assumed_dwell_minutes"]: r
                 for r in result["dwell_rows"]}
        self.assertAlmostEqual(
            dwell[480.0]["damage_multiplier"], 3.828427,
            places=6)
        ramp = {r["assumed_ramp_k_per_min"]: r
                for r in result["ramp_rows"]}
        self.assertAlmostEqual(
            ramp[10.0]["gradient_k"], 20.0, places=6)
        self.assertAlmostEqual(
            ramp[10.0]["life_cycles"], 1250.0, places=6)
        height = {r["assumed_joint_height_mm"]: r
                  for r in result["height_rows"]}
        self.assertAlmostEqual(
            height[0.5]["life_cycles"], 7812.5, places=6)
        distance = {r["assumed_distance_mm"]: r
                    for r in result["distance_rows"]}
        self.assertAlmostEqual(
            distance[25.0]["life_cycles"], 50.0, places=6)
        compliance = {r["assumed_residual_fraction"]: r
                      for r in result["compliance_rows"]}
        self.assertAlmostEqual(
            compliance[0.01]["life_cycles"], 3125000.0, places=6)
        crack = {r["assumed_crack_area_fraction"]: r
                 for r in result["crack_rows"]}
        self.assertAlmostEqual(
            crack[0.9]["resistance_multiplier"], 10.0, places=6)
        dropout = {r["assumed_dropout_fraction"]: r
                   for r in result["dropout_rows"]}
        self.assertAlmostEqual(
            dropout[0.9]["sigma_multiplier"], 3.162278, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["years_10"]["max_swing_k"], 11.704115,
            places=6)
        self.assertAlmostEqual(
            requirements["years_10"]["max_mismatch_ppm_per_k"],
            2.926029, places=6)
        self.assertAlmostEqual(
            requirements["years_10"]["min_joint_height_mm"],
            0.34176, places=6)
        self.assertAlmostEqual(
            requirements["years_20"]["max_compliance_residual"],
            0.206901, places=6)
        self.assertAlmostEqual(
            requirements[
                "max_cycles_per_day_reference_10_years"],
            0.085616, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_cycling_sensitivity(
                assumed_cte_mismatch_ppm_per_k=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_cycling_sensitivity(
                assumed_compliance_residuals=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_cycling_sensitivity(
                assumed_crack_area_fractions=(1.0,))

    def test_receiver_corrosion_pit_spends_coating(self):
        result = eloran_receiver_corrosion_sensitivity()
        rate = {r["assumed_rate_um_per_year"]: r
                for r in result["rate_rows"]}
        self.assertAlmostEqual(rate[10.0]["breach_years"], 2.5, places=6)
        self.assertAlmostEqual(rate[50.0]["breach_years"], 0.5, places=6)
        pit = {r["assumed_pitting_factor"]: r
               for r in result["pitting_rows"]}
        self.assertAlmostEqual(pit[10.0]["breach_years"], 0.25, places=6)
        self.assertAlmostEqual(
            pit[30.0]["pit_depth_um_after_one_year"], 300.0, places=6)
        wire = {r["assumed_penetration_um"]: r
                for r in result["wire_rows"]}
        self.assertAlmostEqual(
            wire[250.0]["resistance_multiplier"], 4.0, places=6)
        self.assertAlmostEqual(
            wire[100.0]["remaining_area_fraction"], 0.64, places=6)
        contact = {r["assumed_contact_resistance_ohm"]: r
                   for r in result["contact_rows"]}
        self.assertAlmostEqual(
            contact[10.0]["loss_db"], 1.583625, places=6)
        self.assertAlmostEqual(
            contact[100.0]["phase_delay_ns"], 9.999868, places=6)
        galvanic = {r["assumed_current_a"]: r
                    for r in result["galvanic_rows"]}
        self.assertAlmostEqual(
            galvanic[1e-3]["mass_loss_g_per_year"], 9.151765, places=6)
        self.assertAlmostEqual(
            result["hot_wet_rate_factor"], 4.5, places=6)
        insulation = {r["assumed_insulation_resistance_ohm"]: r
                      for r in result["insulation_rows"]}
        self.assertAlmostEqual(
            insulation[1000.0]["loss_db"], 0.423786, places=6)
        self.assertAlmostEqual(
            insulation[1000.0]["leakage_current_a"], 0.005, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["years_10"]
            ["max_rate_with_reference_pitting_um_per_year"],
            0.25, places=6)
        self.assertAlmostEqual(
            requirements["years_10"]
            ["min_coating_um_at_reference_rate_and_pitting"],
            1000.0, places=6)
        self.assertAlmostEqual(
            requirements["max_contact_resistance_ohm_by_loss_budget_db"]
            ["db_1"], 6.100923, places=6)
        self.assertAlmostEqual(
            requirements["max_galvanic_current_a_mass_budget"],
            0.000010927, places=9)
        self.assertAlmostEqual(
            requirements["max_contact_resistance_ohm_phase_budget"],
            100.001316, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_corrosion_sensitivity(
                assumed_uniform_rates_um_per_year=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_corrosion_sensitivity(
                assumed_penetration_depths_um=(500.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_corrosion_sensitivity(
                assumed_defect_fractions=(1.5,))


    def test_receiver_uv_dose_spends_the_skin(self):
        result = eloran_receiver_uv_exposure_sensitivity()
        self.assertAlmostEqual(
            result["reference_annual_dose_mj_per_m2"], 315.36, places=6)
        shade = {r["assumed_shade_residual"]: r
                 for r in result["shade_rows"]}
        self.assertAlmostEqual(
            shade[0.01]["annual_dose_mj_per_m2"], 3.1536, places=6)
        incidence = {r["assumed_incidence_angle_deg"]: r
                     for r in result["incidence_rows"]}
        self.assertAlmostEqual(
            incidence[80.0]["annual_dose_mj_per_m2"],
            54.761689, places=6)
        shield = {(r["assumed_attenuation_per_mm"],
                   r["assumed_thickness_mm"]): r
                  for r in result["shield_rows"]}
        self.assertAlmostEqual(
            shield[(2.0, 1.0)]["transmission_fraction"],
            0.135335, places=6)
        self.assertAlmostEqual(
            shield[(5.0, 2.0)]["transmission_fraction"],
            0.0000453999, places=10)
        reciprocity = {r["assumed_reciprocity_exponent"]: r
                       for r in result["reciprocity_rows"]}
        self.assertAlmostEqual(
            reciprocity[0.8]["rate_multiplier_when_irradiance_doubles"],
            1.741101, places=6)
        self.assertAlmostEqual(
            reciprocity[1.2]["time_ratio_when_irradiance_doubles"],
            0.435275, places=6)
        retained = {r["assumed_service_years"]: r
                    for r in result["retained_rows"]}
        self.assertAlmostEqual(
            retained[1.0]["retained_fraction"], 0.532208, places=6)
        self.assertAlmostEqual(
            retained[10.0]["retained_fraction"], 0.001823, places=6)
        depth = {r["assumed_years"]: r for r in result["depth_rows"]}
        self.assertAlmostEqual(
            depth[1.0]["degraded_depth_um"], 35.516757, places=6)
        self.assertAlmostEqual(
            depth[25.0]["degraded_depth_um"], 177.583783, places=6)
        loss = {r["assumed_degraded_thickness_um"]: r
                for r in result["loss_rows"]}
        self.assertAlmostEqual(loss[500.0]["loss_db"], 5.0, places=6)
        delay = {r["assumed_relative_permittivity"]: r
                 for r in result["delay_rows"]}
        self.assertAlmostEqual(delay[4.0]["delay_ns"], 0.003336, places=6)
        self.assertAlmostEqual(
            result["hot_wet_rate_factor"], 3.674235, places=6)
        requirements = result["requirements"]
        self.assertAlmostEqual(
            requirements["years_10"]["max_annual_dose_mj_per_m2"],
            11.157178, places=6)
        self.assertAlmostEqual(
            requirements["years_10"]["min_shield_factor"],
            28.265213, places=6)
        self.assertAlmostEqual(
            requirements["years_10"]["min_shield_thickness_mm"],
            1.670816, places=6)
        self.assertAlmostEqual(
            requirements["years_20"]["max_exposed_hours_per_day"],
            0.141517, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_uv_exposure_sensitivity(
                assumed_irradiances_w_per_m2=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_uv_exposure_sensitivity(
                assumed_shade_residuals=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_uv_exposure_sensitivity(
                assumed_retained_budgets=(1.0,))

    def test_receiver_dust_airflow_spends_the_filter(self):
        result = eloran_receiver_dust_ingress_sensitivity()
        self.assertAlmostEqual(
            result["reference_ingress_mg_per_year"], 63.072, places=6)
        conc = {r["assumed_concentration_ug_per_m3"]: r
                for r in result["concentration_rows"]}
        self.assertAlmostEqual(
            conc[1000.0]["unfiltered_mg_per_year"], 31536.0, places=6)
        resid = {r["assumed_filter_residual"]: r
                 for r in result["residual_rows"]}
        self.assertAlmostEqual(
            resid[0.01]["years_to_mass_budget"], 1.58549, places=5)
        self.assertAlmostEqual(
            resid[0.001]["years_to_mass_budget"], 15.854896, places=6)
        sealed = {r["assumed_air_changes_per_day"]: r
                  for r in result["sealed_rows"]}
        self.assertAlmostEqual(
            sealed[10.0]["ingress_mg_per_year"], 1.46, places=6)
        breathing = {r["assumed_thermal_swing_k"]: r
                     for r in result["breathing_rows"]}
        self.assertAlmostEqual(
            breathing[40.0]["exchanged_ml_per_cycle"],
            266.666667, places=6)
        settling = {r["assumed_diameter_um"]: r
                    for r in result["settling_rows"]}
        self.assertAlmostEqual(
            settling[1.0]["fall_hours"], 0.471458, places=6)
        self.assertAlmostEqual(
            settling[50.0]["fall_hours"], 0.000189, places=6)
        layer = {r["assumed_mass_mg"]: r for r in result["layer_rows"]}
        self.assertAlmostEqual(layer[1000.0]["thickness_um"], 100.0,
                               places=6)
        self.assertAlmostEqual(
            layer[1000.0]["temperature_rise_k"], 0.5, places=6)
        shunt = {r["assumed_shunt_ohm"]: r for r in result["shunt_rows"]}
        self.assertAlmostEqual(shunt[1000.0]["loss_db"], 0.423786,
                               places=6)
        clog = {r["assumed_days"]: r for r in result["clogging_rows"]}
        self.assertAlmostEqual(clog[30.0]["captured_g"], 0.5184, places=6)
        self.assertAlmostEqual(
            clog[30.0]["pressure_drop_pa"], 113.68, places=6)
        self.assertAlmostEqual(
            clog[365.0]["relative_flow"], 0.045405, places=6)
        area = {r["assumed_filter_area_m2"]: r
                for r in result["area_rows"]}
        self.assertAlmostEqual(
            area[0.01]["days_to_pressure_budget"], 11.574074, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["years_10"]["min_filter_efficiency"], 0.998415, places=6)
        self.assertAlmostEqual(
            req["years_20"]["max_concentration_ug_per_m3"],
            15.854896, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_dust_ingress_sensitivity(
                assumed_concentrations_ug_per_m3=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_dust_ingress_sensitivity(
                assumed_filter_residuals=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_dust_ingress_sensitivity(
                assumed_mass_budget_mg=0.0)

    def test_receiver_salt_coast_writes_a_resistor(self):
        result = eloran_receiver_salt_deposition_sensitivity()
        self.assertAlmostEqual(
            result["reference_annual_load_mg"], 1825.0, places=6)
        self.assertAlmostEqual(
            result["reference_chloride_mg_per_year"],
            1107.054244, places=6)
        dep = {r["assumed_rate_mg_per_m2_day"]: r
               for r in result["deposition_rows"]}
        self.assertAlmostEqual(
            dep[200.0]["days_to_surface_budget"], 2.5, places=6)
        dist = {r["assumed_distance_m"]: r
                for r in result["distance_rows"]}
        self.assertAlmostEqual(
            dist[100.0]["rate_mg_per_m2_day"], 15.811388, places=6)
        self.assertAlmostEqual(
            dist[10000.0]["rate_mg_per_m2_day"], 1.581139, places=6)
        ret = {r["assumed_daily_retention"]: r
               for r in result["retention_rows"]}
        self.assertAlmostEqual(
            ret[0.99]["equilibrium_load_mg_per_m2"], 5000.0, places=6)
        self.assertAlmostEqual(
            ret[0.1]["equilibrium_load_mg_per_m2"],
            55.555556, places=6)
        wash = {r["assumed_wash_fraction"]: r
                for r in result["wash_rows"]}
        self.assertAlmostEqual(
            wash[0.99]["pre_wash_load_mg_per_m2"],
            353.535354, places=6)
        hum = {r["assumed_relative_humidity"]: r
               for r in result["humidity_rows"]}
        self.assertAlmostEqual(
            hum[60.0]["wet_film_fraction"], 0.0, places=6)
        self.assertAlmostEqual(
            hum[95.0]["wet_film_fraction"], 0.8, places=6)
        leak = {r["assumed_sheet_ohm_per_square"]: r
                for r in result["leakage_rows"]}
        self.assertAlmostEqual(
            leak[100000.0]["leakage_current_a"], 0.00033, places=6)
        self.assertAlmostEqual(
            leak[1000.0]["source_pull_v"], 3.296703, places=6)
        shield = {r["assumed_shield_residual"]: r
                  for r in result["shield_rows"]}
        self.assertAlmostEqual(
            shield[0.001]["days_to_surface_budget"], 10000.0, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["years_10"]["max_rate_mg_per_m2_day"],
            13.69863, places=6)
        self.assertAlmostEqual(
            req["years_20"]["max_shield_residual"], 0.136986, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_salt_deposition_sensitivity(
                assumed_deposition_rates_mg_per_m2_day=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_salt_deposition_sensitivity(
                assumed_daily_retentions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_salt_deposition_sensitivity(
                assumed_shield_residuals=(1.5,))

    def test_receiver_fungal_colony_spends_the_gap(self):
        result = eloran_receiver_fungal_growth_sensitivity()
        self.assertAlmostEqual(
            result["doublings_to_reference_budget"],
            13.302211, places=6)
        growth = {r["assumed_initial_coverage"]: r
                  for r in result["growth_rows"]}
        self.assertAlmostEqual(
            growth[0.000001]["days_to_budget"]["0.01"],
            13.302211, places=6)
        self.assertAlmostEqual(
            growth[0.0001]["days_to_budget"]["0.5"],
            13.287568, places=6)
        self.assertAlmostEqual(
            growth[0.01]["days_to_budget"]["0.01"], 0.0, places=6)
        doubling = {r["assumed_doubling_h"]: r
                    for r in result["doubling_rows"]}
        self.assertAlmostEqual(
            doubling[6.0]["days_to_reference_budget"],
            3.325553, places=6)
        self.assertAlmostEqual(
            doubling[72.0]["days_to_reference_budget"],
            39.906632, places=6)
        hum = {r["assumed_relative_humidity"]: r
               for r in result["humidity_rows"]}
        self.assertAlmostEqual(hum[60.0]["growth_factor"], 0.0,
                               places=6)
        self.assertTrue(math.isinf(hum[60.0]["effective_doubling_h"]))
        self.assertAlmostEqual(
            hum[90.0]["effective_doubling_h"], 33.6, places=6)
        temp = {r["assumed_temperature_c"]: r
                for r in result["temperature_rows"]}
        self.assertAlmostEqual(temp[45.0]["rate_factor"], 4.0,
                               places=6)
        hyphal = {r["assumed_rate_um_per_h"]: r
                  for r in result["hyphal_rows"]}
        self.assertAlmostEqual(
            hyphal[10.0]["days_to_bridge_gap"], 4.166667, places=6)
        leak = {r["assumed_sheet_ohm_per_square"]: r
                for r in result["leakage_rows"]}
        self.assertAlmostEqual(
            leak[10000.0]["leakage_current_a"], 0.0033, places=6)
        self.assertAlmostEqual(
            leak[100.0]["source_pull_v"], 3.29967, places=6)
        diel = {r["assumed_coverage"]: r
                for r in result["dielectric_rows"]}
        self.assertAlmostEqual(
            diel[0.001]["phase_delay_ns"], 7.161972, places=6)
        self.assertAlmostEqual(
            diel[0.1]["resonance_shift_ppm"], -4469.851033, places=6)
        clean = {r["assumed_log_kill"]: r
                 for r in result["cleaning_rows"]}
        self.assertAlmostEqual(
            clean[3.0]["regrowth_doublings"], 9.965784, places=6)
        barrier = {r["assumed_barrier_residual"]: r
                   for r in result["barrier_rows"]}
        self.assertAlmostEqual(
            barrier[0.001]["arrival_delay_doublings"],
            9.965784, places=6)
        nutrient = {r["assumed_carrying_capacity"]: r
                    for r in result["nutrient_rows"]}
        self.assertTrue(math.isinf(
            nutrient[0.001]["days_to_half_reference_budget"]))
        self.assertAlmostEqual(
            nutrient[1.0]["days_to_half_reference_budget"],
            12.294943, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["years_10"]["min_effective_doubling_days"],
            274.390486, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_fungal_growth_sensitivity(
                assumed_initial_coverages=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_fungal_growth_sensitivity(
                assumed_barrier_residuals=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_fungal_growth_sensitivity(
                assumed_doubling_times_h=(0.0,))

    def test_receiver_insect_nest_spends_the_vent(self):
        result = eloran_receiver_insect_ingress_sensitivity()
        aperture = {r["assumed_body_width_mm"]: r
                    for r in result["aperture_rows"]}
        self.assertAlmostEqual(
            aperture[0.3]["passage_ratio"]["0.1"], 0.416667,
            places=6)
        self.assertAlmostEqual(
            aperture[1.0]["passage_ratio"]["0.5"], 0.625, places=6)
        self.assertAlmostEqual(
            aperture[3.0]["passage_ratio"]["5"], 2.083333, places=6)
        self.assertAlmostEqual(
            aperture[0.3]["max_aperture_mm_at_safety_factor"], 0.12,
            places=6)
        mesh = {r["assumed_mesh_aperture_mm"]: r
                for r in result["mesh_rows"]}
        self.assertAlmostEqual(
            mesh[0.1]["open_fraction"], 0.111111, places=6)
        self.assertAlmostEqual(
            mesh[0.1]["pressure_multiplier"], 81.0, places=6)
        self.assertAlmostEqual(
            mesh[0.25]["pressure_multiplier"], 10.4976, places=6)
        self.assertAlmostEqual(
            mesh[0.5]["vent_area_cm2"], 39.2, places=6)
        entry = {r["assumed_entry_rate_per_day"]: r
                 for r in result["entry_rows"]}
        self.assertAlmostEqual(
            entry[0.001]["probability_at_least_one_1_year"],
            0.305803, places=6)
        self.assertAlmostEqual(
            entry[0.001]["probability_at_least_one_10_years"],
            0.974009, places=6)
        self.assertAlmostEqual(
            entry[0.01]["mean_days_to_first_entry"], 100.0, places=6)
        nest = {r["assumed_entry_rate_per_day"]: r
                for r in result["nest_rows"]}
        self.assertAlmostEqual(
            nest[1.0]["mass_mg_per_year"], 3650.0, places=6)
        self.assertAlmostEqual(
            nest[10.0]["days_to_mass_budget"], 100.0, places=6)
        thermal = {r["assumed_nest_coverage"]: r
                   for r in result["thermal_rows"]}
        self.assertAlmostEqual(
            thermal[0.5]["extra_rise_k"], 10.0, places=6)
        self.assertAlmostEqual(
            thermal[1.0]["total_rise_k"], 30.0, places=6)
        chew = {r["assumed_insulation_thickness_mm"]: r
                for r in result["chew_rows"]}
        self.assertAlmostEqual(
            chew[1.0]["days_to_conductor"]["0.1"], 10.0, places=6)
        self.assertAlmostEqual(
            chew[2.0]["days_to_conductor"]["0.01"], 200.0, places=6)
        notch = {r["assumed_notch_fraction"]: r
                 for r in result["notch_rows"]}
        self.assertAlmostEqual(
            notch[0.9]["resistance_multiplier"], 10.0, places=6)
        self.assertAlmostEqual(
            notch[0.99]["resistance_multiplier"], 100.0, places=6)
        debris = {r["assumed_debris_density_per_cm2"]: r
                  for r in result["debris_rows"]}
        self.assertAlmostEqual(
            debris[1.0]["bridging_probability"], 0.095163, places=6)
        self.assertAlmostEqual(
            debris[10.0]["bridging_probability"], 0.632121, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["years_10"]["probability_0.01"], 0.000002753517,
            delta=1e-12)
        self.assertAlmostEqual(
            req["years_10"]["probability_0.1"], 0.000028865894,
            delta=1e-12)
        with self.assertRaises(ValueError):
            eloran_receiver_insect_ingress_sensitivity(
                assumed_apertures_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_insect_ingress_sensitivity(
                assumed_notch_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_insect_ingress_sensitivity(
                assumed_probability_budgets=(1.0,))


    def test_receiver_water_seal_drinks_by_breathing(self):
        result = eloran_receiver_water_ingress_sensitivity()
        depth = {r["assumed_depth_m"]: r
                 for r in result["depth_rows"]}
        self.assertAlmostEqual(depth[1.0]["pressure_kpa"], 9.80665,
                               places=6)
        self.assertAlmostEqual(depth[10.0]["pressure_kpa"], 98.0665,
                               places=6)
        hole = {r["assumed_hole_diameter_mm"]: r
                for r in result["hole_rows"]}
        self.assertAlmostEqual(hole[0.01]["flow_ml_per_h"], 0.75131,
                               places=6)
        self.assertAlmostEqual(hole[0.1]["flow_ml_per_day"],
                               1803.143165, delta=1e-6)
        self.assertAlmostEqual(hole[0.01]["days_to_volume_budget"],
                               0.554587, places=6)
        cap = {r["assumed_capillary_radius_um"]: r
               for r in result["capillary_rows"]}
        self.assertAlmostEqual(cap[1.0]["pressure_pa"], 72000.0,
                               places=6)
        self.assertAlmostEqual(cap[10.0]["equivalent_head_m"],
                               0.734196, places=6)
        seal = {r["assumed_seal_pressure_kpa"]: r
                for r in result["seal_rows"]}
        self.assertAlmostEqual(seal[10.0]["max_depth_m"], 1.019716,
                               places=6)
        rain = {r["assumed_rain_intensity_mm_per_h"]: r
                for r in result["rain_rows"]}
        self.assertAlmostEqual(rain[100.0]["catchment_l_per_h"], 10.0,
                               places=6)
        self.assertAlmostEqual(
            rain[100.0]["admitted_ml_per_h"]["0.01"], 100.0, places=6)
        wind = {r["assumed_wind_speed_m_per_s"]: r
                for r in result["wind_rows"]}
        self.assertAlmostEqual(wind[50.0]["pressure_pa"], 1531.25,
                               places=6)
        self.assertAlmostEqual(wind[30.0]["equivalent_head_mm"],
                               56.211856, places=6)
        breath = {r["assumed_temperature_swing_k"]: r
                  for r in result["breathing_rows"]}
        self.assertAlmostEqual(breath[20.0]["suction_pa"], 6755.0,
                               places=6)
        self.assertAlmostEqual(breath[40.0]["equivalent_head_mm"],
                               1377.636604, delta=1e-6)
        drain = {r["assumed_drain_diameter_mm"]: r
                 for r in result["drain_rows"]}
        self.assertAlmostEqual(drain[2.0]["flow_l_per_h"]["0.01"],
                               3.005239, places=6)
        self.assertAlmostEqual(drain[5.0]["flow_l_per_h"]["0.1"],
                               59.396243, places=6)
        vol = {r["assumed_volume_ml"]: r
               for r in result["volume_rows"]}
        self.assertAlmostEqual(vol[100.0]["standing_depth_mm"], 10.0,
                               places=6)
        self.assertAlmostEqual(vol[1000.0]["drying_days"], 100.0,
                               places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["years_10"]["max_flow_ml_per_day"],
                               0.00274, places=6)
        self.assertAlmostEqual(req["years_10"]["max_hole_diameter_mm"],
                               0.000123, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_water_ingress_sensitivity(
                assumed_hole_diameters_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_water_ingress_sensitivity(
                assumed_contact_cos=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_water_ingress_sensitivity(
                assumed_runoff_residuals=(0.0,))

    def test_receiver_ice_film_spends_the_phase(self):
        result = eloran_receiver_ice_accretion_sensitivity()
        acc = {r["assumed_rate_mm_per_h"]: r
               for r in result["accretion_rows"]}
        self.assertAlmostEqual(acc[1.0]["thickness_mm"], 24.0, places=6)
        self.assertAlmostEqual(acc[1.0]["mass_kg"], 2.2008, places=6)
        self.assertAlmostEqual(acc[5.0]["mass_kg"], 11.004, places=6)
        self.assertAlmostEqual(acc[1.0]["melt_energy_mj"], 0.781284,
                               places=6)
        self.assertAlmostEqual(acc[1.0]["melt_hours"]["50"],
                               4.340467, places=6)
        self.assertAlmostEqual(acc[1.0]["keep_up_heater_w"], 9.042639,
                               places=6)
        self.assertAlmostEqual(acc[1.0]["torque_nm"], 2.158248,
                               places=6)
        self.assertAlmostEqual(acc[1.0]["drop_energy_j"], 64.747426,
                               places=6)
        det = {r["assumed_thickness_mm"]: r
               for r in result["detuning_rows"]}
        self.assertAlmostEqual(det[0.1]["phase_ns"], 17.333707,
                               places=6)
        self.assertAlmostEqual(det[1.0]["phase_ns"], 159.154943,
                               places=6)
        self.assertAlmostEqual(det[1.0]["sensitivity_db"], -0.043214,
                               places=6)
        self.assertAlmostEqual(det[25.0]["phase_ns"], 1250.503124,
                               places=6)
        wind = {r["assumed_thickness_mm"]: r
                for r in result["wind_rows"]}
        self.assertAlmostEqual(wind[25.0]["frontal_area_m2"], 0.1,
                               places=6)
        self.assertAlmostEqual(wind[25.0]["force_n"]["30"], 55.125,
                               places=6)
        self.assertAlmostEqual(wind[0.0]["force_n"]["50"], 76.5625,
                               places=6)
        exp = {r["assumed_trapped_volume_ml"]: r
               for r in result["expansion_rows"]}
        self.assertAlmostEqual(exp[1000.0]["expansion_ml"], 90.0,
                               places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["max_thickness_mm"], 0.057448,
                               places=6)
        self.assertAlmostEqual(req["hours_to_phase_budget"]["0.1"],
                               0.57448, places=6)
        self.assertAlmostEqual(req["drop_speed_m_per_s"], 7.670717,
                               places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_ice_accretion_sensitivity(
                assumed_accretion_rates_mm_per_h=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_ice_accretion_sensitivity(
                assumed_field_fraction=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_ice_accretion_sensitivity(
                assumed_expansion_fraction=1.0)

    def test_receiver_hail_diameter_is_the_fourth_power(self):
        result = eloran_receiver_hail_impact_sensitivity()
        stones = {r["assumed_diameter_mm"]: r
                  for r in result["stone_rows"]}
        self.assertAlmostEqual(stones[20.0]["mass_kg"], 0.003841,
                               places=6)
        self.assertAlmostEqual(
            stones[20.0]["terminal_speed_m_per_s"], 19.786835,
            places=6)
        self.assertAlmostEqual(stones[20.0]["energy_j"], 0.751936,
                               places=6)
        self.assertAlmostEqual(stones[40.0]["energy_j"], 12.030968,
                               places=6)
        self.assertAlmostEqual(
            stones[40.0]["energy_j"] / stones[20.0]["energy_j"],
            16.0, places=6)
        self.assertAlmostEqual(stones[20.0]["mean_force_n"]["1"],
                               751.935519, places=6)
        self.assertAlmostEqual(stones[40.0]["mean_force_n"]["10"],
                               1203.096830, places=6)
        self.assertAlmostEqual(
            stones[40.0]["mean_pressure_mpa"]["1"], 9.573940,
            places=6)
        wind = {r["assumed_wind_speed_m_per_s"]: r
                for r in result["wind_rows"]}
        self.assertAlmostEqual(wind[30.0]["resultant_speed_m_per_s"],
                               35.937708, places=6)
        self.assertAlmostEqual(
            wind[30.0]["angle_from_vertical_degrees"], 56.592707,
            places=6)
        self.assertAlmostEqual(wind[30.0]["energy_j"], 2.480440,
                               places=6)
        flux = {r["assumed_flux_per_m2_per_min"]: r
                for r in result["flux_rows"]}
        self.assertAlmostEqual(flux[1.0]["expected_hits"], 6.0,
                               places=6)
        self.assertAlmostEqual(flux[0.1]["chance_at_least_one_hit"],
                               0.451188, places=6)
        self.assertAlmostEqual(flux[10.0]["power_w_per_m2"],
                               0.125323, places=6)
        shield = {r["assumed_residual_fraction"]: r
                  for r in result["shield_rows"]}
        self.assertAlmostEqual(shield[0.01]["passed_energy_j"],
                               0.120310, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["max_diameter_mm"]["1"],
                               21.477555, places=6)
        self.assertAlmostEqual(
            req["stopping_distance_mm"]["100"]["40"], 120.309683,
            places=6)
        self.assertAlmostEqual(
            req["max_flux_per_m2_per_min"]["0.01"], 0.166667,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_hail_impact_sensitivity(
                assumed_diameters_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_hail_impact_sensitivity(
                assumed_shield_residuals=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_hail_impact_sensitivity(
                assumed_damaging_fractions=(1.5,))

    def test_receiver_wind_gust_is_squared(self):
        result = eloran_receiver_wind_loading_sensitivity()
        wind = {r["assumed_wind_speed_m_per_s"]: r
                for r in result["wind_rows"]}
        self.assertAlmostEqual(wind[30.0]["dynamic_pressure_pa"],
                               551.25, places=6)
        self.assertAlmostEqual(wind[30.0]["force_n"], 66.15,
                               places=6)
        self.assertAlmostEqual(
            wind[50.0]["overturning_moment_nm"], 367.5, places=6)
        self.assertAlmostEqual(
            wind[50.0]["force_n"] / wind[25.0]["force_n"]
            if 25.0 in wind else
            wind[40.0]["force_n"] / wind[20.0]["force_n"],
            4.0, places=6)
        self.assertAlmostEqual(wind[30.0]["vortex_frequency_hz"],
                               120.0, places=6)
        gust = {r["assumed_gust_factor"]: r
                for r in result["gust_rows"]}
        self.assertAlmostEqual(gust[1.5]["force_n"], 148.8375,
                               places=6)
        self.assertAlmostEqual(gust[2.0]["force_multiplier"], 4.0,
                               places=6)
        area = {r["assumed_frontal_area_m2"]: r
                for r in result["area_rows"]}
        self.assertAlmostEqual(area[1.0]["force_n"], 661.5,
                               places=6)
        drag = {r["assumed_drag_coefficient"]: r
                for r in result["drag_rows"]}
        self.assertAlmostEqual(drag[0.5]["force_n"], 27.5625,
                               places=6)
        self.assertAlmostEqual(
            result["vortex"]["cycles_per_year_at_duty"],
            37843200.0, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["required_ballast_kg"]["30"],
                               80.945073, places=6)
        self.assertAlmostEqual(req["anchor_tension_n"]["50"],
                               1837.5, places=6)
        self.assertAlmostEqual(req["min_anchor_spacing_m"]["50"],
                               0.735, places=6)
        self.assertAlmostEqual(
            req["max_wind_before_overturn_m_per_s"], 12.914324,
            places=6)
        self.assertAlmostEqual(
            req["max_wind_for_force_m_per_s"]["100"], 36.885556,
            places=6)
        self.assertAlmostEqual(
            req["max_wind_for_moment_m_per_s"]["100"], 26.082027,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_wind_loading_sensitivity(
                assumed_wind_speeds_m_per_s=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_wind_loading_sensitivity(
                assumed_vortex_duty_fraction=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_wind_loading_sensitivity(
                assumed_frontal_area_m2=-0.1)


    def test_receiver_seismic_friction_and_geometry_bind(self):
        result = eloran_receiver_seismic_shock_sensitivity()
        pga = {r["assumed_pga_g"]: r for r in result["pga_rows"]}
        self.assertAlmostEqual(pga[0.2]["inertial_force_n"],
                               19.6133, places=6)
        self.assertAlmostEqual(pga[0.4]["moment_ratio"], 1.6,
                               places=6)
        self.assertAlmostEqual(pga[0.2]["friction_capacity_n"],
                               25.477677, places=6)
        self.assertAlmostEqual(pga[0.8]["demand_over_capacity"],
                               5.747126, places=6)
        self.assertAlmostEqual(
            pga[0.8]["anchor_tension_per_anchor_n"], 98.0665,
            places=6)
        freq = {r["assumed_frequency_hz"]: r
                for r in result["frequency_rows"]}
        self.assertAlmostEqual(freq[1.0]["displacement_mm"],
                               49.681069, places=6)
        self.assertAlmostEqual(freq[20.0]["velocity_mm_per_s"],
                               15.607768, places=6)
        amp = {r["assumed_dynamic_amplification"]: r
               for r in result["amplification_rows"]}
        self.assertAlmostEqual(amp[2.5]["force_n"], 49.03325,
                               places=6)
        iso = result["isolator_rows"]
        self.assertAlmostEqual(iso[1]["transmissibility"],
                               5.09902, places=6)
        self.assertAlmostEqual(iso[2]["transmissibility"], 1.0,
                               places=6)
        sliding = {r["assumed_pga_g"]: r
                   for r in result["sliding_rows"]}
        self.assertAlmostEqual(
            sliding[0.2]["sliding_distance_mm"]["1"], 0.0,
            places=6)
        self.assertAlmostEqual(
            sliding[0.4]["sliding_distance_mm"]["0.5"],
            221.139958, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["max_pga_before_slip_g"],
                               0.249792, places=6)
        self.assertAlmostEqual(req["max_pga_before_overturn_g"],
                               0.25, places=6)
        self.assertAlmostEqual(
            req["max_pga_for_anchor_tension_g"], 4.078865,
            places=6)
        self.assertAlmostEqual(req["max_pga_for_force_g"]["100"],
                               1.019716, places=6)
        self.assertAlmostEqual(req["required_total_mass_kg"]["0.4"],
                               24.0, places=6)
        self.assertAlmostEqual(req["min_anchor_spacing_m"]["0.4"],
                               0.039227, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_seismic_shock_sensitivity(
                assumed_peak_ground_accelerations_g=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_seismic_shock_sensitivity(
                assumed_vertical_fraction=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_seismic_shock_sensitivity(
                assumed_mass_kg=-10.0)


    def test_receiver_drop_stopping_distance_is_the_spec(self):
        result = eloran_receiver_drop_impact_sensitivity()
        heights = {r["assumed_height_m"]: r
                   for r in result["height_rows"]}
        self.assertAlmostEqual(
            heights[1.0]["impact_speed_m_per_s"], 4.428691,
            places=6)
        self.assertAlmostEqual(heights[3.0]["energy_j"],
                               58.8399, places=6)
        self.assertAlmostEqual(heights[0.5]["fall_time_s"],
                               0.31933, places=6)
        stops = {r["assumed_stopping_distance_mm"]: r
                 for r in result["stopping_rows"]}
        self.assertAlmostEqual(stops[1.0]["net_g_load"], 1000.0,
                               places=6)
        self.assertAlmostEqual(stops[1.0]["mean_force_n"],
                               19632.9133, places=6)
        self.assertAlmostEqual(stops[20.0]["peak_force_n"],
                               2000.5566, places=6)
        self.assertAlmostEqual(stops[5.0]["pulse_duration_ms"],
                               2.258004, places=6)
        contact = {r["assumed_contact_area_m2"]: r
                   for r in result["contact_rows"]}
        self.assertAlmostEqual(
            contact[0.0001]["mean_pressure_mpa"], 196.329133,
            places=6)
        cushion = {r["assumed_g_budget"]: r
                   for r in result["cushion_rows"]}
        self.assertAlmostEqual(
            cushion[100.0]["required_thickness_mm"], 20.0,
            places=6)
        bounce = {r["assumed_restitution"]: r
                  for r in result["bounce_rows"]}
        self.assertAlmostEqual(bounce[0.6]["rebound_height_m"],
                               0.36, places=6)
        self.assertAlmostEqual(bounce[0.9]["total_travel_m"],
                               9.526316, places=6)
        repetition = {r["assumed_drop_count"]: r
                      for r in result["repetition_rows"]}
        self.assertAlmostEqual(
            repetition[100.0]["cumulative_failure_probability"],
            0.633968, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["board_force_per_screw_n"],
                               980.665, places=6)
        self.assertAlmostEqual(
            req["max_height_for_g_budget_m"]["100@5mm"], 0.5,
            places=6)
        self.assertAlmostEqual(
            req["max_mass_for_force_budget_kg"], 0.509349,
            places=6)
        self.assertAlmostEqual(req["min_contact_area_m2"],
                               0.001963, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_drop_impact_sensitivity(
                assumed_drop_heights_m=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_drop_impact_sensitivity(
                assumed_restitutions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_drop_impact_sensitivity(
                assumed_mass_kg=-2.0)



    def test_receiver_stacking_bottom_box_carries_the_stack(self):
        result = eloran_receiver_stacking_load_sensitivity()
        stacks = {r["assumed_stack_count"]: r
                  for r in result["stack_rows"]}
        self.assertAlmostEqual(stacks[10.0]["force_n"],
                               441.29925, places=6)
        self.assertAlmostEqual(stacks[20.0]["mean_pressure_kpa"],
                               7.763598, places=6)
        self.assertAlmostEqual(stacks[2.0]["force_per_corner_n"],
                               12.258312, places=6)
        contact = {r["assumed_contact_fraction"]: r
                   for r in result["contact_rows"]}
        self.assertAlmostEqual(
            contact[0.01]["contact_pressure_kpa"], 367.749375,
            places=6)
        dynamic = {r["assumed_dynamic_factor"]: r
                   for r in result["dynamic_rows"]}
        self.assertAlmostEqual(dynamic[3.0]["force_n"],
                               1323.89775, places=6)
        ecc = {r["assumed_eccentricity_m"]: r
               for r in result["eccentricity_rows"]}
        self.assertAlmostEqual(ecc[0.2]["loaded_side_force_n"],
                               441.29925, places=6)
        self.assertAlmostEqual(ecc[0.2]["unloaded_side_force_n"],
                               0.0, places=6)
        sides = {r["assumed_post_side_m"]: r
                 for r in result["post_side_rows"]}
        self.assertAlmostEqual(sides[0.01]["safety_factor"],
                               0.828329, places=6)
        self.assertAlmostEqual(sides[0.02]["buckling_capacity_n"],
                               5848.65446, places=6)
        lengths = {r["assumed_post_length_m"]: r
                   for r in result["post_length_rows"]}
        self.assertAlmostEqual(lengths[0.6]["safety_factor"],
                               0.207082, places=6)
        residual = {r["assumed_residual_fraction"]: r
                    for r in result["residual_rows"]}
        self.assertAlmostEqual(residual[0.3]["max_stack_count"],
                               3.236488, places=6)
        defl = {r["assumed_stiffness_n_per_mm"]: r
                for r in result["deflection_rows"]}
        self.assertAlmostEqual(defl[50.0]["creep_deflection_mm"],
                               26.477955, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["worst_corner_force_n"],
                               579.205266, places=6)
        self.assertAlmostEqual(
            req["max_stack_for_force_budget"]["500N"],
            11.197162, places=6)
        self.assertAlmostEqual(
            req["min_contact_fraction_for_pressure_budget"]
            ["2kPa"], 1.838747, places=6)
        self.assertAlmostEqual(
            req["required_post_side_mm_for_safety_factor"]["SF4"],
            14.823962, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_stacking_load_sensitivity(
                assumed_contact_fractions=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_stacking_load_sensitivity(
                assumed_eccentricities_m=(0.3,))
        with self.assertRaises(ValueError):
            eloran_receiver_stacking_load_sensitivity(
                assumed_unit_mass_kg=-5.0)

    def test_receiver_mounting_preload_is_the_joint(self):
        result = eloran_receiver_mounting_fastener_sensitivity()
        counts = {r["assumed_fastener_count"]: r
                  for r in result["count_rows"]}
        self.assertAlmostEqual(counts[2.0]["shear_per_fastener_n"],
                               245.16625, places=6)
        self.assertAlmostEqual(counts[4.0]["slip_capacity_n"],
                               1200.0, places=6)
        self.assertAlmostEqual(counts[8.0]["slip_safety_factor"],
                               4.894638, places=6)
        accel = {r["assumed_lateral_acceleration_g"]: r
                 for r in result["acceleration_rows"]}
        self.assertAlmostEqual(accel[20.0]["lateral_force_n"],
                               980.665, places=6)
        self.assertAlmostEqual(accel[20.0]["shear_stress_mpa"],
                               12.486215, places=6)
        torque = {r["assumed_torque_nm"]: r
                  for r in result["torque_rows"]}
        self.assertAlmostEqual(torque[1.0]["preload_n"],
                               1000.0, places=6)
        self.assertAlmostEqual(torque[4.0]["tensile_stress_mpa"],
                               203.718327, places=6)
        diameter = {r["assumed_diameter_m"]: r
                    for r in result["diameter_rows"]}
        self.assertAlmostEqual(diameter[0.003]["preload_n"],
                               1666.666667, places=6)
        self.assertAlmostEqual(
            diameter[0.003]["tensile_stress_mpa"], 235.785101,
            places=6)
        friction = {r["assumed_friction_coefficient"]: r
                    for r in result["friction_rows"]}
        self.assertAlmostEqual(
            friction[0.1]["max_lateral_g_before_slip"], 8.15773,
            places=6)
        prying = {r["assumed_prying_lever_ratio"]: r
                  for r in result["prying_rows"]}
        self.assertAlmostEqual(prying[2.0]["fastener_tension_n"],
                               300.0, places=6)
        relaxation = {r["assumed_relaxation_fraction"]: r
                      for r in result["relaxation_rows"]}
        self.assertAlmostEqual(
            relaxation[0.4]["max_lateral_g_before_slip"], 9.789276,
            places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["min_diameter_for_stress_budget_mm"]["50MPa"],
            5.046265, places=6)
        self.assertAlmostEqual(
            req["min_fastener_count_for_shear_budget"]["100N"],
            4.903325, places=6)
        self.assertAlmostEqual(
            req["min_friction_for_reference_lateral_g"], 0.122583,
            places=6)
        self.assertAlmostEqual(
            req["max_mass_for_slip_at_reference_g_kg"], 12.236595,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_mounting_fastener_sensitivity(
                assumed_relaxation_fractions=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_mounting_fastener_sensitivity(
                assumed_prying_lever_ratios=(-0.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_mounting_fastener_sensitivity(
                assumed_mass_kg=-5.0)

    def test_receiver_cable_strain_relief_friction_holds_pull(self):
        result = eloran_receiver_cable_strain_relief_sensitivity()
        pull = {r["assumed_pull_n"]: r for r in result["pull_rows"]}
        self.assertAlmostEqual(pull[25.0]["hold_safety_factor"],
                               12.0, places=6)
        self.assertAlmostEqual(pull[200.0]["hold_safety_factor"],
                               1.5, places=6)
        clamp = {r["assumed_clamp_normal_n"]: r
                 for r in result["clamp_rows"]}
        self.assertAlmostEqual(clamp[100.0]["friction_hold_n"],
                               60.0, places=6)
        self.assertAlmostEqual(clamp[1000.0]["hold_safety_factor"],
                               6.0, places=6)
        friction = {r["assumed_friction_coefficient"]: r
                    for r in result["friction_rows"]}
        self.assertAlmostEqual(friction[0.1]["friction_hold_n"],
                               100.0, places=6)
        self.assertAlmostEqual(friction[0.5]["hold_safety_factor"],
                               5.0, places=6)
        length = {r["assumed_contact_length_m"]: r
                  for r in result["length_rows"]}
        self.assertAlmostEqual(length[0.01]["clamp_pressure_mpa"],
                               1.591549, places=6)
        self.assertAlmostEqual(length[0.04]["clamp_pressure_mpa"],
                               0.397887, places=6)
        bend = {r["assumed_bend_radius_m"]: r
                for r in result["bend_rows"]}
        self.assertAlmostEqual(bend[0.02]["outer_strain"],
                               0.2, places=6)
        self.assertAlmostEqual(bend[0.05]["outer_strain"],
                               0.090909, places=6)
        self.assertAlmostEqual(bend[0.2]["line_load_n_per_m"],
                               500.0, places=6)
        angle = {r["assumed_pull_angle_deg"]: r
                 for r in result["angle_rows"]}
        self.assertAlmostEqual(angle[30.0]["axial_n"],
                               86.60254, places=6)
        self.assertAlmostEqual(angle[60.0]["transverse_moment_nm"],
                               4.330127, places=6)
        self.assertAlmostEqual(angle[90.0]["transverse_moment_nm"],
                               5.0, places=6)
        dynamic = {r["assumed_dynamic_factor"]: r
                   for r in result["dynamic_rows"]}
        self.assertAlmostEqual(dynamic[3.0]["hold_safety_factor"],
                               1.0, places=6)
        self.assertAlmostEqual(
            dynamic[5.0]["residual_to_connector_n"], 200.0, places=6)
        relaxation = {r["assumed_relaxation_fraction"]: r
                      for r in result["relaxation_rows"]}
        self.assertAlmostEqual(relaxation[0.4]["remaining_hold_n"],
                               120.0, places=6)
        conductor = {r["assumed_conductor_area_mm2"]: r
                     for r in result["conductor_rows"]}
        self.assertAlmostEqual(
            conductor[0.5]["stress_if_relief_fails_mpa"],
            200.0, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["reference_hold_n"],
                               300.0, places=6)
        self.assertAlmostEqual(req["reference_clamp_pressure_mpa"],
                               0.795775, places=6)
        self.assertAlmostEqual(
            req["clamp_normal_for_pull_budget_n"]["200N"],
            666.666667, places=6)
        self.assertAlmostEqual(
            req["min_friction_for_reference_pull"], 0.2, places=6)
        self.assertAlmostEqual(
            req["min_contact_length_for_pressure_budget_mm"],
            31.830989, places=6)
        self.assertAlmostEqual(
            req["min_bend_radius_for_strain_budget_mm"]["0.02"],
            245.0, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_cable_strain_relief_sensitivity(
                assumed_relaxation_fractions=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_cable_strain_relief_sensitivity(
                assumed_pull_angles_deg=(120.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_cable_strain_relief_sensitivity(
                assumed_reference_pull_n=-100.0)


    def test_receiver_gasket_compression_what_remains_after_set(self):
        result = eloran_receiver_gasket_compression_sensitivity()
        comp = {r["assumed_compression_fraction"]: r
                for r in result["compression_rows"]}
        self.assertAlmostEqual(comp[0.1]["sealing_stress_mpa"],
                               0.5, places=6)
        self.assertAlmostEqual(comp[0.25]["total_force_n"],
                               3750.0, places=6)
        self.assertAlmostEqual(comp[0.4]["deflection_mm"],
                               1.2, places=6)
        modulus = {r["assumed_modulus_mpa"]: r
                   for r in result["modulus_rows"]}
        self.assertAlmostEqual(modulus[1.0]["total_force_n"],
                               750.0, places=6)
        self.assertAlmostEqual(modulus[10.0]["sealing_stress_mpa"],
                               2.5, places=6)
        bolts = {r["assumed_bolt_count"]: r
                 for r in result["bolt_rows"]}
        self.assertAlmostEqual(bolts[4.0]["force_per_bolt_n"],
                               937.5, places=6)
        self.assertAlmostEqual(bolts[8.0]["bolt_spacing_mm"],
                               75.0, places=6)
        self.assertAlmostEqual(bolts[12.0]["force_per_bolt_n"],
                               312.5, places=6)
        set_rows = {r["assumed_set_fraction"]: r
                    for r in result["set_rows"]}
        self.assertAlmostEqual(set_rows[0.25]["remaining_stress_mpa"],
                               0.9375, places=6)
        self.assertAlmostEqual(set_rows[0.5]["remaining_force_n"],
                               1875.0, places=6)
        relaxation = {r["assumed_relaxation_fraction"]: r
                      for r in result["relaxation_rows"]}
        self.assertAlmostEqual(
            relaxation[0.3]["remaining_stress_mpa"], 0.375, places=6)
        gaps = {r["assumed_flatness_gap_mm"]: r
                for r in result["gap_rows"]}
        self.assertAlmostEqual(gaps[0.25]["local_stress_mpa"],
                               0.833333, places=6)
        self.assertAlmostEqual(gaps[0.75]["local_stress_mpa"],
                               0.0, places=6)
        pressure = {r["assumed_pressure_differential_kpa"]: r
                    for r in result["pressure_rows"]}
        self.assertAlmostEqual(pressure[10.0]["separating_force_n"],
                               200.0, places=6)
        self.assertAlmostEqual(pressure[20.0]["force_safety_factor"],
                               9.375, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["reference_deflection_mm"],
                               0.75, places=6)
        self.assertAlmostEqual(req["reference_force_per_bolt_n"],
                               468.75, places=6)
        self.assertAlmostEqual(
            req["min_compression_for_stress_budget"], 0.1, places=6)
        self.assertAlmostEqual(
            req["min_initial_compression_after_set"]["0.25"],
            0.133333, places=6)
        self.assertAlmostEqual(
            req["max_flatness_gap_for_min_local_strain_mm"],
            0.45, places=6)
        self.assertAlmostEqual(
            req["min_bolt_count_for_per_bolt_budget"], 8.0, places=6)
        self.assertAlmostEqual(
            req["max_pressure_differential_for_force_kpa"],
            187.5, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_gasket_compression_sensitivity(
                assumed_set_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_gasket_compression_sensitivity(
                assumed_compression_fractions=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_gasket_compression_sensitivity(
                assumed_thickness_m=-0.003)

    def test_receiver_pressure_vent_sealed_is_pressure_vessel(self):
        result = eloran_receiver_pressure_vent_sensitivity()
        swings = {r["assumed_temperature_swing_k"]: r
                  for r in result["swing_rows"]}
        self.assertAlmostEqual(swings[10.0]["sealed_differential_pa"],
                               3377.5, places=6)
        self.assertAlmostEqual(swings[40.0]["lid_force_n"],
                               270.2, places=6)
        self.assertAlmostEqual(swings[60.0]["exchanged_air_l"],
                               0.4, places=6)
        self.assertAlmostEqual(swings[40.0]["moisture_per_cycle_mg"],
                               5.333333, places=6)
        cond = {r["assumed_conductance_m3_per_s_pa"]: r
                for r in result["conductance_rows"]}
        self.assertAlmostEqual(cond[1e-9]["time_constant_s"],
                               19.738465, places=6)
        self.assertAlmostEqual(cond[1e-8]["lag_at_reference_ramp_pa"],
                               197.384653, places=6)
        self.assertAlmostEqual(cond[1e-6]["lag_at_reference_ramp_pa"],
                               1.973847, places=6)
        ramps = {r["assumed_pressure_ramp_pa_per_s"]: r
                 for r in result["ramp_rows"]}
        self.assertAlmostEqual(ramps[500.0]["lag_pa"],
                               986.923267, places=6)
        self.assertAlmostEqual(ramps[100.0]["required_flow_ml_per_s"],
                               1.973847, places=6)
        tramp = {r["assumed_temperature_ramp_k_per_min"]: r
                 for r in result["temperature_ramp_rows"]}
        self.assertAlmostEqual(tramp[5.0]["lag_pa"],
                               55.555556, places=6)
        pores = {r["assumed_pore_radius_um"]: r
                 for r in result["pore_rows"]}
        self.assertAlmostEqual(pores[1.0]["water_entry_pressure_pa"],
                               72000.0, places=6)
        self.assertAlmostEqual(pores[5.0]["water_head_m"],
                               1.468391, places=6)
        clog = {r["assumed_remaining_conductance_fraction"]: r
                for r in result["clogging_rows"]}
        self.assertAlmostEqual(clog[0.01]["lag_at_reference_ramp_pa"],
                               19738.465334, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(req["reference_sealed_differential_pa"],
                               13510.0, places=6)
        self.assertAlmostEqual(req["reference_time_constant_s"],
                               1.973847, places=6)
        self.assertAlmostEqual(
            req["max_time_constant_for_lag_budget_s"], 5.0, places=6)
        self.assertAlmostEqual(
            req["min_conductance_for_lag_budget_m3_per_s_pa"],
            3.947693e-9, places=12)
        self.assertAlmostEqual(
            req["min_remaining_fraction_for_lag_budget"],
            0.394769, places=6)
        self.assertAlmostEqual(
            req["max_pore_radius_for_entry_budget_um"]["10000"],
            7.2, places=6)
        self.assertAlmostEqual(
            req["max_pore_radius_for_entry_budget_um"]["50000"],
            1.44, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_pressure_vent_sensitivity(
                assumed_remaining_conductance_fractions=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_pressure_vent_sensitivity(
                assumed_contact_angle_deg=80.0)
        with self.assertRaises(ValueError):
            eloran_receiver_pressure_vent_sensitivity(
                assumed_volume_m3=-0.002)


    def test_receiver_thermal_expansion_slot_is_the_spring(self):
        result = eloran_receiver_thermal_expansion_sensitivity()
        lengths = {r["assumed_length_m"]: r
                   for r in result["length_rows"]}
        self.assertAlmostEqual(
            lengths[0.05]["differential_displacement_mm"],
            0.02, places=6)
        self.assertAlmostEqual(
            lengths[0.4]["differential_displacement_mm"],
            0.16, places=6)
        mism = {r["assumed_cte_mismatch_ppm_per_k"]: r
                for r in result["mismatch_rows"]}
        self.assertAlmostEqual(
            mism[2.0]["constrained_stress_mpa"], 1.6, places=6)
        self.assertAlmostEqual(
            mism[10.0]["constrained_force_n"], 1280.0, places=6)
        self.assertAlmostEqual(
            mism[20.0]["constrained_stress_mpa"], 16.0, places=6)
        swings = {r["assumed_temperature_swing_k"]: r
                  for r in result["swing_rows"]}
        self.assertAlmostEqual(
            swings[40.0]["resonance_shift_ppm"], -600.0, places=6)
        self.assertAlmostEqual(
            swings[60.0]["resonance_shift_hz"], -90.0, places=6)
        clear = {r["assumed_slot_clearance_mm"]: r
                 for r in result["clearance_rows"]}
        self.assertAlmostEqual(
            clear[0.05]["remaining_clearance_mm"], -0.03, places=6)
        self.assertAlmostEqual(
            clear[0.25]["clearance_ratio"], 3.125, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_differential_displacement_mm"],
            0.08, places=6)
        self.assertAlmostEqual(
            req["reference_absolute_expansion_mm"], 0.12, places=6)
        self.assertAlmostEqual(
            req["reference_timing_equivalent_ns"],
            0.000267, places=6)
        self.assertAlmostEqual(
            req["max_length_for_clearance_budget_m"],
            0.625, places=6)
        self.assertAlmostEqual(
            req["max_mismatch_for_clearance_budget_ppm_per_k"],
            31.25, places=6)
        self.assertAlmostEqual(
            req["max_swing_for_clearance_budget_k"], 125.0, places=6)
        self.assertAlmostEqual(
            req["max_mismatch_for_stress_budget_ppm_per_k"],
            12.5, places=6)
        self.assertAlmostEqual(
            req["max_swing_for_frequency_budget_k"],
            6.666667, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_expansion_sensitivity(
                assumed_lengths_m=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_expansion_sensitivity(
                assumed_modulus_pa=-20e9)
        with self.assertRaises(ValueError):
            eloran_receiver_thermal_expansion_sensitivity(
                assumed_slot_clearances_mm=(-0.1,))


    def test_receiver_solder_joint_height_is_the_lever(self):
        result = eloran_receiver_solder_joint_sensitivity()
        dist = {r["assumed_distance_m"]: r
                for r in result["distance_rows"]}
        self.assertAlmostEqual(
            dist[0.005]["shear_strain_range"], 0.02, places=6)
        self.assertAlmostEqual(
            dist[0.005]["fatigue_life_cycles"], 25000.0, places=4)
        self.assertAlmostEqual(
            dist[0.04]["fatigue_life_cycles"], 390.625, places=6)
        mism = {r["assumed_cte_mismatch_ppm_per_k"]: r
                for r in result["mismatch_rows"]}
        self.assertAlmostEqual(
            mism[2.0]["fatigue_life_cycles"], 39062.5, places=4)
        self.assertAlmostEqual(
            mism[20.0]["shear_strain_range"], 0.16, places=6)
        swings = {r["assumed_temperature_swing_k"]: r
                  for r in result["swing_rows"]}
        self.assertAlmostEqual(
            swings[60.0]["fatigue_life_cycles"],
            694.444444, places=6)
        heights = {r["assumed_joint_height_mm"]: r
                   for r in result["height_rows"]}
        self.assertAlmostEqual(
            heights[0.05]["fatigue_life_cycles"], 390.625,
            places=6)
        self.assertAlmostEqual(
            heights[0.4]["fatigue_life_cycles"], 25000.0,
            places=4)
        cycles = {r["assumed_cycles_per_day"]: r
                  for r in result["cycle_rows"]}
        self.assertAlmostEqual(
            cycles[1.0]["years_to_failure"], 4.280822, places=6)
        self.assertAlmostEqual(
            cycles[24.0]["damage_per_year"], 5.6064, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_shear_strain_range"], 0.08, places=6)
        self.assertAlmostEqual(
            req["reference_fatigue_life_cycles"], 1562.5,
            places=6)
        self.assertAlmostEqual(
            req["reference_damage_per_year"], 0.2336, places=6)
        self.assertAlmostEqual(
            req["max_strain_for_life_budget"], 0.031623,
            places=6)
        self.assertAlmostEqual(
            req["min_joint_height_for_life_budget_mm"],
            0.252982, places=6)
        self.assertAlmostEqual(
            req["max_distance_for_life_budget_m"], 0.007906,
            places=6)
        self.assertAlmostEqual(
            req["max_swing_for_life_budget_k"], 15.811388,
            places=6)
        self.assertAlmostEqual(
            req["max_mismatch_for_life_budget_ppm_per_k"],
            3.952847, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_solder_joint_sensitivity(
                assumed_joint_heights_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_solder_joint_sensitivity(
                assumed_fatigue_exponent=-2.0)
        with self.assertRaises(ValueError):
            eloran_receiver_solder_joint_sensitivity(
                assumed_distances_m=(-0.02,))

    def test_receiver_tin_whisker_gap_is_a_calendar(self):
        result = eloran_receiver_tin_whisker_sensitivity()
        rates = {r["assumed_growth_rate_um_per_year"]: r
                 for r in result["rate_rows"]}
        self.assertAlmostEqual(
            rates[10.0]["mean_length_um"], 100.0, places=6)
        self.assertAlmostEqual(
            rates[10.0]["years_for_mean_to_span_gap"], 50.0,
            places=6)
        self.assertAlmostEqual(
            rates[3.0]["any_bridge_probability"], 0.000006,
            places=6)
        self.assertAlmostEqual(
            rates[30.0]["any_bridge_probability"], 1.0, places=6)
        gaps = {r["assumed_gap_mm"]: r
                for r in result["gap_rows"]}
        self.assertAlmostEqual(
            gaps[0.1]["one_bridge_probability"], 0.367879,
            places=6)
        self.assertAlmostEqual(
            gaps[0.5]["any_bridge_probability"], 0.491391,
            places=6)
        self.assertAlmostEqual(
            gaps[1.0]["any_bridge_probability"], 0.004530,
            places=6)
        years = {r["assumed_service_years"]: r
                 for r in result["year_rows"]}
        self.assertAlmostEqual(
            years[20.0]["any_bridge_probability"], 0.999809,
            places=6)
        counts = {r["assumed_whisker_count"]: r
                  for r in result["count_rows"]}
        self.assertAlmostEqual(
            counts[1.0]["any_bridge_probability"], 0.006738,
            places=6)
        self.assertAlmostEqual(
            counts[1000.0]["any_bridge_probability"], 0.998842,
            places=6)
        coats = {r["assumed_coating_thickness_um"]: r
                 for r in result["coating_rows"]}
        self.assertAlmostEqual(
            coats[25.0]["penetration_fraction"], 0.367879,
            places=6)
        self.assertAlmostEqual(
            coats[100.0]["any_bridge_probability"], 0.012266,
            places=6)
        diams = {r["assumed_diameter_um"]: r
                 for r in result["diameter_rows"]}
        self.assertAlmostEqual(
            diams[2.0]["bridge_resistance_ohm"], 17.507044,
            places=6)
        self.assertAlmostEqual(
            diams[10.0]["bridge_current_a"], 4.712389, places=6)
        self.assertAlmostEqual(
            diams[1.0]["current_density_a_per_m2"]
            / diams[10.0]["current_density_a_per_m2"], 1.0,
            places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_one_bridge_probability"], 0.006738,
            places=6)
        self.assertAlmostEqual(
            req["reference_coated_any_bridge_probability"],
            0.219783, places=6)
        self.assertAlmostEqual(
            req["max_growth_rate_for_budget_um_per_year"],
            5.431612, places=6)
        self.assertAlmostEqual(
            req["min_gap_for_budget_mm"], 0.920537, places=6)
        self.assertAlmostEqual(
            req["max_whisker_count_for_budget"], 1.486571,
            places=6)
        self.assertAlmostEqual(
            req["min_coating_for_budget_um"], 105.134242,
            places=6)
        self.assertAlmostEqual(
            req["min_series_resistance_for_current_budget_ohm"],
            312.492956, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_tin_whisker_sensitivity(
                assumed_gaps_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_tin_whisker_sensitivity(
                assumed_probability_budget=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_tin_whisker_sensitivity(
                assumed_whisker_counts=(-100.0,))

    def test_receiver_conductive_anodic_filament_inside_board(self):
        result = (
            eloran_receiver_conductive_anodic_filament_sensitivity())
        spacings = {r["assumed_spacing_mm"]: r
                    for r in result["spacing_rows"]}
        self.assertAlmostEqual(
            spacings[0.4]["electric_field_v_per_mm"], 12.5, places=6)
        self.assertAlmostEqual(
            spacings[0.2]["characteristic_life_years"], 25.0,
            places=6)
        self.assertAlmostEqual(
            spacings[1.6]["characteristic_life_years"], 1600.0,
            places=6)
        self.assertAlmostEqual(
            spacings[0.4]["one_path_probability"], 0.009950, places=6)
        self.assertAlmostEqual(
            spacings[0.8]["any_path_probability"], 0.060587, places=6)
        voltages = {r["assumed_voltage_v"]: r
                    for r in result["voltage_rows"]}
        self.assertAlmostEqual(
            voltages[24.0]["characteristic_life_years"], 20.833333,
            places=6)
        self.assertAlmostEqual(
            voltages[3.3]["any_path_probability"], 0.353124, places=6)
        humidities = {r["assumed_relative_humidity_percent"]: r
                      for r in result["humidity_rows"]}
        self.assertAlmostEqual(
            humidities[95.0]["rate_factor"], 1.648721, places=6)
        self.assertAlmostEqual(
            humidities[60.0]["any_path_probability"], 0.078806,
            places=6)
        temperatures = {r["assumed_temperature_c"]: r
                        for r in result["temperature_rows"]}
        self.assertAlmostEqual(
            temperatures[85.0]["rate_factor"], 26.030519, places=6)
        self.assertAlmostEqual(
            temperatures[25.0]["characteristic_life_years"],
            368.789597, places=6)
        counts = {r["assumed_path_count"]: r
                  for r in result["count_rows"]}
        self.assertAlmostEqual(
            counts[100.0]["any_path_probability"], 0.632121, places=6)
        self.assertAlmostEqual(
            counts[1000.0]["any_path_probability"], 0.999955, places=6)
        service = {r["assumed_service_years"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(
            service[10.0]["grown_length_um"], 40.0, places=6)
        self.assertAlmostEqual(
            service[20.0]["remaining_gap_field_multiplier"], 1.25,
            places=6)
        self.assertAlmostEqual(
            service[10.0]["leakage_current_a"], 5.555556e-9, places=12)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_any_path_probability"], 0.632121, places=6)
        self.assertAlmostEqual(
            req["min_spacing_for_life_budget_mm"], 0.2, places=6)
        self.assertAlmostEqual(
            req["life_needed_for_probability_budget_years"],
            997.492669, places=6)
        self.assertAlmostEqual(
            req["min_spacing_for_probability_budget_mm"], 1.263324,
            places=6)
        self.assertAlmostEqual(
            req["max_voltage_for_probability_budget_v"], 0.501257,
            places=6)
        self.assertAlmostEqual(
            req["max_relative_humidity_for_probability_budget_percent"],
            38.998508, places=6)
        self.assertAlmostEqual(
            req["max_temperature_for_probability_budget_c"], 14.494963,
            places=6)
        self.assertAlmostEqual(
            req["max_path_count_for_budget"], 1.005034, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_conductive_anodic_filament_sensitivity(
                assumed_spacings_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_conductive_anodic_filament_sensitivity(
                assumed_relative_humidities_percent=(101.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_conductive_anodic_filament_sensitivity(
                assumed_probability_budget=1.0)

    def test_receiver_electromigration_trace_eats_itself(self):
        result = eloran_receiver_electromigration_sensitivity()
        widths = {r["assumed_width_mm"]: r
                  for r in result["width_rows"]}
        self.assertAlmostEqual(
            widths[0.5]["current_density_a_per_cm2"],
            5714.285714, places=4)
        self.assertAlmostEqual(
            widths[0.1]["characteristic_life_years"], 4.0, places=6)
        self.assertAlmostEqual(
            widths[1.0]["characteristic_life_years"], 400.0,
            places=6)
        self.assertAlmostEqual(
            widths[0.5]["any_trace_probability"], 0.632121, places=6)
        self.assertAlmostEqual(
            widths[1.0]["any_trace_probability"], 0.060587, places=6)
        self.assertAlmostEqual(
            widths[0.1]["voltage_drop_v"], 0.485714, places=6)
        self.assertAlmostEqual(
            widths[0.1]["temperature_rise_k"], 24.285714, places=6)
        currents = {r["assumed_current_a"]: r
                    for r in result["current_rows"]}
        self.assertAlmostEqual(
            currents[0.1]["characteristic_life_years"], 10000.0,
            places=6)
        self.assertAlmostEqual(
            currents[2.0]["characteristic_life_years"], 25.0,
            places=6)
        self.assertAlmostEqual(
            currents[2.0]["temperature_rise_k"], 19.428571, places=6)
        temperatures = {r["assumed_temperature_c"]: r
                        for r in result["temperature_rows"]}
        self.assertAlmostEqual(
            temperatures[85.0]["rate_factor"], 8.919946, places=6)
        self.assertAlmostEqual(
            temperatures[25.0]["characteristic_life_years"],
            3965.150585, places=4)
        self.assertAlmostEqual(
            temperatures[40.0]["any_trace_probability"], 0.018070,
            places=6)
        vias = {r["assumed_via_count"]: r
                for r in result["via_rows"]}
        self.assertAlmostEqual(
            vias[4.0]["characteristic_life_years"], 1600.0, places=6)
        self.assertAlmostEqual(
            vias[8.0]["any_via_probability"], 0.000019531, places=9)
        self.assertAlmostEqual(
            vias[4.0]["density_multiplier_after_one_void"],
            1.333333, places=6)
        self.assertAlmostEqual(
            vias[2.0]["life_multiplier_after_one_void"], 0.25,
            places=6)
        net_dc = {r["assumed_net_dc_fraction"]: r
                  for r in result["net_dc_rows"]}
        self.assertAlmostEqual(
            net_dc[0.1]["characteristic_life_years"], 10000.0,
            places=6)
        self.assertAlmostEqual(
            net_dc[0.01]["characteristic_life_years"], 1000000.0,
            places=6)
        service = {r["assumed_service_years"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(
            service[10.0]["resistance_multiplier"], 1.111111,
            places=6)
        self.assertAlmostEqual(
            service[20.0]["voltage_drop_v"], 0.121429, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_voltage_drop_v"], 0.097143, places=6)
        self.assertAlmostEqual(
            req["reference_any_trace_probability"], 0.632121,
            places=6)
        self.assertAlmostEqual(
            req["min_width_for_life_budget_mm"], 0.25, places=6)
        self.assertAlmostEqual(
            req["max_temperature_for_life_budget_c"], 75.413734,
            places=6)
        self.assertAlmostEqual(
            req["life_needed_for_probability_budget_years"],
            997.492669, places=6)
        self.assertAlmostEqual(
            req["min_width_for_probability_budget_mm"], 1.579155,
            places=6)
        self.assertAlmostEqual(
            req["max_current_for_probability_budget_a"], 0.316625,
            places=6)
        self.assertAlmostEqual(
            req["max_temperature_for_probability_budget_c"],
            37.227908, places=6)
        self.assertAlmostEqual(
            req["max_trace_count_for_budget"], 1.005034, places=6)
        self.assertAlmostEqual(
            req["min_width_for_voltage_drop_budget_mm"], 0.971429,
            places=6)
        self.assertAlmostEqual(
            req["max_current_for_voltage_drop_budget_a"], 0.514706,
            places=6)
        self.assertAlmostEqual(
            req["max_length_for_voltage_drop_budget_m"], 0.051471,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_electromigration_sensitivity(
                assumed_widths_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_electromigration_sensitivity(
                assumed_net_dc_fractions=(1.5,))
        with self.assertRaises(ValueError):
            eloran_receiver_electromigration_sensitivity(
                assumed_probability_budget=1.0)

    def test_receiver_dielectric_breakdown_insulation_countdown(self):
        result = eloran_receiver_dielectric_breakdown_sensitivity()
        spacings = {r["assumed_spacing_mm"]: r
                    for r in result["spacing_rows"]}
        self.assertAlmostEqual(
            spacings[0.5]["electric_field_v_per_mm"], 200.0,
            places=6)
        self.assertAlmostEqual(
            spacings[0.1]["characteristic_life_years"], 0.16,
            places=6)
        self.assertAlmostEqual(
            spacings[1.0]["characteristic_life_years"], 1600.0,
            places=6)
        self.assertAlmostEqual(
            spacings[0.5]["any_site_probability"], 0.632121,
            places=6)
        self.assertAlmostEqual(
            spacings[1.0]["any_site_probability"], 0.003899,
            places=6)
        self.assertAlmostEqual(
            spacings[0.5]["applied_over_inception_ratio"],
            1.333333, places=6)
        self.assertAlmostEqual(
            spacings[0.5]["breakdown_margin_ratio"], 15.0,
            places=6)
        voltages = {r["assumed_voltage_v"]: r
                    for r in result["voltage_rows"]}
        self.assertAlmostEqual(
            voltages[25.0]["characteristic_life_years"], 25600.0,
            places=6)
        self.assertAlmostEqual(
            voltages[200.0]["characteristic_life_years"], 6.25,
            places=6)
        self.assertAlmostEqual(
            voltages[25.0]["any_site_probability"], 0.000015259,
            places=9)
        temperatures = {r["assumed_temperature_c"]: r
                        for r in result["temperature_rows"]}
        self.assertAlmostEqual(
            temperatures[85.0]["rate_factor"], 5.484924, places=6)
        self.assertAlmostEqual(
            temperatures[25.0]["characteristic_life_years"],
            1750.212843, places=4)
        self.assertAlmostEqual(
            temperatures[40.0]["any_site_probability"], 0.043428,
            places=6)
        humidities = {
            r["assumed_relative_humidity_percent"]: r
            for r in result["humidity_rows"]}
        self.assertAlmostEqual(
            humidities[60.0]["rate_factor"], 0.351720, places=6)
        self.assertAlmostEqual(
            humidities[95.0]["characteristic_life_years"],
            71.628517, places=6)
        self.assertAlmostEqual(
            humidities[95.0]["any_site_probability"], 0.857594,
            places=6)
        voids = {r["assumed_void_fraction"]: r
                 for r in result["void_rows"]}
        self.assertAlmostEqual(
            voids[0.1]["field_enhancement"], 1.3, places=6)
        self.assertAlmostEqual(
            voids[0.1]["characteristic_life_years"], 35.012780,
            places=6)
        self.assertAlmostEqual(
            voids[0.5]["characteristic_life_years"], 2.56,
            places=6)
        service = {r["assumed_service_years"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(
            service[10.0]["field_multiplier"], 1.111111, places=6)
        self.assertAlmostEqual(
            service[20.0]["leakage_multiplier"], 1.5625, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["reference_breakdown_voltage_v"], 1500.0, places=6)
        self.assertAlmostEqual(
            req["reference_any_site_probability"], 0.632121,
            places=6)
        self.assertAlmostEqual(
            req["min_spacing_for_life_budget_mm"], 0.353553,
            places=6)
        self.assertAlmostEqual(
            req["max_voltage_for_life_budget_v"], 141.421356,
            places=6)
        self.assertAlmostEqual(
            req["max_temperature_for_life_budget_c"], 80.083138,
            places=6)
        self.assertAlmostEqual(
            req["max_void_fraction_for_life_budget"], 0.138071,
            places=6)
        self.assertAlmostEqual(
            req["life_needed_for_probability_budget_years"],
            997.492669, places=6)
        self.assertAlmostEqual(
            req["min_spacing_for_probability_budget_mm"], 0.888582,
            places=6)
        self.assertAlmostEqual(
            req["max_voltage_for_probability_budget_v"], 56.269437,
            places=6)
        self.assertAlmostEqual(
            req["max_temperature_for_probability_budget_c"],
            31.282441, places=6)
        self.assertAlmostEqual(
            req["max_relative_humidity_for_probability_budget_percent"],
            39.486535, places=6)
        self.assertLess(
            req["max_void_fraction_for_probability_budget"], 0.0)
        self.assertAlmostEqual(
            req["max_site_count_for_budget"], 1.005034, places=6)
        self.assertAlmostEqual(
            req["min_spacing_for_field_budget_mm"], 1.0, places=6)
        self.assertAlmostEqual(
            req["min_spacing_to_stay_below_inception_mm"],
            0.666667, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_dielectric_breakdown_sensitivity(
                assumed_spacings_mm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_dielectric_breakdown_sensitivity(
                assumed_relative_humidities_percent=(101.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_dielectric_breakdown_sensitivity(
                assumed_void_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_dielectric_breakdown_sensitivity(
                assumed_probability_budget=1.0)

    def test_receiver_varistor_degradation_protector_spends_itself(self):
        result = eloran_receiver_varistor_degradation_sensitivity()
        surge = {r["assumed_surge_current_a"]: r
                 for r in result["surge_rows"]}
        # Assumed clamp 400 V at 100 A, exponent 25: a hundredfold
        # current raises the clamp only to about 480.905774 V, but
        # the assumed 20 us pulse then spends about 96.181155 J of
        # the assumed 100 J rating and the whole assumed pulse life.
        self.assertAlmostEqual(
            surge[10.0]["clamp_voltage_v"], 364.804336, places=6)
        self.assertAlmostEqual(
            surge[1000.0]["clamp_voltage_v"], 438.591278, places=6)
        self.assertAlmostEqual(
            surge[10000.0]["clamp_voltage_v"], 480.905774, places=6)
        self.assertAlmostEqual(
            surge[10000.0]["pulse_energy_j"], 96.181155, places=6)
        self.assertAlmostEqual(
            surge[10000.0]["energy_fraction_of_rating"],
            0.961812, places=6)
        self.assertAlmostEqual(
            surge[10.0]["pulse_life"], 1000000.0, places=6)
        self.assertAlmostEqual(
            surge[1000.0]["pulse_life"], 100.0, places=6)
        # The rarest assumed surge spends most of the account:
        # damage 0.0001/0.001/0.01/0.1 a year, life about 9 years.
        self.assertAlmostEqual(
            surge[10000.0]["damage_per_year"], 0.1, places=6)
        req = result["requirements"]
        self.assertAlmostEqual(
            req["damage_per_year"], 0.1111, places=6)
        self.assertAlmostEqual(
            req["characteristic_life_years"], 9.0009, places=6)
        self.assertAlmostEqual(
            req["reference_one_site_probability"],
            0.708968, places=6)
        self.assertAlmostEqual(
            req["reference_any_site_probability"], 1.0, places=6)
        alpha = {r["assumed_nonlinearity_exponent"]: r
                 for r in result["alpha_rows"]}
        # A sharper exponent clamps lower and shares worse.
        self.assertAlmostEqual(
            alpha[10.0]["clamp_voltage_at_largest_current_v"],
            633.957277, places=6)
        self.assertAlmostEqual(
            alpha[40.0]["clamp_voltage_at_largest_current_v"],
            448.807382, places=6)
        self.assertAlmostEqual(
            alpha[40.0]["sharing_ratio_at_5_percent_mismatch"],
            7.039989, places=6)
        self.assertAlmostEqual(
            alpha[40.0]["leakage_multiplier_at_10_percent_drift"],
            67.654957, places=6)
        drift = {r["assumed_voltage_drift_fraction"]: r
                 for r in result["drift_rows"]}
        # Assumed 10 percent drift multiplies leakage about
        # 13.929556 times and sits just below thermal runaway.
        self.assertAlmostEqual(
            drift[0.02]["leakage_multiplier"], 1.657098, places=6)
        self.assertAlmostEqual(
            drift[0.05]["leakage_multiplier"], 3.605038, places=6)
        self.assertAlmostEqual(
            drift[0.10]["leakage_multiplier"], 13.929556, places=6)
        self.assertAlmostEqual(
            drift[0.10]["leakage_power_w"], 0.32038, places=6)
        self.assertAlmostEqual(
            drift[0.10]["temperature_rise_k"], 12.815191, places=6)
        self.assertAlmostEqual(
            drift[0.10]["stability_ratio"], 0.888281, places=6)
        self.assertAlmostEqual(
            req["critical_power_w"], 0.360674, places=6)
        self.assertAlmostEqual(
            req["critical_leakage_current_a"], 0.001568, places=6)
        self.assertAlmostEqual(
            req["drift_at_critical_power"], 0.104255, places=6)
        temperature = {r["assumed_ambient_temperature_c"]: r
                       for r in result["temperature_rows"]}
        self.assertAlmostEqual(
            temperature[60.0]["leakage_multiplier"],
            11.313708, places=6)
        self.assertAlmostEqual(
            temperature[85.0]["stability_ratio"], 4.081251, places=6)
        overvoltage = {r["assumed_overvoltage_ratio"]: r
                       for r in result["overvoltage_rows"]}
        self.assertAlmostEqual(
            overvoltage[1.1]["current_multiplier"],
            10.834706, places=6)
        self.assertAlmostEqual(
            overvoltage[1.25]["current_multiplier"],
            264.697796, places=6)
        self.assertAlmostEqual(
            overvoltage[1.5]["power_w"], 871.165306, places=6)
        mismatch = {r["assumed_mismatch_fraction"]: r
                    for r in result["mismatch_rows"]}
        self.assertAlmostEqual(
            mismatch[0.01]["sharing_ratio"], 1.282432, places=6)
        self.assertAlmostEqual(
            mismatch[0.05]["sharing_ratio"], 3.386355, places=6)
        self.assertAlmostEqual(
            mismatch[0.05]["hogging_share_of_pair"],
            0.77202, places=6)
        self.assertAlmostEqual(
            mismatch[0.10]["hogging_share_of_pair"],
            0.915503, places=6)
        lead = {r["assumed_lead_length_m"]: r
                for r in result["lead_rows"]}
        # Assumed 1 m of lead adds about 125 V at the assumed
        # 1000 A rise, more than the clamp rise itself.
        self.assertAlmostEqual(
            lead[0.1]["added_voltage_v"], 12.5, places=6)
        self.assertAlmostEqual(
            lead[1.0]["added_voltage_v"], 125.0, places=6)
        self.assertAlmostEqual(
            lead[1.0]["added_voltage_at_largest_current_v"],
            1250.0, places=6)
        self.assertAlmostEqual(
            lead[1.0]["effective_clamp_voltage_v"],
            563.591278, places=6)
        service = {r["assumed_service_years"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(
            service[1.0]["one_site_probability"], 0.012267, places=6)
        self.assertAlmostEqual(
            service[3.0]["any_site_probability"], 0.999985, places=6)
        # Inverted budgets, including the empty exponent window:
        # clamp wants alpha at least about 20.637702, sharing at
        # assumed 5 percent mismatch at most about 8.310386.
        self.assertAlmostEqual(
            req["max_current_for_energy_budget_a"],
            5330.98805, places=6)
        self.assertAlmostEqual(
            req["max_current_for_energy_rating_a"],
            10381.488516, places=6)
        self.assertAlmostEqual(
            req["max_drift_for_leakage_budget"], 0.062349, places=6)
        self.assertAlmostEqual(
            req["max_mismatch_for_sharing_budget"],
            0.016351, places=6)
        self.assertAlmostEqual(
            req["max_lead_length_for_added_voltage_budget_m"],
            0.2, places=6)
        self.assertAlmostEqual(
            req["max_lead_length_at_largest_current_m"],
            0.02, places=6)
        self.assertAlmostEqual(
            req["min_exponent_for_clamp_budget"], 20.637702, places=6)
        self.assertAlmostEqual(
            req["max_exponent_for_sharing_budget_at_5_percent_mismatch"],
            8.310386, places=6)
        self.assertGreater(
            req["min_exponent_for_clamp_budget"],
            req["max_exponent_for_sharing_budget_at_5_percent_mismatch"])
        self.assertAlmostEqual(
            req["max_overvoltage_ratio_for_power_budget"],
            1.15614, places=6)
        self.assertAlmostEqual(
            req["life_needed_for_probability_budget_years"],
            997.492669, places=6)
        self.assertAlmostEqual(
            req["max_damage_per_year_for_probability_budget"],
            0.001003, places=6)
        self.assertAlmostEqual(
            req["damage_reduction_factor_needed"],
            110.821436, places=6)
        self.assertAlmostEqual(
            req["max_annual_count_at_lead_reference_current_alone"],
            0.100251, places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_varistor_degradation_sensitivity(
                assumed_surge_currents_a=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_varistor_degradation_sensitivity(
                assumed_annual_surge_counts=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_varistor_degradation_sensitivity(
                assumed_voltage_drift_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_varistor_degradation_sensitivity(
                assumed_probability_budget=1.0)

    def test_receiver_fuse_coordination_ignore_surge_stop_fault(self):
        result = eloran_receiver_fuse_coordination_sensitivity()
        surge = {r["assumed_surge_current_a"]: r
                 for r in result["surge_rows"]}
        # Assumed melting I2t 10 A2s, waveform factor 0.5, pulse
        # 20 us: surge I2t reads 0.001/0.1/10/1000 A2s, so the
        # assumed 1,000 A surge already spends the whole integral.
        self.assertAlmostEqual(
            surge[10.0]["surge_i2t_a2s"], 0.001, places=6)
        self.assertAlmostEqual(
            surge[100.0]["fraction_of_melting_i2t"], 0.01, places=6)
        self.assertAlmostEqual(
            surge[1000.0]["fraction_of_melting_i2t"], 1.0, places=6)
        self.assertAlmostEqual(
            surge[10000.0]["fraction_of_melting_i2t"], 100.0,
            places=6)
        self.assertFalse(surge[100.0]["melts_on_this_surge"])
        self.assertTrue(surge[1000.0]["melts_on_this_surge"])
        req = result["requirements"]
        # Assumed spectrum 100/10/1/0.1 a year: melting surges
        # arrive at an assumed 1.1 a year, so one assumed site is
        # opened within an assumed 10 years with probability
        # about 0.999983 and any of an assumed 100 with about 1.
        self.assertAlmostEqual(
            req["melting_rate_per_year"], 1.1, places=6)
        self.assertAlmostEqual(
            req["reference_one_site_probability"], 0.999983,
            places=6)
        self.assertAlmostEqual(
            req["reference_any_site_probability"], 1.0, places=6)
        fault = {r["assumed_fault_current_a"]: r
                 for r in result["fault_rows"]}
        # A larger assumed fault melts faster and lets through
        # less energy: 2.5/0.4/0.1/0.004 s and 1150/460/230/46 J
        # at an assumed 230 V supply.
        self.assertAlmostEqual(fault[2.0]["melt_time_s"], 2.5,
                               places=6)
        self.assertAlmostEqual(fault[50.0]["melt_time_s"], 0.004,
                               places=6)
        self.assertAlmostEqual(
            fault[2.0]["let_through_energy_j"], 1150.0, places=6)
        self.assertAlmostEqual(
            fault[50.0]["let_through_energy_j"], 46.0, places=6)
        self.assertAlmostEqual(
            fault[10.0]["wire_damage_fraction"], 0.15, places=6)
        load = {r["assumed_load_fraction"]: r
                for r in result["load_rows"]}
        # Assumed cold resistance 0.1 ohm self-heats: at the
        # assumed rating the rise reads about 10.416667 K and the
        # drop about 0.104167 V, above the cold 0.1 V reading.
        self.assertAlmostEqual(
            load[0.5]["temperature_rise_k"], 2.525253, places=6)
        self.assertAlmostEqual(
            load[1.0]["temperature_rise_k"], 10.416667, places=6)
        self.assertAlmostEqual(
            load[1.0]["voltage_drop_v"], 0.104167, places=6)
        self.assertAlmostEqual(
            load[1.5]["voltage_drop_v"], 0.164835, places=6)
        ambient = {r["assumed_ambient_temperature_c"]: r
                   for r in result["ambient_rows"]}
        # Assumed element ceiling 150 C: derating reads about
        # 1/0.938083/0.848528/0.72111/0.447214, so an assumed
        # 0.8 load fraction is already above the derated rating
        # at an assumed 85 C ambient.
        self.assertAlmostEqual(
            ambient[60.0]["derating_factor"], 0.848528, places=6)
        self.assertAlmostEqual(
            ambient[85.0]["derated_rating_a"], 0.72111, places=6)
        self.assertAlmostEqual(
            ambient[85.0]["reference_load_fraction_of_derated"],
            1.1094, places=6)
        self.assertAlmostEqual(
            ambient[125.0]["derating_factor"], 0.447214, places=6)
        coordination = {r["assumed_upstream_i2t_multiple"]: r
                        for r in result["coordination_rows"]}
        # Equal assumed melting integrals do not coordinate: at
        # an assumed total-clearing factor of 1.5 the margin
        # reads about 0.666667/1/1.333333/3.333333.
        self.assertAlmostEqual(
            coordination[1.0]["coordination_margin"], 0.666667,
            places=6)
        self.assertAlmostEqual(
            coordination[1.5]["coordination_margin"], 1.0, places=6)
        self.assertAlmostEqual(
            coordination[5.0]["coordination_margin"], 3.333333,
            places=6)
        source = {r["assumed_source_resistance_ohm"]: r
                  for r in result["source_rows"]}
        # A stiffer assumed source melts faster and lets through
        # less: 23,000 A and 0.1 J at an assumed 0.01 ohm against
        # 23 A and 100 J at an assumed 10 ohms.
        self.assertAlmostEqual(
            source[0.01]["prospective_fault_current_a"], 23000.0,
            places=6)
        self.assertAlmostEqual(
            source[10.0]["let_through_energy_j"], 100.0, places=6)
        self.assertAlmostEqual(
            source[10.0]["melt_time_s"], 0.018904, places=6)
        inrush = {(r["assumed_inrush_peak_current_a"],
                   r["assumed_inrush_time_constant_s"]): r
                  for r in result["inrush_rows"]}
        # Inrush spends peak squared times time constant over
        # two: an assumed 20 A peak at an assumed 0.1 s spends
        # twice the melting integral without any fault.
        self.assertAlmostEqual(
            inrush[(20.0, 0.01)]["fraction_of_melting_i2t"], 0.2,
            places=6)
        self.assertAlmostEqual(
            inrush[(20.0, 0.1)]["fraction_of_melting_i2t"], 2.0,
            places=6)
        self.assertAlmostEqual(
            inrush[(50.0, 0.01)]["fraction_of_melting_i2t"], 1.25,
            places=6)
        service = {r["assumed_service_years"]: r
                   for r in result["service_rows"]}
        self.assertAlmostEqual(
            service[1.0]["one_site_probability"], 0.667129,
            places=6)
        # Inverted budgets: an assumed surge fraction budget of
        # 0.1 allows at most about 316.227766 A, keeping the
        # largest assumed surge at that budget would need a
        # melting integral of 10,000 A2s against the assumed wire
        # ceiling of about 66.666667 A2s -- the window is empty,
        # so surge diversion, not a bigger fuse, must close it.
        self.assertAlmostEqual(
            req["max_surge_current_for_i2t_fraction_budget_a"],
            316.227766, places=6)
        self.assertAlmostEqual(
            req["max_surge_duration_at_1000_a_for_budget_s"],
            0.000002, places=9)
        self.assertAlmostEqual(
            req["min_melting_i2t_to_keep_largest_surge_at_budget_a2s"],
            10000.0, places=6)
        self.assertAlmostEqual(
            req["max_melting_i2t_for_wire_damage_a2s"], 66.666667,
            places=6)
        self.assertGreater(
            req["min_melting_i2t_to_keep_largest_surge_at_budget_a2s"],
            req["max_melting_i2t_for_wire_damage_a2s"])
        self.assertAlmostEqual(
            req["min_fault_current_for_melt_time_budget_a"], 10.0,
            places=6)
        self.assertAlmostEqual(
            req["min_fault_current_for_energy_budget_a"], 23.0,
            places=6)
        self.assertAlmostEqual(
            req["max_cold_resistance_for_voltage_drop_budget_ohm"],
            0.125, places=6)
        self.assertAlmostEqual(
            req["max_ambient_for_reference_load_c"], 70.0, places=6)
        self.assertAlmostEqual(
            req["min_upstream_multiple_for_coordination_budget"],
            3.0, places=6)
        self.assertAlmostEqual(
            req["wire_margin_at_assumed_melting"], 6.666667,
            places=6)
        self.assertAlmostEqual(
            req["max_inrush_time_constant_at_20_a_for_budget_s"],
            0.005, places=6)
        self.assertAlmostEqual(
            req["rate_reduction_factor_needed"], 109449.078721,
            places=6)
        with self.assertRaises(ValueError):
            eloran_receiver_fuse_coordination_sensitivity(
                assumed_surge_currents_a=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_fuse_coordination_sensitivity(
                assumed_annual_surge_counts=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_fuse_coordination_sensitivity(
                assumed_ambient_temperatures_c=(150.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_fuse_coordination_sensitivity(
                assumed_probability_budget=1.0)

    def test_receiver_gas_discharge_tube_late_is_unprotected(self):
        r = eloran_receiver_gas_discharge_tube_sensitivity()
        peaks = [row["peak_v"] for row in r["slew_rows"]]
        self.assertEqual(peaks, [95.0, 140.0, 590.0, 5090.0])
        self.assertEqual(
            [row["within_withstand"] for row in r["slew_rows"]],
            [True, True, False, False])
        energies = [row["let_through_energy_j"] for row in r["slew_rows"]]
        # U-shaped: a slow ramp spends longer below sparkover.
        self.assertLess(energies[1], energies[0])
        self.assertGreater(energies[3], 100 * energies[1])
        self.assertAlmostEqual(
            r["arc_rows"][1]["arc_energy_j"], 0.3, places=12)
        self.assertEqual(
            [row["extinguishes"] for row in r["follow_rows"]],
            [False, False, True])
        self.assertAlmostEqual(
            r["follow_rows"][0]["follow_current_a"], 33.0, places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][0]["reactance_ohm"],
            1591549.4309189535, places=6)
        losses = [row["loss_db"] for row in r["capacitance_rows"]]
        self.assertTrue(all(b < a for a, b in zip(losses, losses[1:])))
        self.assertAlmostEqual(
            r["leakage_rows"][2]["leakage_a"], 0.00048, places=12)
        self.assertEqual(r["life_rows"][0]["years_to_rated"], 100.0)
        self.assertTrue(r["life_rows"][1]["exceeds_rated_in_service"]
                        is False)
        req = r["requirements"]
        self.assertEqual(req["max_slew_v_per_us_for_withstand"], 220.0)
        self.assertAlmostEqual(req["max_lag_us_at_1000_v_per_us"], 0.11)
        self.assertEqual(
            req["min_source_resistance_ohm_to_extinguish"], 66.0)
        self.assertAlmostEqual(
            req["max_strikes_for_drift_budget"], 953.0, delta=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_gas_discharge_tube_sensitivity(
                assumed_formation_lag_us=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_gas_discharge_tube_sensitivity(
                assumed_downstream_withstand_v=90.0)

    def test_receiver_tvs_clamp_voltage_is_a_slope(self):
        r = eloran_receiver_tvs_clamp_sensitivity()
        self.assertEqual(
            [row["clamp_v"] for row in r["clamp_rows"]],
            [6.1, 7.0, 11.0, 16.0])
        self.assertTrue(all(
            row["within_withstand"] for row in r["clamp_rows"]))
        # Inside the voltage budget, past the power rating.
        self.assertGreater(r["clamp_rows"][3]["power_over_rating"], 1.0)
        self.assertAlmostEqual(
            r["clamp_rows"][3]["pulse_energy_j"], 0.032, places=12)
        self.assertEqual(
            [row["total_at_max_current_v"] for row in r["lead_rows"]],
            [16.1, 17.0, 26.0])
        for row, expected in zip(r["derating_rows"],
                                 [1500.0, 1020.0, 780.0, 300.0]):
            self.assertAlmostEqual(
                row["allowed_peak_power_w"], expected, places=9)
        self.assertAlmostEqual(
            r["derating_rows"][3]["leakage_a"], 0.001024, places=12)
        losses = [row["loss_db"] for row in r["capacitance_rows"]]
        self.assertTrue(all(b < a for a, b in zip(losses, losses[1:])))
        self.assertLess(losses[1], -16.0)
        req = r["requirements"]
        self.assertAlmostEqual(req["nuisance_margin_v"], 0.2, places=12)
        self.assertEqual(req["max_current_a_for_withstand"], 140.0)
        self.assertAlmostEqual(
            req["max_lead_inductance_nh_for_withstand_at_max_current"],
            40.0, places=9)
        self.assertEqual(req["max_ambient_c_for_power_budget"], 87.5)
        with self.assertRaises(ValueError):
            eloran_receiver_tvs_clamp_sensitivity(
                assumed_dynamic_resistance_ohm=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_tvs_clamp_sensitivity(
                assumed_ambient_temperatures_c=(150.0,))


    def test_receiver_series_limiting_resistor_window_can_be_empty(self):
        r = eloran_receiver_series_limiting_resistor_sensitivity()
        self.assertEqual(
            [row["surge_current_a"] for row in r["rows"]],
            [184.0, 18.4, 1.84, 0.184])
        self.assertAlmostEqual(
            r["rows"][0]["pulse_energy_j"], 0.67712, places=12)
        self.assertAlmostEqual(
            r["rows"][1]["adiabatic_rise_k"], 6.7712, places=9)
        self.assertEqual(
            [row["normal_drop_v"] for row in r["rows"]],
            [0.1, 1.0, 10.0, 100.0])
        # The 100 ohm row limits the surge and starves the load:
        # 1 W of normal dissipation against a 0.25 W assumed rating.
        self.assertGreater(
            r["rows"][2]["normal_dissipation_w"], 0.25)
        self.assertAlmostEqual(
            r["rows"][1]["worst_surge_current_a"],
            19.36842105263158, places=12)
        for row, expected in zip(r["derating_rows"],
                                 [0.25, 0.25, 0.20588235294117646,
                                  0.08823529411764706]):
            self.assertAlmostEqual(
                row["allowed_power_w"], expected, places=12)
        req = r["requirements"]
        self.assertEqual(req["min_resistance_ohm_for_surge_current"], 18.4)
        self.assertEqual(req["max_resistance_ohm_for_drop_budget"], 5.0)
        self.assertTrue(req["window_empty"])
        self.assertAlmostEqual(
            req["min_resistance_ohm_for_pulse_energy"], 6.7712, places=9)
        self.assertAlmostEqual(req["tcr_drift_fraction"], 0.01, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_series_limiting_resistor_sensitivity(
                assumed_resistances_ohm=(0.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_series_limiting_resistor_sensitivity(
                assumed_surge_source_v=16.0)

    def test_receiver_ptc_fuse_heat_is_a_second_fault(self):
        r = eloran_receiver_ptc_resettable_fuse_sensitivity()
        # Assumed 0.5 A hold at 25 C, assumed load 0.4 A: the assumed
        # 85 C ambient derates hold below the load, so heat alone
        # trips the receiver with no fault present.
        for row, expected in zip(
                r["ambient_rows"],
                [0.5, 0.4031128874149275, 0.31622776601683794,
                 0.22360679774997896]):
            self.assertAlmostEqual(
                row["hold_current_a"], expected, places=12)
        self.assertEqual(
            [row["nuisance_trip"] for row in r["ambient_rows"]],
            [False, False, True, True])
        self.assertAlmostEqual(
            r["ambient_rows"][1]["load_over_hold"],
            0.9922778767136676, places=12)
        # Adiabatic trip: assumed 5 J to switch, so assumed faults
        # of 1/2/5/10 A take 25/6.25/1/0.25 s and the let-through
        # I2t is the same 25 A2s on every row.
        self.assertEqual(
            [row["time_to_trip_s"] for row in r["fault_rows"]],
            [25.0, 6.25, 1.0, 0.25])
        for row in r["fault_rows"]:
            self.assertAlmostEqual(
                row["let_through_i2t_a2s"], 25.0, places=12)
        # Tripped state must pay its own heating: assumed supplies
        # of 3.3/5 V cannot sustain the assumed 1 W thermal loss
        # through the assumed 100 ohm hot resistance and cycle,
        # while 12/24 V stay tripped.
        self.assertEqual(
            [row["stays_tripped"] for row in r["supply_rows"]],
            [False, False, True, True])
        self.assertAlmostEqual(
            r["drift_rows"][2]["resistance_factor"],
            2.7169239322355936, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["max_ambient_c_for_load_without_margin"], 61.0,
            places=9)
        self.assertAlmostEqual(
            req["max_ambient_c_for_load_with_margin"], 25.0, places=9)
        self.assertAlmostEqual(
            req["min_hold_current_a_at_reference_for_margin_at_85c"],
            0.7905694150420948, places=12)
        self.assertAlmostEqual(
            req["max_thermal_capacitance_j_per_k_for_trip_time_budget"],
            0.008, places=12)
        self.assertEqual(req["min_supply_v_to_stay_tripped"], 10.0)
        self.assertEqual(
            req["max_hot_resistance_ohm_to_stay_tripped_at_supply"],
            144.0)
        self.assertAlmostEqual(req["reset_time_s"], 2.5541281188299534,
                               places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_ptc_resettable_fuse_sensitivity(
                assumed_ambient_temperatures_c=(125.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_ptc_resettable_fuse_sensitivity(
                assumed_trip_multiple=1.0)

    def test_receiver_crowbar_protection_by_short_circuit(self):
        r = eloran_receiver_crowbar_thyristor_sensitivity()
        # Assumed trigger 6.2 V, assumed turn-on delay 0.5 us,
        # assumed withstand 7 V: only the two slowest assumed
        # slews stay inside the withstand before the short lands.
        self.assertEqual(
            [row["peak_voltage_v"] for row in r["slew_rows"]],
            [6.25, 6.7, 11.2, 56.2])
        self.assertEqual(
            [row["within_withstand"] for row in r["slew_rows"]],
            [True, True, False, False])
        # Assumed tolerance and tempco move the trigger both ways:
        # worst minimum at the assumed cold corner, worst maximum
        # at the assumed hot corner.
        self.assertAlmostEqual(
            r["temperature_rows"][0]["worst_min_trigger_v"], 5.79,
            places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][2]["worst_max_trigger_v"], 6.63,
            places=12)
        # Assumed 12 V supply, assumed on-state 1.2 V, assumed
        # holding current 0.5 A: the weakest assumed source cannot
        # keep the device latched, and the thyristor energy grows
        # as the crowbar current falls.
        self.assertEqual(
            [row["crowbar_current_a"] for row in r["source_rows"]],
            [108.0, 10.8, 1.08, 0.10800000000000001])
        self.assertEqual(
            [row["stays_latched"] for row in r["source_rows"]],
            [True, True, True, False])
        for row, expected in zip(
                r["source_rows"],
                [0.1111111111111111, 1.111111111111111,
                 11.11111111111111, 111.11111111111111]):
            self.assertAlmostEqual(
                row["thyristor_energy_j"], expected, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["max_turn_on_delay_us_at_budget_slew"], 0.08,
            places=12)
        self.assertAlmostEqual(req["max_slew_v_per_us_at_delay"], 1.6,
                               places=12)
        self.assertAlmostEqual(
            req["max_source_resistance_ohm_to_latch"], 21.6,
            places=12)
        self.assertAlmostEqual(
            req["max_fuse_i2t_a2s_for_energy_budget"], 9.0, places=12)
        self.assertAlmostEqual(req["critical_dvdt_v_per_us"], 500.0,
                               places=9)
        self.assertAlmostEqual(
            req["max_coupling_capacitance_f_for_dvdt_budget"], 5e-11,
            places=18)
        with self.assertRaises(ValueError):
            eloran_receiver_crowbar_thyristor_sensitivity(
                assumed_trigger_voltage_v=7.0)
        with self.assertRaises(ValueError):
            eloran_receiver_crowbar_thyristor_sensitivity(
                assumed_source_resistances_ohm=(0.0,))

    def test_receiver_efuse_limit_is_timer_and_heater(self):
        r = eloran_receiver_efuse_sensitivity()
        # Assumed 2 A limit, assumed 10 percent tolerance, assumed
        # tempco -0.002/K, assumed 1.6 A load: the hot corner's
        # minimum limit falls below the load and nuisance-trips.
        for row, expected in zip(
                r["temperature_rows"], [1.8, 1.674, 1.584]):
            self.assertAlmostEqual(row["limit_min_a"], expected,
                                   places=12)
        self.assertEqual(
            [row["nuisance_trip"] for row in r["temperature_rows"]],
            [False, False, True])
        self.assertAlmostEqual(
            r["temperature_rows"][0]["normal_drop_v"], 0.08, places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][0]["normal_rise_k"], 6.4, places=12)
        # Assumed 12 V supply charged at the assumed 2 A limit:
        # only the largest assumed capacitance misses the assumed
        # 10 ms blanking window and trips on its own startup.
        for row, expected in zip(
                r["capacitance_rows"],
                [0.0006, 0.00282, 0.006, 0.0282]):
            self.assertAlmostEqual(row["charge_time_s"], expected,
                                   places=12)
        self.assertEqual(
            [row["starts_within_blanking"]
             for row in r["capacitance_rows"]],
            [True, True, True, False])
        # Assumed constant-power loads need P/limit volts to
        # sustain; the assumed 24 W row needs the whole rail.
        self.assertEqual(
            [row["min_voltage_to_sustain_v"]
             for row in r["constant_power_rows"]],
            [3.0, 6.0, 9.0, 12.0])
        self.assertEqual(
            [row["starts"] for row in r["constant_power_rows"]],
            [True, True, True, False])
        # Assumed 1 us short response: let-through grows with the
        # square of the assumed fault demand.
        for row, expected in zip(
                r["fault_rows"],
                [2.5e-05, 0.0001, 0.0004, 0.0025]):
            self.assertAlmostEqual(row["let_through_i2t_a2s"],
                                   expected, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(req["short_power_w"], 24.0, places=12)
        self.assertAlmostEqual(req["short_energy_blanking_j"], 0.24,
                               places=12)
        self.assertAlmostEqual(req["foldback_energy_blanking_j"],
                               0.06, places=12)
        self.assertAlmostEqual(
            req["time_to_thermal_shutdown_hot_s"],
            0.027083333333333334, places=15)
        self.assertAlmostEqual(req["retry_average_power_w"],
                               0.2376237623762376, places=15)
        self.assertAlmostEqual(
            req["max_capacitance_for_blanking_f"],
            0.0016666666666666668, places=18)
        self.assertAlmostEqual(
            req["min_blanking_for_capacitance_budget_s"], 0.0282,
            places=12)
        self.assertAlmostEqual(req["max_load_for_hot_margin_a"],
                               1.2672, places=12)
        self.assertAlmostEqual(
            req["min_nominal_limit_for_hot_margin_a"],
            2.525252525252525, places=15)
        self.assertAlmostEqual(
            req["min_retry_off_time_for_power_budget_s"], 0.95,
            places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_efuse_sensitivity(
                assumed_foldback_current_a=2.0)
        with self.assertRaises(ValueError):
            eloran_receiver_efuse_sensitivity(
                assumed_output_capacitances_f=(0.0,))

    def test_receiver_reverse_polarity_diode_is_a_heater(self):
        r = eloran_receiver_reverse_polarity_sensitivity()
        # Assumed Schottky 0.3 V plus 0.05 ohms against assumed
        # MOSFET 0.01 ohms: at assumed 2 A the diode burns
        # twenty times the transistor power and rises 40 K.
        for row, expected in zip(
                r["load_rows"], [0.305, 0.325, 0.35, 0.4]):
            self.assertAlmostEqual(row["schottky_drop_v"], expected,
                                   places=12)
        self.assertAlmostEqual(r["load_rows"][-1]["schottky_power_w"],
                               0.8, places=12)
        self.assertAlmostEqual(r["load_rows"][-1]["schottky_rise_k"],
                               40.0, places=12)
        self.assertAlmostEqual(
            r["load_rows"][-1]["schottky_over_mosfet_power"], 20.0,
            places=12)
        # Assumed tempco 0.004/K and assumed leakage doubling
        # every 10 K from an assumed 0.1 mA: hot leakage reads
        # 6.4 mA and a thermal loop gain below one, for now.
        for row, expected in zip(
                r["temperature_rows"], [0.01, 0.0114, 0.0124]):
            self.assertAlmostEqual(
                row["mosfet_on_resistance_ohm"], expected, places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][-1]["reverse_leakage_a"], 0.0064,
            places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][-1]["reverse_leakage_power_w"],
            0.0768, places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][-1]["leakage_thermal_loop_gain"],
            0.266168517335019, places=12)
        # A wrongly oriented assumed body diode conducts the
        # reversed assumed 12 V through the assumed source.
        for row, expected in zip(
                r["body_diode_rows"], [113.0, 11.3, 1.13, 0.113]):
            self.assertAlmostEqual(row["body_diode_current_a"],
                                   expected, places=12)
        self.assertAlmostEqual(
            r["body_diode_rows"][0]["body_diode_power_w"], 79.1,
            places=12)
        # Assumed capacitance holds an assumed 0.5 A load for
        # an assumed 2 V droop far longer than it backfeeds an
        # assumed 0.1 ohm shorted input; linear charging puts
        # half the stored energy in the pass element.
        for row, expected in zip(
                r["capacitance_rows"],
                [0.0004, 0.00188, 0.004, 0.0188]):
            self.assertAlmostEqual(row["holdup_time_s"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][-1]["backfeed_time_constant_s"],
            0.00047, places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][-1][
                "linear_charge_energy_in_pass_element_j"],
            0.3384, places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][-1][
                "linear_charge_average_power_w"], 33.84, places=12)
        # Weak assumed gate drive multiplies resistance; the
        # assumed 15 V clamp, not the assumed 20 V rating,
        # takes the assumed transients.
        for row, expected in zip(
                r["gate_drive_rows"],
                [6.153846153846154, 2.6666666666666665, 0.8]):
            self.assertAlmostEqual(
                row["on_resistance_multiplier"], expected, places=12)
        for row, expected in zip(
                r["transient_rows"], [0.0, 0.0135, 0.0315, 0.0495]):
            self.assertAlmostEqual(row["clamp_power_w"], expected,
                                   places=12)
        # Assumed turnoff delay ramps reverse current through
        # the assumed 10 uH loop at the assumed supply.
        for row, expected in zip(
                r["turnoff_rows"], [0.12, 1.2, 12.0]):
            self.assertAlmostEqual(row["reverse_current_a"], expected,
                                   places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["max_on_resistance_for_drop_budget_ohm"], 0.05,
            places=12)
        self.assertAlmostEqual(
            req["max_on_resistance_for_power_budget_ohm"], 0.025,
            places=12)
        self.assertAlmostEqual(
            req["min_capacitance_for_holdup_budget_f"], 0.0025,
            places=12)
        self.assertAlmostEqual(
            req["max_ambient_for_leakage_budget_c"],
            55.58893689053569, places=12)
        self.assertAlmostEqual(req["critical_ambient_c"],
                               104.09588156885829, places=12)
        self.assertAlmostEqual(
            req["max_turnoff_delay_for_reverse_budget_s"],
            8.333333333333334e-07, places=18)
        self.assertAlmostEqual(
            req["hot_schottky_over_mosfet_power"],
            16.129032258064516, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_reverse_polarity_sensitivity(
                assumed_gate_clamp_voltage_v=20.0)
        with self.assertRaises(ValueError):
            eloran_receiver_reverse_polarity_sensitivity(
                assumed_load_currents_a=(0.0,))

    def test_receiver_redundant_supply_or_higher_supply_wins(self):
        r = eloran_receiver_redundant_supply_or_sensitivity()
        # Assumed 2 A load, assumed 0.05 ohm paths: an assumed
        # 0.1 V mismatch already idles the secondary, and larger
        # assumed mismatches would backfeed without blocking.
        for row, expected in zip(
                r["sharing_rows"], [1.0, 1.5, 2.0, 2.0, 2.0]):
            self.assertAlmostEqual(row["primary_current_a"], expected,
                                   places=12)
        for row, expected in zip(
                r["sharing_rows"], [1.0, 0.5, 0.0, 0.0, 0.0]):
            self.assertAlmostEqual(row["secondary_current_a"],
                                   expected, places=12)
        for row, expected in zip(
                r["sharing_rows"], [0.0, 0.0, 0.0, 1.5, 4.0]):
            self.assertAlmostEqual(row["unblocked_backfeed_a"],
                                   expected, places=12)
        # Assumed ballast buys sharing at an assumed 0.25 V
        # mismatch with permanent balanced drop and heat.
        self.assertAlmostEqual(
            r["ballast_rows"][2]["secondary_current_a"],
            0.16666666666666674, places=12)
        self.assertAlmostEqual(
            r["ballast_rows"][-1]["secondary_current_a"],
            0.7727272727272727, places=12)
        self.assertAlmostEqual(
            r["ballast_rows"][-1]["balanced_drop_v"], 0.55, places=12)
        self.assertAlmostEqual(
            r["ballast_rows"][-1]["balanced_path_power_w"], 1.1,
            places=12)
        # The winner carries the whole assumed load: assumed
        # diode 0.8 W against assumed MOSFET 0.04 W, and even
        # balanced sharing only halves the MOSFET heat.
        self.assertAlmostEqual(r["or_element"]["diode_power_winner_w"],
                               0.8, places=12)
        self.assertAlmostEqual(r["or_element"]["diode_power_balanced_w"],
                               0.7, places=12)
        self.assertAlmostEqual(r["or_element"]["mosfet_power_winner_w"],
                               0.04, places=12)
        self.assertAlmostEqual(
            r["or_element"]["mosfet_power_balanced_w"], 0.02, places=12)
        self.assertAlmostEqual(
            r["or_element"]["quiescent_energy_year_wh"], 21.024,
            places=12)
        # Assumed 4,700 uF alone bridges assumed switchover
        # delay at the assumed load.
        for row, expected in zip(
                r["switchover_rows"],
                [0.00425531914893617, 0.0425531914893617,
                 0.425531914893617, 4.25531914893617]):
            self.assertAlmostEqual(row["droop_v"], expected, places=12)
        # A failed assumed supply is isolated only while
        # blocking holds.
        for row, expected in zip(
                r["failed_rows"],
                [80.0, 11.428571428571429, 1.1940298507462686]):
            self.assertAlmostEqual(row["unblocked_current_a"], expected,
                                   places=12)
        self.assertAlmostEqual(r["failed_rows"][0]["path_power_w"],
                               320.0, places=9)
        # Assumed common-cause fraction spends the independent
        # redundancy; an idle secondary fails latently between
        # assumed proof tests.
        self.assertAlmostEqual(
            r["common_cause_rows"][3]["both_failed_probability"],
            0.00109, places=12)
        self.assertAlmostEqual(
            r["common_cause_rows"][3]["over_independent"], 10.9,
            places=12)
        self.assertAlmostEqual(
            r["common_cause_rows"][3]["improvement_over_single"],
            9.174311926605505, places=12)
        self.assertAlmostEqual(
            r["proof_rows"][-1]["latent_failure_probability"],
            0.009950166250831893, places=15)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["max_voltage_difference_for_share_budget_v"], 0.05,
            places=12)
        self.assertAlmostEqual(
            req["min_ballast_resistance_for_share_budget_ohm"], 0.2,
            places=12)
        self.assertAlmostEqual(
            req["min_capacitance_for_droop_budget_f"], 0.004, places=12)
        self.assertAlmostEqual(
            req["max_switchover_delay_for_droop_budget_s"], 0.001175,
            places=12)
        self.assertAlmostEqual(req["secondary_takeover_step_diode_v"],
                               0.65, places=12)
        self.assertAlmostEqual(req["secondary_takeover_step_mosfet_v"],
                               0.27, places=12)
        self.assertAlmostEqual(
            req["max_common_cause_fraction_for_budget"],
            0.0404040404040404, places=15)
        self.assertAlmostEqual(req["max_proof_test_interval_days"],
                               36.51826217579901, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_redundant_supply_or_sensitivity(
                assumed_common_cause_fractions=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_redundant_supply_or_sensitivity(
                assumed_both_failed_budget=0.0001)

    def test_receiver_battery_backup_nameplate_is_not_hours(self):
        r = eloran_receiver_battery_backup_sensitivity()
        # Assumed 10 W load, assumed depth 0.5, assumed
        # efficiency 0.85: only 0.425 of nameplate energy is
        # delivered, so assumed 40 Ah reads 20.4 h, not 48 h.
        for row, expected in zip(
                r["capacity_rows"], [3.57, 9.18, 20.4, 51.0]):
            self.assertAlmostEqual(row["runtime_h"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["capacity_rows"][2]["usable_energy_wh"], 204.0,
            places=12)
        # Deeper assumed discharge buys hours with assumed
        # cycle life: full assumed depth doubles runtime and
        # cuts assumed cycles and lifetime delivered energy.
        for row, expected in zip(
                r["depth_rows"], [12.24, 20.4, 32.64, 40.8]):
            self.assertAlmostEqual(row["runtime_h"], expected,
                                   places=12)
        self.assertAlmostEqual(r["depth_rows"][0]["cycles"],
                               1075.828707279838, places=9)
        self.assertAlmostEqual(r["depth_rows"][-1]["cycles"],
                               176.7766952966369, places=12)
        self.assertAlmostEqual(
            r["depth_rows"][0]["lifetime_delivered_kwh"],
            131.68143377105216, places=9)
        self.assertAlmostEqual(
            r["depth_rows"][-1]["lifetime_delivered_kwh"],
            72.12489168102785, places=9)
        # Assumed aging and temperature multiply before the
        # outage: combined assumed 0.8 x 0.8 leaves 13.056 h.
        self.assertAlmostEqual(r["derate_rows"][3]["runtime_h"],
                               14.28, places=12)
        self.assertAlmostEqual(r["derate_rows"][-1]["runtime_h"],
                               12.24, places=12)
        self.assertAlmostEqual(
            r["cutoff"]["runtime_combined_derate_h"], 13.056,
            places=12)
        self.assertAlmostEqual(
            r["cutoff"]["runtime_without_reserve_h"], 24.48,
            places=12)
        # Assumed self-discharge compounds in storage; the
        # assumed float charge that replaces it is small but
        # never zero.
        self.assertAlmostEqual(
            r["storage_rows"][1]["remaining_fractions"][-1],
            0.6938423609954377, places=15)
        self.assertAlmostEqual(
            r["storage_rows"][-1]["runtime_after_storage_h"][-1],
            5.761562544212402, places=12)
        self.assertAlmostEqual(r["storage_rows"][1]["float_power_w"],
                               0.02, places=12)
        self.assertAlmostEqual(
            r["storage_rows"][-1]["float_energy_year_wh"], 576.0,
            places=12)
        # Assumed internal resistance is invisible at the
        # assumed load and decisive at the assumed surge.
        for row, expected in zip(
                r["resistance_rows"], [0.05, 0.25, 0.5, 2.5]):
            self.assertAlmostEqual(row["surge_sag_v"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["resistance_rows"][-1]["terminal_voltage_surge_v"],
            9.5, places=12)
        self.assertAlmostEqual(
            r["resistance_rows"][-1]["heat_surge_w"], 12.5,
            places=12)
        # Recovery is a charger budget: assumed 0.5 A needs
        # about 47 h to replace the assumed discharge.
        for row, expected in zip(
                r["charge_rows"],
                [47.05882352941177, 11.764705882352942,
                 4.705882352941177, 2.3529411764705883]):
            self.assertAlmostEqual(row["recharge_time_h"], expected,
                                   places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["min_capacity_for_runtime_budget_ah"],
            47.05882352941177, places=12)
        self.assertAlmostEqual(
            req["min_capacity_derated_for_runtime_budget_ah"],
            73.52941176470588, places=12)
        self.assertAlmostEqual(req["max_depth_for_cycle_budget"],
                               0.3149802624737183, places=15)
        self.assertAlmostEqual(
            req["max_self_discharge_monthly_fraction"],
            0.01740680614731016, places=15)
        self.assertAlmostEqual(
            req["max_internal_resistance_for_sag_budget_ohm"], 0.1,
            places=12)
        self.assertAlmostEqual(
            req["min_charge_current_for_recharge_budget_a"],
            2.9411764705882355, places=12)
        self.assertAlmostEqual(
            req["max_load_power_derated_for_runtime_budget_w"],
            5.44, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_battery_backup_sensitivity(
                assumed_depth_of_discharge=0.95)
        with self.assertRaises(ValueError):
            eloran_receiver_battery_backup_sensitivity(
                assumed_capacities_ah=(0.0,))

    def test_receiver_supercapacitor_farads_are_not_joules(self):
        r = eloran_receiver_supercapacitor_holdup_sensitivity()
        # Assumed 10 W load, assumed 12 V to 6 V window, assumed
        # converter efficiency 0.9: only 0.75 of stored energy is
        # above the floor, so assumed 100 F bridges 486 s.
        for row, expected in zip(
                r["capacitance_rows"], [48.6, 243.0, 486.0, 2430.0]):
            self.assertAlmostEqual(row["holdup_s"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][2]["usable_energy_j"], 5400.0,
            places=12)
        self.assertAlmostEqual(
            r["capacitance_rows"][2]["stranded_energy_j"], 1800.0,
            places=12)
        # A higher assumed floor strands quadratically more and
        # the assumed load current rises as the bank empties.
        for row, expected in zip(
                r["floor_rows"], [607.5, 486.0, 283.5, 123.12]):
            self.assertAlmostEqual(row["holdup_s"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["floor_rows"][0]["load_current_at_floor_a"],
            3.7037037037037033, places=15)
        self.assertAlmostEqual(
            r["floor_rows"][-1]["usable_fraction"], 0.19, places=12)
        # Assumed series cells divide capacitance while ratings
        # add: four assumed cells are over rating at the assumed
        # bus, five are the minimum, ten halve the bridge.
        for row, expected in zip(
                r["series_rows"], [607.5, 486.0, 405.0, 243.0]):
            self.assertAlmostEqual(row["holdup_s"], expected,
                                   places=12)
        self.assertAlmostEqual(r["series_rows"][0]["rating_margin_v"],
                               -1.2, places=12)
        self.assertEqual(r["balancing"]["min_series_count"], 5)
        self.assertAlmostEqual(
            r["balancing"]["weak_cell_voltage_v"],
            2.8571428571428568, places=15)
        self.assertAlmostEqual(
            r["balancing"]["weak_cell_over_rating_v"],
            0.15714285714285658, places=15)
        # Assumed series resistance sags and heats at the
        # end-of-discharge current and caps deliverable power.
        for row, expected in zip(
                r["esr_rows"],
                [0.018518518518518517, 0.09259259259259259,
                 0.18518518518518517, 0.9259259259259258]):
            self.assertAlmostEqual(row["sag_at_floor_v"], expected,
                                   places=15)
        self.assertAlmostEqual(
            r["esr_rows"][-1]["max_power_at_floor_w"], 18.0,
            places=12)
        self.assertAlmostEqual(
            r["esr_rows"][-1]["heat_at_floor_w"],
            1.7146776406035662, places=15)
        # Assumed leakage empties the bank in storage; the
        # assumed float charge that replaces it is never zero.
        for row, expected in zip(
                r["leakage_rows"],
                [166.66666666666666, 33.333333333333336,
                 16.666666666666668, 3.3333333333333335]):
            self.assertAlmostEqual(row["hours_to_floor"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["leakage_rows"][-1]["float_energy_year_wh"], 5256.0,
            places=9)
        # Recovery is a charger budget, and direct reconnection
        # inrush falls with assumed loop resistance while the
        # dissipated energy does not.
        for row, expected in zip(
                r["charge_rows"], [1200.0, 300.0, 120.0, 60.0]):
            self.assertAlmostEqual(row["recharge_time_s"], expected,
                                   places=12)
        for row, expected in zip(
                r["inrush_rows"], [600.0, 120.0, 60.0, 12.0]):
            self.assertAlmostEqual(row["peak_inrush_a"], expected,
                                   places=12)
            self.assertAlmostEqual(row["dissipated_energy_j"],
                                   1800.0, places=12)
        # Assumed fade shrinks the bridge, assumed resistance
        # growth heats it.
        for row, expected in zip(
                r["aging_rows"], [486.0, 437.4, 388.8, 340.2]):
            self.assertAlmostEqual(row["holdup_s"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["esr_growth_rows"][-1]["heat_at_floor_w"],
            0.6858710562414265, places=15)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["min_capacitance_for_holdup_budget_f"],
            123.45679012345678, places=12)
        self.assertAlmostEqual(
            req["max_floor_for_holdup_budget_v"],
            3.265986323710903, places=15)
        self.assertAlmostEqual(req["max_load_for_holdup_budget_w"],
                               8.1, places=12)
        self.assertAlmostEqual(req["max_esr_for_sag_budget_ohm"],
                               0.27, places=12)
        self.assertAlmostEqual(
            req["min_charge_current_for_recharge_budget_a"], 2.0,
            places=12)
        self.assertAlmostEqual(
            req["max_leakage_for_storage_budget_a"],
            0.003472222222222222, places=15)
        with self.assertRaises(ValueError):
            eloran_receiver_supercapacitor_holdup_sensitivity(
                assumed_min_voltage_v=12.0)
        with self.assertRaises(ValueError):
            eloran_receiver_supercapacitor_holdup_sensitivity(
                assumed_capacitances_f=(0.0,))

    def test_receiver_solar_peak_watts_are_not_watt_hours(self):
        r = eloran_receiver_solar_charging_sensitivity()
        # Assumed 10 W continuous load spends 240 Wh/day; assumed
        # 100 peak watts at assumed 4 peak sun hours through
        # assumed derate 0.8 and assumed MPPT efficiency 0.95
        # earn 304 Wh, a surplus of only 64 Wh.
        for row, expected in zip(
                r["panel_rows"], [60.8, 152.0, 304.0, 608.0]):
            self.assertAlmostEqual(row["daily_yield_wh"], expected,
                                   places=12)
        self.assertAlmostEqual(r["panel_rows"][2]["panel_area_m2"],
                               0.5, places=12)
        self.assertAlmostEqual(
            r["requirements"]["daily_load_wh"], 240.0, places=12)
        # Assumed sun decides: at assumed 3 peak sun hours the
        # same assumed panel already runs a daily deficit.
        for row, expected in zip(
                r["sun_rows"],
                [152.0, 228.0, 304.0, 380.0, 456.0]):
            self.assertAlmostEqual(row["daily_yield_wh"], expected,
                                   places=12)
        self.assertAlmostEqual(r["sun_rows"][1]["daily_balance_wh"],
                               -12.0, places=12)
        # An assumed voltage-clamping controller discards the
        # assumed panel voltage above the assumed battery and
        # turns the surplus into a deficit.
        self.assertAlmostEqual(
            r["controller_rows"][1]["conversion_factor"],
            0.6666666666666666, places=15)
        self.assertAlmostEqual(
            r["controller_rows"][1]["daily_yield_wh"],
            213.33333333333331, places=12)
        self.assertLess(r["controller_rows"][1]["daily_balance_wh"],
                        0.0)
        # Assumed cell heat, orientation offset, soiling and a
        # shaded substring each multiply the harvest down; the
        # hottest assumed cell and the widest assumed offset
        # both erase the surplus.
        for row, expected in zip(
                r["temperature_rows"],
                [304.0, 279.68, 255.36, 231.04]):
            self.assertAlmostEqual(row["daily_yield_wh"], expected,
                                   places=9)
        self.assertAlmostEqual(
            r["orientation_rows"][2]["cosine_factor"],
            0.8660254037844387, places=15)
        self.assertAlmostEqual(
            r["orientation_rows"][3]["daily_yield_wh"],
            214.96046148071045, places=12)
        self.assertAlmostEqual(
            r["soiling_rows"][-1]["daily_yield_wh"], 212.8,
            places=9)
        for row, expected in zip(
                r["shading_rows"],
                [304.0, 202.66666666666666, 101.33333333333333, 0.0]):
            self.assertAlmostEqual(row["daily_yield_wh"], expected,
                                   places=12)
        # Assumed cloudy fractions drain the assumed usable
        # battery at the daily deficit; full assumed sun does
        # not drain it at all.
        self.assertAlmostEqual(
            r["cloudy_rows"][1]["days_to_empty"],
            2.385496183206107, places=12)
        self.assertAlmostEqual(
            r["cloudy_rows"][3]["days_to_empty"],
            5.681818181818182, places=12)
        self.assertIsNone(r["cloudy_rows"][-1]["days_to_empty"])
        # Assumed nights are spent from storage, and assumed
        # charge-acceptance caps curtail the assumed noon peak.
        self.assertAlmostEqual(r["night_rows"][0]["night_energy_wh"],
                               120.0, places=12)
        self.assertAlmostEqual(
            r["night_rows"][1]["fraction_of_usable_battery"], 0.28,
            places=12)
        for row, expected in zip(
                r["acceptance_rows"], [56.0, 36.0, 16.0, 0.0]):
            self.assertAlmostEqual(row["curtailed_peak_w"], expected,
                                   places=12)
        # Sizing on assumed average sun fails in the assumed
        # worst month, and the assumed season deficit exceeds
        # the assumed usable battery.
        self.assertAlmostEqual(
            r["season"]["average_daily_balance_wh"], 140.0,
            places=12)
        self.assertAlmostEqual(
            r["season"]["worst_month_daily_balance_wh"], -12.0,
            places=12)
        self.assertAlmostEqual(
            r["season"]["worst_season_deficit_wh"], 1080.0,
            places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["min_peak_watts_for_balance"], 78.94736842105263,
            places=12)
        self.assertAlmostEqual(
            req["min_peak_watts_for_worst_month"],
            105.26315789473684, places=12)
        self.assertAlmostEqual(
            req["min_peak_sun_hours_for_balance"],
            3.1578947368421053, places=15)
        self.assertAlmostEqual(req["max_load_for_balance_w"],
                               12.666666666666666, places=12)
        self.assertAlmostEqual(
            req["min_usable_battery_for_autonomy_wh"], 720.0,
            places=12)
        self.assertAlmostEqual(
            req["days_to_recharge_usable_battery"], 7.8125,
            places=12)
        self.assertAlmostEqual(
            req["min_peak_watts_to_recharge_in_budget"],
            133.7719298245614, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_solar_charging_sensitivity(
                assumed_battery_voltage_v=18.0)
        with self.assertRaises(ValueError):
            eloran_receiver_solar_charging_sensitivity(
                assumed_cloudy_fractions=(0.0,))

    def test_receiver_dc_dc_efficiency_is_a_curve(self):
        r = eloran_receiver_dc_dc_converter_sensitivity()
        # Assumed loss model (quiescent 5 mA at assumed 12 V,
        # fixed 0.05 W, proportional 0.05, series 0.1 ohms at
        # assumed 9 V out): efficiency collapses at assumed
        # sleep load and peaks near assumed full load.
        for row, expected in zip(
                r["load_rows"],
                [0.08298746684343339, 0.46508957280661467,
                 0.8611524558792261, 0.9274950762607063,
                 0.9316663024349846]):
            self.assertAlmostEqual(row["efficiency"], expected,
                                   places=12)
        self.assertAlmostEqual(r["load_rows"][3]["loss_w"],
                               0.3908641975308642, places=12)
        self.assertAlmostEqual(
            r["requirements"]["peak_efficiency_output_power_w"],
            9.439279633531365, places=12)
        self.assertAlmostEqual(
            r["requirements"]["peak_efficiency"],
            0.9316999957796033, places=12)
        # Assumed quiescent current drains the assumed usable
        # battery in sleep, but the assumed fixed loss floors
        # even the smallest assumed quiescent current.
        for row, expected in zip(
                r["sleep_rows"],
                [343.78437843784377, 315.65656565656565,
                 173.61111111111111, 31.565656565656557]):
            self.assertAlmostEqual(
                row["days_to_empty_usable_battery"], expected,
                places=9)
        self.assertAlmostEqual(
            r["sleep_rows"][-1]["sleep_efficiency"],
            0.015151515151515148, places=12)
        # Assumed dropout strands assumed battery charge below
        # regulation: only the largest assumed dropout falls
        # out before the assumed empty battery.
        self.assertAlmostEqual(
            r["dropout_rows"][-1]["stranded_battery_fraction"],
            0.1515151515151515, places=12)
        self.assertAlmostEqual(
            r["dropout_rows"][-1]["usable_battery_wh"],
            424.24242424242425, places=9)
        self.assertAlmostEqual(
            r["dropout_rows"][2]["margin_at_empty_battery_v"],
            0.5, places=12)
        # Assumed ripple is set by assumed series resistance,
        # not assumed capacitance: 47x assumed capacitance
        # barely moves the total.
        for row, expected in zip(
                r["ripple_rows"],
                [0.0375, 0.027659574468085108, 0.02625,
                 0.025265957446808512]):
            self.assertAlmostEqual(row["total_ripple_v"], expected,
                                   places=12)
        self.assertAlmostEqual(r["ripple_rows"][0]["esr_ripple_v"],
                               0.025, places=12)
        # Assumed load step droops by assumed response charge
        # over assumed capacitance plus assumed series
        # resistance.
        for row, expected in zip(
                r["transient_rows"],
                [1.05, 0.26276595744680853, 0.15,
                 0.07127659574468086]):
            self.assertAlmostEqual(row["total_droop_v"], expected,
                                   places=12)
        # Assumed dissipation heats through assumed thermal
        # resistance: assumed full load breaks the assumed
        # junction limit at the reference assumed resistance
        # while the assumed reference load does not.
        self.assertAlmostEqual(
            r["thermal_rows"][2]["reference_junction_temperature_c"],
            104.08641975308642, places=9)
        self.assertAlmostEqual(
            r["thermal_rows"][2]["full_load_junction_temperature_c"],
            138.34567901234567, places=9)
        self.assertGreater(
            r["thermal_rows"][2]["full_load_junction_temperature_c"],
            125.0)
        # Assumed startup charges assumed output capacitance
        # far above the assumed running current.
        self.assertAlmostEqual(r["startup"]["charge_energy_j"],
                               0.019035, places=12)
        self.assertAlmostEqual(
            r["startup"]["peak_charging_current_a"], 4.23,
            places=12)
        self.assertAlmostEqual(r["startup"]["running_current_a"],
                               0.5555555555555556, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["max_quiescent_current_for_sleep_budget_a"],
            0.003333333333333334, places=15)
        self.assertAlmostEqual(
            req["min_efficiency_for_heat_budget"],
            0.9090909090909091, places=12)
        self.assertAlmostEqual(
            req["max_esr_for_ripple_budget_ohms"], 0.02,
            places=12)
        self.assertAlmostEqual(
            req["min_capacitance_for_droop_budget_f"], 0.00025,
            places=12)
        self.assertAlmostEqual(
            req["max_dropout_at_empty_battery_v"], 1.5, places=12)
        self.assertAlmostEqual(
            req["max_thermal_resistance_at_full_load_k_per_w"],
            81.80441003198115, places=9)
        self.assertAlmostEqual(req["max_output_power_thermal_w"],
                               8.157085383755934, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_dc_dc_converter_sensitivity(
                assumed_output_voltage_v=12.0)
        with self.assertRaises(ValueError):
            eloran_receiver_dc_dc_converter_sensitivity(
                assumed_droop_budget_v=0.05)

    def test_receiver_linear_regulator_headroom_is_the_heater(self):
        r = eloran_receiver_linear_regulator_sensitivity()
        # Assumed output 3.3 V at assumed reference load 0.5 A:
        # assumed efficiency is capped near assumed output over
        # assumed input and every assumed headroom volt is heat.
        for row, expected in zip(
                r["headroom_rows"],
                [0.6586826347305389, 0.3659347970725216,
                 0.2744510978043912, 0.1372255489021956]):
            self.assertAlmostEqual(row["efficiency"], expected,
                                   places=12)
        for row, expected in zip(
                r["headroom_rows"],
                [0.855, 2.859, 4.362, 10.374]):
            self.assertAlmostEqual(row["dissipation_w"], expected,
                                   places=9)
        self.assertAlmostEqual(
            r["headroom_rows"][2]["efficiency_ceiling"], 0.275,
            places=12)
        # Assumed load current barely moves assumed efficiency
        # at the assumed reference input but scales assumed
        # dissipation and assumed dropout through the assumed
        # pass resistance.
        for row, expected in zip(
                r["load_rows"],
                [0.25, 0.27227722772277224, 0.2744510978043912,
                 0.27472527472527475]):
            self.assertAlmostEqual(row["efficiency"], expected,
                                   places=12)
        self.assertAlmostEqual(r["load_rows"][-1]["dissipation_w"],
                               8.712, places=9)
        self.assertAlmostEqual(
            r["load_rows"][-1]["dropout_voltage_v"], 0.5,
            places=12)
        # Assumed quiescent current drains the assumed usable
        # battery in sleep, floored by the assumed sleep load.
        for row, expected in zip(
                r["sleep_rows"],
                [1718.9218921892189, 1578.2828282828284,
                 868.0555555555555, 157.82828282828282]):
            self.assertAlmostEqual(
                row["days_to_empty_usable_battery"], expected,
                places=9)
        # Assumed dropout grows with assumed load: only the
        # largest assumed load falls out of regulation before
        # the assumed empty source and strands assumed charge.
        self.assertAlmostEqual(
            r["dropout_rows"][-1]["stranded_source_fraction"],
            0.10526315789473671, places=12)
        self.assertAlmostEqual(
            r["dropout_rows"][-1]["usable_battery_wh"],
            447.3684210526316, places=9)
        self.assertAlmostEqual(
            r["dropout_rows"][2]["margin_at_empty_source_v"], 0.05,
            places=12)
        # Assumed supply rejection falls past the assumed
        # corner: the assumed 60 dB grade is only about
        # 25.848596 dB at the assumed switching ripple.
        for row, expected in zip(
                r["psrr_rows"],
                [59.913572524347146, 59.1721462968355,
                 53.979400086720375, 39.1721462968355,
                 25.848596478041273]):
            self.assertAlmostEqual(row["effective_psrr_db"],
                                   expected, places=9)
        self.assertAlmostEqual(r["psrr_rows"][-1]["output_ripple_v"],
                               0.0051, places=12)
        for row, expected in zip(
                r["psrr_grade_rows"], [0.051, 0.0051, 0.00051]):
            self.assertAlmostEqual(row["output_ripple_v"], expected,
                                   places=12)
        # Assumed load step droops by assumed response charge
        # over assumed capacitance plus assumed series
        # resistance; the smallest assumed capacitance droops
        # past the whole assumed output.
        for row, expected in zip(
                r["transient_rows"],
                [5.025, 0.525, 0.13138297872340426,
                 0.03563829787234043]):
            self.assertAlmostEqual(row["total_droop_v"], expected,
                                   places=12)
        self.assertGreater(
            r["transient_rows"][0]["droop_fraction_of_output"], 1.0)
        # Assumed dissipation heats through assumed thermal
        # resistance: even the smallest assumed resistance
        # breaks the assumed junction limit at the assumed
        # reference load, and the assumed short circuit
        # survives only by assumed thermal shutdown duty cycle.
        self.assertAlmostEqual(
            r["thermal_rows"][0]["reference_junction_temperature_c"],
            152.24, places=9)
        self.assertGreater(
            r["thermal_rows"][0]["reference_junction_temperature_c"],
            125.0)
        self.assertAlmostEqual(
            r["thermal_rows"][1]["short_circuit_duty_cycle"],
            0.06666666666666667, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(req["reference_dissipation_w"], 4.362,
                               places=9)
        self.assertAlmostEqual(
            req["short_circuit_dissipation_w"], 18.0, places=12)
        self.assertAlmostEqual(
            req["max_input_voltage_for_heat_budget_v"],
            4.291417165668663, places=12)
        self.assertAlmostEqual(
            req["max_input_voltage_for_efficiency_budget_v"],
            6.586826347305389, places=12)
        self.assertAlmostEqual(req["max_load_current_thermal_a"],
                               0.13655172413793104, places=12)
        self.assertAlmostEqual(
            req["max_quiescent_current_for_sleep_budget_a"],
            0.0031666666666666666, places=15)
        self.assertAlmostEqual(
            req["min_psrr_grade_for_ripple_budget_db"],
            74.15140352195873, places=9)
        self.assertAlmostEqual(
            req["min_capacitance_for_droop_budget_f"],
            6.666666666666666e-05, places=15)
        self.assertAlmostEqual(
            req["max_pass_resistance_at_empty_source_ohms"], 0.6,
            places=12)
        self.assertAlmostEqual(
            req["max_thermal_resistance_at_reference_k_per_w"],
            13.755158184319122, places=9)
        with self.assertRaises(ValueError):
            eloran_receiver_linear_regulator_sensitivity(
                assumed_reference_input_voltage_v=3.3)
        with self.assertRaises(ValueError):
            eloran_receiver_linear_regulator_sensitivity(
                assumed_droop_budget_v=0.025)

    def test_receiver_watchdog_timeout_is_a_window(self):
        r = eloran_receiver_watchdog_sensitivity()
        # Assumed nominal timeout 2 s is an assumed band: at
        # assumed tolerance 0.5 the assumed minimum equals the
        # assumed 1 s service period and leaves no margin.
        for row, expected in zip(
                r["tolerance_rows"], [1.98, 1.9, 1.6, 1.0]):
            self.assertAlmostEqual(row["min_timeout_s"], expected,
                                   places=12)
        for row, expected in zip(
                r["tolerance_rows"], [2.02, 2.1, 2.4, 3.0]):
            self.assertAlmostEqual(row["max_timeout_s"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["tolerance_rows"][-1]["service_margin_s"], 0.0,
            places=12)
        # Assumed blocking adds to the assumed service period:
        # only the largest assumed blocking false-resets against
        # the assumed minimum timeout of 1.6 s.
        for row, expected in zip(
                r["blocking_rows"], [0.6, 0.5, 0.1, -0.9]):
            self.assertAlmostEqual(
                row["margin_to_min_timeout_s"], expected, places=12)
        self.assertEqual(
            [row["false_reset"] for row in r["blocking_rows"]],
            [False, False, False, True])
        # Assumed window opens at 0.8 s: assumed service at
        # 0.1/0.5 s is too early, 1.5 s is accepted, 2.5 s late.
        self.assertEqual(
            [row["accepted"] for row in r["window_rows"]],
            [False, False, True, False])
        self.assertEqual(
            [row["too_early"] for row in r["window_rows"]],
            [True, True, False, False])
        # Assumed boot at or past the assumed minimum timeout
        # boot-loops without assumed blanking, and the assumed
        # blanking is unprotected assumed boot time.
        for row, expected in zip(
                r["boot_rows"], [0.0, 0.4, 3.4, 13.4]):
            self.assertAlmostEqual(row["blanking_needed_s"],
                                   expected, places=12)
        self.assertAlmostEqual(
            r["boot_rows"][-1]["unprotected_fraction_of_boot"],
            0.8933333333333333, places=12)
        # Assumed hang costs assumed maximum timeout plus reset
        # pulse, reboot and reacquisition: 14.5 s assumed down
        # per assumed hang however rare the assumed hang.
        for row, expected in zip(
                r["hang_rows"],
                [0.9999983217592593, 0.9999832175925926,
                 0.9998321759259259, 0.9983217592592593]):
            self.assertAlmostEqual(row["availability_fraction"],
                                   expected, places=12)
        self.assertAlmostEqual(
            r["hang_rows"][2]["downtime_per_hang_s"], 14.5,
            places=12)
        # Assumed stale distance is assumed speed times assumed
        # downtime: about 201.388889 m at the assumed reference
        # speed, past the assumed 30 m budget.
        for row, expected in zip(
                r["stale_rows"],
                [20.3, 201.38888888888889, 1006.9444444444445]):
            self.assertAlmostEqual(row["stale_distance_worst_m"],
                                   expected, places=9)
        # Assumed rare blocking compounds over assumed services
        # in a day: even the smallest assumed probability reads
        # about 31.536 assumed false resets a year.
        for row, expected in zip(
                r["false_rows"],
                [31.536, 315.36, 3153.6, 31536.0]):
            self.assertAlmostEqual(
                row["expected_false_resets_per_year"], expected,
                places=9)
        # Assumed latent watchdog failure grows with assumed
        # proof-test interval: yearly assumed proof leaves
        # assumed mean latent probability 0.005.
        for row, expected in zip(
                r["proof_rows"],
                [1.3698630136986302e-05, 0.000410958904109589,
                 0.005]):
            self.assertAlmostEqual(
                row["mean_latent_failure_probability"], expected,
                places=15)
        req = r["requirements"]
        self.assertAlmostEqual(req["min_timeout_s"], 1.6, places=12)
        self.assertAlmostEqual(req["max_timeout_s"], 2.4, places=12)
        self.assertAlmostEqual(req["window_open_s"], 0.8, places=12)
        self.assertAlmostEqual(req["window_width_s"], 0.8, places=12)
        self.assertAlmostEqual(
            req["max_service_period_with_margin_s"], 1.2, places=12)
        self.assertAlmostEqual(req["max_blocking_time_s"], 0.6,
                               places=12)
        self.assertAlmostEqual(
            req["blanking_needed_for_reference_boot_s"], 3.4,
            places=12)
        self.assertAlmostEqual(req["downtime_per_hang_s"], 14.5,
                               places=12)
        self.assertAlmostEqual(
            req["max_downtime_for_stale_budget_s"], 2.16, places=12)
        self.assertAlmostEqual(
            req["max_false_block_probability"],
            3.1709791983764586e-08, places=18)
        self.assertAlmostEqual(
            req["max_proof_test_interval_days"], 73.0, places=12)
        self.assertAlmostEqual(
            req["max_tolerance_fraction_for_service"], 0.5,
            places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_watchdog_sensitivity(
                assumed_service_period_s=1.6)
        with self.assertRaises(ValueError):
            eloran_receiver_watchdog_sensitivity(
                assumed_window_open_fraction=1.0)

    def test_receiver_rtc_backup_ppm_is_not_time(self):
        r = eloran_receiver_rtc_backup_sensitivity()
        # Assumed offset is assumed drift without an assumed
        # resync interval: assumed 20 ppm reads 1.728 s a day.
        for row, expected in zip(
                r["offset_rows"], [0.1728, 0.432, 1.728, 8.64]):
            self.assertAlmostEqual(row["drift_s_per_day"], expected,
                                   places=12)
        for row, expected in zip(
                r["offset_rows"],
                [63.072, 157.68, 630.72, 3153.6]):
            self.assertAlmostEqual(row["drift_s_per_year"], expected,
                                   places=9)
        # Assumed parabolic temperature term: calibration at
        # the assumed turnover says nothing assumed hot or cold.
        for row, expected in zip(
                r["temperature_rows"],
                [-81.0, -25.0, 0.0, -9.0, -49.0, -144.0]):
            self.assertAlmostEqual(row["offset_ppm"], expected,
                                   places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][0]["drift_s_per_day"], -6.9984,
            places=12)
        self.assertAlmostEqual(
            r["temperature_rows"][-1]["drift_s_per_day"], -12.4416,
            places=12)
        # Assumed aging integrates with the square of assumed
        # years: assumed 1 ppm a year is 1,576.8 s in ten.
        for row, expected in zip(
                r["aging_rows"], [788.4, 1576.8, 4730.4]):
            self.assertAlmostEqual(
                row["integrated_time_error_s_by_years"][-1],
                expected, places=9)
        self.assertAlmostEqual(
            r["aging_rows"][1]["offset_ppm_by_years"][-1], 10.0,
            places=12)
        # Assumed wall-clock holdover is not ranging holdover:
        # assumed 20 ppm for an assumed minute is already
        # about 359,750.9496 assumed equivalent metres.
        for row, expected in zip(
                r["holdover_rows"],
                [5995.84916, 359750.9496, 21585056.976,
                 518041367.424]):
            self.assertAlmostEqual(
                row["equivalent_range_error_m"], expected, places=6)
        for row, expected in zip(
                r["sync_rows"], [50.0, 500.0, 50000.0, 3000000.0]):
            self.assertAlmostEqual(
                row["max_resync_interval_s"], expected, places=9)
        # Assumed self-discharge is a second assumed load of
        # about 0.502283 uA beside the assumed clock current.
        for row, expected in zip(
                r["cell_rows"],
                [20.045558086560362, 13.373860182370818,
                 8.02919708029197, 3.651452282157676]):
            self.assertAlmostEqual(row["backup_life_years"],
                                   expected, places=12)
        self.assertAlmostEqual(
            r["cell_rows"][0]["life_years_without_self_discharge"],
            40.182648401826484, places=12)
        # Assumed capacitor hold is window over total assumed
        # current: assumed leakage and assumed series drop
        # spend it before assumed farads can help.
        for row, expected in zip(
                r["capacitor_rows"],
                [1.7361111111111112, 8.159722222222221,
                 17.361111111111107, 86.80555555555554]):
            self.assertAlmostEqual(
                row["hold_days_at_reference_current"], expected,
                places=12)
        for row, expected in zip(
                r["leakage_rows"],
                [17.361111111111107, 11.574074074074073,
                 5.787037037037036, 1.578282828282828]):
            self.assertAlmostEqual(
                row["hold_days_at_reference_capacitance"], expected,
                places=12)
        for row, expected in zip(
                r["switchover_rows"],
                [17.361111111111107, 15.046296296296294,
                 13.888888888888886, 9.259259259259258]):
            self.assertAlmostEqual(
                row["hold_days_at_reference_capacitance"], expected,
                places=12)
        # A dead assumed backup makes every assumed outage an
        # assumed cold start: 62 s assumed down against 7 s.
        for row, expected in zip(
                r["restart_rows"],
                [0.9999928240740741, 0.9999282407407407,
                 0.9992824074074074, 0.992824074074074]):
            self.assertAlmostEqual(
                row["cold_availability_fraction"], expected,
                places=15)
        self.assertAlmostEqual(
            r["restart_rows"][-1]["warm_availability_fraction"],
            0.9991898148148148, places=15)
        req = r["requirements"]
        self.assertAlmostEqual(req["voltage_window_v"], 1.5,
                               places=12)
        self.assertAlmostEqual(
            req["self_discharge_equivalent_ua"],
            0.5022831050228311, places=15)
        self.assertAlmostEqual(
            req["max_offset_ppm_for_1s_over_30_days"],
            0.38580246913580246, places=15)
        self.assertAlmostEqual(
            req["max_offset_ppm_for_60s_over_1_year"],
            1.9025875190258752, places=15)
        self.assertAlmostEqual(
            req["max_offset_ppm_for_range_budget_over_1s"],
            0.10006922855944561, places=15)
        self.assertAlmostEqual(
            req["max_offset_ppm_for_range_budget_over_1_hour"],
            2.7797007933179336e-05, places=18)
        self.assertAlmostEqual(
            req["max_backup_current_ua_for_life_budget"],
            1.506849315068493, places=15)
        self.assertAlmostEqual(
            req["min_capacitance_f_for_hold_budget"], 1.728,
            places=12)
        for got, expected in zip(
                req["max_temperature_deviation_k_by_drift_budget"],
                [11.180339887498949, 22.360679774997898]):
            self.assertAlmostEqual(got, expected, places=15)
        self.assertAlmostEqual(
            req["max_aging_rate_ppm_per_year_for_error_budget"],
            0.0380517503805175, places=15)
        self.assertAlmostEqual(
            req["extra_cold_start_downtime_s"], 55.0, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_rtc_backup_sensitivity(
                assumed_backup_source_voltage_v=1.8)
        with self.assertRaises(ValueError):
            eloran_receiver_rtc_backup_sensitivity(
                assumed_series_drops_v=(1.5,))

    def test_receiver_brownout_threshold_is_a_window(self):
        r = eloran_receiver_brownout_supervisor_sensitivity()
        # Assumed threshold below assumed minimum operating
        # voltage runs undefined before reset ever asserts.
        for row, expected in zip(
                r["threshold_rows"], [-0.07, 0.1, 0.23, 0.38]):
            self.assertAlmostEqual(
                row["margin_above_minimum_operating_v"], expected,
                places=12)
        self.assertTrue(
            r["threshold_rows"][0]["runs_undefined_before_reset"])
        self.assertFalse(
            r["threshold_rows"][2]["runs_undefined_before_reset"])
        # Assumed tolerance widens both ends at once.
        for row, expected in zip(
                r["tolerance_rows"],
                [0.21535, 0.2007, 0.1714, 0.0835]):
            self.assertAlmostEqual(
                row["low_margin_above_minimum_v"], expected,
                places=12)
        for row, expected in zip(
                r["tolerance_rows"],
                [0.35535, 0.3407, 0.3114, 0.2235]):
            self.assertAlmostEqual(
                row["high_margin_below_nominal_v"], expected,
                places=12)
        # Assumed rail tolerance and ripple spend the false-
        # reset margin: worst assumed trough crosses reference.
        for row, expected in zip(
                r["rail_rows"], [0.337, 0.304, 0.205, 0.04]):
            self.assertAlmostEqual(
                row["margin_above_reference_threshold_v"], expected,
                places=12)
        for row, expected in zip(
                r["ripple_rows"], [0.195, 0.155, 0.105, 0.005]):
            self.assertAlmostEqual(
                row["margin_at_reference_rail_v"], expected,
                places=12)
        self.assertAlmostEqual(
            r["ripple_rows"][1]["trough_at_worst_rail_v"], 2.92,
            places=12)
        # Assumed hysteresis below twice assumed ripple chatters.
        for row, expected in zip(
                r["hysteresis_rows"], [2.93, 2.94, 2.98, 3.03]):
            self.assertAlmostEqual(
                row["release_threshold_v"], expected, places=12)
        self.assertTrue(
            r["hysteresis_rows"][2]["chatters_at_reference_ripple"])
        self.assertFalse(
            r["hysteresis_rows"][3]["chatters_at_reference_ripple"])
        # Assumed slow fall spends assumed minutes in the band;
        # assumed fast fall gives assumed delay milliseconds.
        for row, expected in zip(
                r["fall_rows"], [230.0, 23.0, 2.3, 0.23, 0.023]):
            self.assertAlmostEqual(
                row["seconds_in_band"], expected, places=12)
        for row, expected in zip(
                r["delay_rows"],
                [230000.0, 23000.0, 2300.0, 230.0]):
            self.assertAlmostEqual(
                row["max_fall_rate_v_per_s"], expected, places=9)
        # Assumed dip ride-through is charge over load: the
        # assumed reference capacitor holds milliseconds only.
        for row, expected in zip(
                r["capacitance_rows"],
                [0.000023, 0.00023, 0.0023, 0.023]):
            self.assertAlmostEqual(
                row["ride_through_s"], expected, places=15)
        for row, expected in zip(
                r["load_rows"], [0.023, 0.0023, 0.00046, 0.00023]):
            self.assertAlmostEqual(
                row["ride_through_s"], expected, places=15)
        for row, expected in zip(
                r["dip_rows"],
                [0.0004347826086956522, 0.004347826086956522,
                 0.043478260869565216, 0.43478260869565216]):
            self.assertAlmostEqual(
                row["min_capacitance_f"], expected, places=15)
        # Assumed reset timeout is downtime with boot and
        # reacquisition; stale budget already negative.
        for row, expected in zip(
                r["timeout_rows"], [7.001, 7.01, 7.1, 8.0]):
            self.assertAlmostEqual(
                row["downtime_s"], expected, places=12)
        self.assertAlmostEqual(
            r["timeout_rows"][2]["stale_distance_m"],
            98.61111111111111, places=12)
        for row, expected in zip(
                r["event_rows"],
                [0.9999991782407407, 0.9999917824074074,
                 0.9999178240740741, 0.9991782407407407]):
            self.assertAlmostEqual(
                row["availability_fraction"], expected, places=15)
        # Assumed quiescent current is a sleep load.
        for row, expected in zip(
                r["quiescent_rows"],
                [1729.62501729625, 172.962501729625,
                 17.2962501729625, 1.72962501729625]):
            self.assertAlmostEqual(
                row["battery_years"], expected, places=12)
        req = r["requirements"]
        self.assertAlmostEqual(req["band_v"], 0.23, places=12)
        self.assertAlmostEqual(
            req["rail_reference_low_v"], 3.135, places=12)
        self.assertAlmostEqual(
            req["max_threshold_tolerance_for_minimum"],
            0.07849829351535836, places=15)
        self.assertAlmostEqual(
            req["max_threshold_tolerance_for_rail_reference_low"],
            0.06996587030716724, places=15)
        self.assertAlmostEqual(
            req["min_hysteresis_v_for_reference_ripple"], 0.1,
            places=12)
        self.assertAlmostEqual(
            req["max_hysteresis_v_before_nominal"], 0.37,
            places=12)
        self.assertAlmostEqual(
            req["max_response_delay_s_at_fastest_fall"], 0.023,
            places=12)
        self.assertAlmostEqual(
            req["min_capacitance_f_for_dip_budget"],
            0.043478260869565216, places=15)
        self.assertAlmostEqual(
            req["max_load_current_a_for_dip_budget"], 0.0023,
            places=15)
        self.assertAlmostEqual(
            req["max_downtime_for_stale_budget_s"], 2.16,
            places=12)
        self.assertAlmostEqual(
            req["max_reset_timeout_s_for_stale_budget"], -4.84,
            places=12)
        self.assertAlmostEqual(
            req["max_quiescent_current_ua_for_sleep_budget"],
            17.2962501729625, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_brownout_supervisor_sensitivity(
                assumed_reference_threshold_v=2.7)
        with self.assertRaises(ValueError):
            eloran_receiver_brownout_supervisor_sensitivity(
                assumed_reference_threshold_v=3.3)

    def test_receiver_soft_start_inrush_capacitor_bills_supply(self):
        r = eloran_receiver_soft_start_inrush_sensitivity()
        # Assumed discharged bulk capacitance stores assumed
        # charge and energy quadratic in assumed input.
        for row, expected in zip(
                r["capacitance_rows"],
                [0.0072, 0.072, 0.72, 3.384]):
            self.assertAlmostEqual(
                row["stored_energy_j"], expected, places=12)
        for row, expected in zip(
                r["capacitance_rows"],
                [0.012, 0.12, 1.2, 5.64]):
            self.assertAlmostEqual(
                row["ramp_current_at_reference_a"], expected,
                places=12)
        # Assumed uncontrolled peak is assumed input over
        # assumed source resistance alone.
        for row, expected in zip(
                r["source_rows"], [1200.0, 120.0, 24.0, 12.0]):
            self.assertAlmostEqual(
                row["uncontrolled_peak_a"], expected, places=12)
        # Assumed linear ramp trades assumed peak for assumed
        # time; assumed average dissipation follows energy.
        for row, expected in zip(
                r["ramp_rows"], [120.0, 12.0, 1.2, 0.12]):
            self.assertAlmostEqual(
                row["ramp_current_a"], expected, places=12)
        for row, expected in zip(
                r["ramp_rows"], [720.0, 72.0, 7.2, 0.72]):
            self.assertAlmostEqual(
                row["average_dissipation_w"], expected, places=12)
        for row, expected in zip(
                r["ramp_rows"], [7.001, 7.01, 7.1, 8.0]):
            self.assertAlmostEqual(
                row["downtime_s"], expected, places=12)
        # Assumed resistive charging dissipates the stored
        # energy whatever the assumed limit resistance, while
        # assumed peak and assumed fuse stress fall with it.
        for row in r["limit_rows"]:
            self.assertAlmostEqual(
                row["dissipated_energy_j"], 0.72, places=12)
        for row, expected in zip(
                r["limit_rows"], [120.0, 12.0, 1.2, 0.12]):
            self.assertAlmostEqual(
                row["peak_current_a"], expected, places=12)
        for row, expected in zip(
                r["limit_rows"], [7.2, 0.72, 0.072, 0.0072]):
            self.assertAlmostEqual(
                row["i2t_a2s"], expected, places=12)
        self.assertAlmostEqual(
            r["limit_rows"][2]["seconds_to_99_percent"],
            0.4605170185988091, places=15)
        # Assumed smallest fuse melting integral does not
        # survive the assumed reference charge.
        self.assertFalse(r["fuse_rows"][0]["survives_reference_charge"])
        self.assertTrue(r["fuse_rows"][1]["survives_reference_charge"])
        self.assertAlmostEqual(
            r["fuse_rows"][1]["margin_over_reference_i2t"],
            1.388888888888889, places=12)
        # Assumed fastest ramp droops the assumed source by
        # the whole assumed input; assumed reference by 0.12 V.
        for row, expected in zip(
                r["droop_rows"], [12.0, 1.2, 0.12, 0.012]):
            self.assertAlmostEqual(
                row["source_droop_v"], expected, places=12)
        # Assumed pass-element heating is assumed average
        # dissipation times assumed transient impedance.
        for row, expected in zip(
                r["thermal_rows"], [3.6, 14.4, 72.0, 360.0]):
            self.assertAlmostEqual(
                row["temperature_rise_k"], expected, places=12)
        # Assumed bypass closed on assumed residual voltage
        # starts a second assumed inrush.
        for row, expected in zip(
                r["bypass_rows"], [60.0, 12.0, 1.2, 0.12]):
            self.assertAlmostEqual(
                row["second_peak_a"], expected, places=12)
        # Assumed precharge near the assumed input still
        # leaves an assumed double-digit peak at 0.9.
        for row, expected in zip(
                r["precharge_rows"], [120.0, 60.0, 12.0, 1.2]):
            self.assertAlmostEqual(
                row["uncontrolled_peak_a"], expected, places=12)
        # Assumed hot limiter resistance has spent the assumed
        # cold protection: peak rises twentyfold.
        for row, expected in zip(
                r["ntc_rows"], [1.2, 2.4, 12.0, 24.0]):
            self.assertAlmostEqual(
                row["peak_current_a"], expected, places=12)
        # Assumed current limit at or below assumed load
        # never finishes charging.
        self.assertFalse(r["stall_rows"][0]["ever_finishes"])
        self.assertFalse(r["stall_rows"][1]["ever_finishes"])
        self.assertIsNone(r["stall_rows"][1]["charge_time_s"])
        self.assertAlmostEqual(
            r["stall_rows"][2]["charge_time_s"], 0.12, places=12)
        self.assertAlmostEqual(
            r["stall_rows"][3]["charge_time_s"], 0.03, places=12)
        # Assumed repetition averages the assumed per-start
        # energy over the assumed day.
        for row, expected in zip(
                r["repetition_rows"], [0.72, 7.2, 72.0, 720.0]):
            self.assertAlmostEqual(
                row["dissipated_energy_per_day_j"], expected,
                places=12)
        req = r["requirements"]
        self.assertAlmostEqual(req["charge_c"], 0.12, places=12)
        self.assertAlmostEqual(
            req["min_ramp_time_s_for_peak_budget"], 0.06, places=12)
        self.assertAlmostEqual(
            req["max_capacitance_f_for_peak_budget_at_reference_ramp"],
            0.016666666666666666, places=15)
        self.assertAlmostEqual(
            req["min_limit_resistance_ohm_for_peak_budget"], 6.0,
            places=12)
        self.assertAlmostEqual(
            req["max_limit_resistance_ohm_for_charge_time_budget"],
            21.714724095162595, places=12)
        self.assertAlmostEqual(
            req["min_fuse_melting_i2t_a2s_with_safety_factor"],
            0.144, places=12)
        self.assertAlmostEqual(
            req["max_residual_fraction_for_peak_budget"],
            0.016666666666666666, places=15)
        self.assertAlmostEqual(
            req["min_precharge_fraction_for_peak_budget"],
            0.9833333333333333, places=15)
        self.assertAlmostEqual(
            req["min_ramp_time_s_for_dissipation_budget"], 0.144,
            places=12)
        self.assertAlmostEqual(
            req["max_starts_per_day_for_average_power_budget"],
            1200.0, places=12)
        self.assertAlmostEqual(
            req["min_current_limit_a_for_charge_time_budget"], 1.12,
            places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_soft_start_inrush_sensitivity(
                assumed_input_v=0.0)
        with self.assertRaises(ValueError):
            eloran_receiver_soft_start_inrush_sensitivity(
                assumed_residual_fractions=(1.0,))

    def test_receiver_power_sequencing_order_is_specification(self):
        r = eloran_receiver_power_sequencing_sensitivity()
        rails = {row["rail_v"]: row for row in r["rail_rows"]}
        # Assumed valid at 95% of ramp: delay + 0.95 * ramp.
        self.assertAlmostEqual(rails[1.0]["valid_time_ms"], 0.95,
                               places=12)
        self.assertAlmostEqual(rails[5.0]["valid_time_ms"], 17.6,
                               places=12)
        self.assertAlmostEqual(rails[3.3]["slew_v_per_ms"], 0.825,
                               places=12)
        gaps = r["gap_rows"]
        self.assertAlmostEqual(gaps[0]["nominal_gap_ms"], 2.95,
                               places=12)
        # Worst case: earlier rail late, later rail early.
        self.assertAlmostEqual(gaps[0]["worst_case_gap_ms"], 1.695,
                               places=12)
        self.assertTrue(all(
            row["order_preserved_worst_case"] for row in gaps))
        back = {row["series_resistance_ohm"]: row
                for row in r["backfeed_rows"]}
        # Assumed excess 3.3 - 0.3 - 1.0 = 2.0 V over series R.
        self.assertAlmostEqual(back[10.0]["backfeed_current_a"], 0.2,
                               places=12)
        self.assertAlmostEqual(back[10000.0]["backfeed_current_a"],
                               0.0002, places=12)
        self.assertFalse(back[1000.0]["within_current_budget"])
        self.assertTrue(back[10000.0]["within_current_budget"])
        reset = {row["reset_delay_ms"]: row
                 for row in r["reset_rows"]}
        # Ready at 17.6 + 5 + 2 = 24.6 ms; power-good release is
        # 7 ms early, only the 10 ms assumed delay clears it.
        self.assertAlmostEqual(
            reset[0.0]["margin_after_ready_ms"], -7.0, places=12)
        self.assertFalse(reset[5.0]["released_after_ready"])
        self.assertTrue(reset[10.0]["released_after_ready"])
        discharge = {row["discharge_resistance_ohm"]: row
                     for row in r["discharge_rows"]}
        self.assertAlmostEqual(
            discharge[1000.0]["seconds_to_residual_threshold"],
            0.23025850929940456, places=12)
        restart = {row["restart_wait_s"]: row
                   for row in r["restart_rows"]}
        self.assertAlmostEqual(restart[0.01]["residual_fraction"],
                               0.9048374180359595, places=12)
        self.assertFalse(restart[0.1]["below_residual_threshold"])
        self.assertTrue(restart[1.0]["below_residual_threshold"])
        timeouts = {row["fault_timeout_ms"]: row
                    for row in r["timeout_rows"]}
        self.assertTrue(
            timeouts[10.0]["false_fault_on_healthy_start"])
        self.assertFalse(
            timeouts[20.0]["false_fault_on_healthy_start"])
        dips = {row["dip_fraction"]: row for row in r["dip_rows"]}
        self.assertTrue(dips[0.05]["stays_valid"])
        self.assertFalse(dips[0.1]["stays_valid"])
        req = r["requirements"]
        self.assertAlmostEqual(req["sequence_full_time_ms"], 18.0,
                               places=12)
        self.assertAlmostEqual(req["ready_time_ms"], 24.6,
                               places=12)
        self.assertAlmostEqual(req["backfeed_voltage_v"], 3.0,
                               places=12)
        self.assertAlmostEqual(
            req["backfeed_ratio_to_core_nominal"], 3.0, places=12)
        self.assertAlmostEqual(
            req["min_series_resistance_ohm_for_backfeed_budget"],
            2000.0, places=12)
        self.assertAlmostEqual(
            req["min_reset_delay_ms_after_power_good"], 7.0,
            places=12)
        self.assertAlmostEqual(
            req["min_discharge_wait_s_to_residual_threshold"],
            0.23025850929940456, places=12)
        self.assertAlmostEqual(
            req["max_dip_fraction_staying_valid"], 0.05, places=12)
        self.assertAlmostEqual(req["downtime_s"], 7.018, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_power_sequencing_sensitivity(
                assumed_valid_fraction=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_power_sequencing_sensitivity(
                assumed_rail_delays_ms=(0.0,))


    def test_receiver_crystal_startup_q_is_a_startup_time(self):
        r = eloran_receiver_crystal_startup_sensitivity()
        q = {row["q_factor"]: row for row in r["q_rows"]}
        # Declared envelope tau = Q / (pi f); startup is tau times
        # ln(assumed growth ratio 1e6) at reference margin 2.
        self.assertAlmostEqual(q[10000.0]["startup_ms"],
                               4.397613593276565, places=12)
        self.assertTrue(q[10000.0]["within_startup_budget"])
        self.assertAlmostEqual(q[300000.0]["startup_ms"],
                               131.92840779829697, places=12)
        self.assertFalse(q[30000.0]["within_startup_budget"])
        margins = {row["esr_ohm"]: row for row in r["margin_rows"]}
        # Assumed negative resistance 200 ohm over assumed ESR.
        self.assertAlmostEqual(margins[25.0]["margin_factor"], 8.0,
                               places=12)
        self.assertTrue(margins[25.0]["meets_required_margin"])
        self.assertFalse(margins[50.0]["meets_required_margin"])
        self.assertFalse(margins[200.0]["oscillates"])
        growth = {row["margin_factor"]: row
                  for row in r["growth_rows"]}
        # Near margin 1 the declared model stretches startup.
        self.assertAlmostEqual(
            growth[1.1]["startup_ms_at_reference_q"],
            131.92840779829686, places=12)
        self.assertAlmostEqual(
            growth[10.0]["startup_ms_at_reference_q"],
            1.4658711977588554, places=12)
        loads = {row["load_capacitance_pf"]: row
                 for row in r["load_rows"]}
        self.assertAlmostEqual(loads[18.0]["pulling_ppm"],
                               43.47826086956522, places=12)
        self.assertAlmostEqual(
            loads[8.0]["offset_from_reference_ppm"],
            33.4448160535117, places=12)
        self.assertAlmostEqual(
            loads[18.0]["sensitivity_ppm_per_pf"],
            -1.890359168241966, places=12)
        drive = {row["drive_current_ua"]: row
                 for row in r["drive_rows"]}
        self.assertAlmostEqual(drive[500.0]["drive_power_uw"], 6.25,
                               places=12)
        self.assertFalse(drive[500.0]["within_drive_budget"])
        req = r["requirements"]
        self.assertAlmostEqual(req["max_q_for_startup_budget"],
                               11369.802948682012, places=9)
        self.assertAlmostEqual(
            req["max_esr_ohm_for_required_margin"], 40.0, places=12)
        self.assertAlmostEqual(req["stray_offset_ppm"],
                               -1.8115942028985543, places=12)
        self.assertAlmostEqual(
            req["max_stray_pf_for_frequency_budget"], 0.529,
            places=12)
        self.assertAlmostEqual(
            req["max_drive_current_ua_for_drive_budget"], 200.0,
            places=12)
        self.assertAlmostEqual(req["pushing_ppm"], 0.05, places=12)
        self.assertAlmostEqual(
            req["stray_range_error_m_over_holdover"],
            543.1022789855083, places=9)
        self.assertAlmostEqual(
            req["max_ppm_for_range_budget_over_holdover"],
            0.10006922855944561, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_crystal_startup_sensitivity(
                assumed_margin_factors=(1.0,))
        with self.assertRaises(ValueError):
            eloran_receiver_crystal_startup_sensitivity(
                assumed_amplitude_growth_ratio=1.0)

    def test_receiver_pll_lock_bandwidth_is_a_window(self):
        r = eloran_receiver_pll_lock_sensitivity()
        bw = {row["loop_bandwidth_hz"]: row
              for row in r["bandwidth_rows"]}
        # Declared envelope exp(-zeta * 2 pi BW t) to assumed
        # residual 0.001 at assumed damping sqrt(2)/2.
        self.assertAlmostEqual(bw[1000.0]["settling_ms"],
                               1.554791196422, places=12)
        self.assertFalse(bw[1000.0]["within_settling_budget"])
        self.assertTrue(bw[10000.0]["within_settling_budget"])
        # Declared single-pole spur reading 20 log10(f_ref / BW)
        # from assumed unfiltered -20 dBc.
        self.assertAlmostEqual(bw[1000.0]["residual_spur_dbc"],
                               -100.0, places=12)
        self.assertTrue(bw[1000.0]["within_spur_budget"])
        self.assertFalse(bw[10000.0]["within_spur_budget"])
        damping = {row["damping"]: row for row in r["damping_rows"]}
        self.assertAlmostEqual(damping[0.3]["overshoot_fraction"],
                               0.3723261049265864, places=12)
        self.assertAlmostEqual(
            damping[0.7071067811865476]["overshoot_fraction"],
            0.04321391826377224, places=12)
        self.assertEqual(damping[1.0]["overshoot_fraction"], 0.0)
        pull = {row["initial_offset_hz"]: row
                for row in r["pull_in_rows"]}
        # Declared pull-in reading, quadratic in assumed offset.
        self.assertAlmostEqual(pull[100000.0]["pull_in_s"],
                               1.1253953951963827, places=12)
        self.assertFalse(pull[100000.0]["within_pull_in_budget"])
        self.assertTrue(pull[10000.0]["within_pull_in_budget"])
        mult = {row["multiplication_ratio"]: row
                for row in r["multiplication_rows"]}
        self.assertAlmostEqual(
            mult[100.0]["output_phase_noise_dbc_hz"], -110.0,
            places=12)
        self.assertFalse(mult[100.0]["within_phase_noise_budget"])
        self.assertTrue(mult[25.0]["within_phase_noise_budget"])
        # Ideal assumed time jitter is conserved; only its phase
        # reading grows with assumed output frequency.
        self.assertAlmostEqual(mult[100.0]["time_jitter_ps"], 1.0,
                               places=12)
        self.assertAlmostEqual(mult[100.0]["phase_jitter_deg"], 0.36,
                               places=12)
        req = r["requirements"]
        self.assertAlmostEqual(
            req["min_loop_bandwidth_hz_for_settling_budget"],
            1554.791196422, places=9)
        self.assertAlmostEqual(
            req["max_loop_bandwidth_hz_for_spur_budget"],
            3162.2776601683795, places=9)
        self.assertGreater(req["bandwidth_window_ratio"], 1.0)
        self.assertAlmostEqual(
            req["max_initial_offset_hz_for_pull_in_budget"],
            29809.001788581805, places=9)
        self.assertAlmostEqual(
            req["max_multiplication_ratio_for_phase_noise_budget"],
            31.622776601683793, places=12)
        with self.assertRaises(ValueError):
            eloran_receiver_pll_lock_sensitivity(
                assumed_settling_fraction=1.0)
        with self.assertRaises(ValueError):
            eloran_receiver_pll_lock_sensitivity(
                assumed_spur_budget_dbc=-20.0)

    def test_time_to_alert_latency_is_an_error_term(self):
        result = integrity_time_to_alert_sensitivity()
        rows = {r["assumed_ramp_rate_m_per_s"]: r for r in result["rows"]}
        # Assumed threshold 15 m, assumed alert limit 30 m: the latency
        # left after detection is (30 - 15) / rate.
        self.assertAlmostEqual(rows[0.5]["seconds_to_detection_threshold"],
                               30.0, places=4)
        self.assertAlmostEqual(rows[0.5]["max_latency_after_threshold_s"],
                               30.0, places=4)
        self.assertAlmostEqual(rows[5.0]["max_latency_after_threshold_s"],
                               3.0, places=4)
        self.assertAlmostEqual(rows[0.05]["max_latency_after_threshold_s"],
                               300.0, places=4)
        # Error at alert is threshold + rate * latency: an assumed
        # 60 s chain at an assumed 0.5 m/s ramp alerts at 45 m, past
        # the assumed 30 m limit, even though detection was on time.
        self.assertAlmostEqual(
            rows[0.5]["error_at_alert_by_latency_m"]["60.0"], 45.0,
            places=4)
        self.assertGreater(
            rows[0.5]["error_at_alert_by_latency_m"]["60.0"], 30.0)
        self.assertAlmostEqual(
            rows[0.1]["error_at_alert_by_latency_m"]["30.0"], 18.0,
            places=4)
        # Exposure: distance travelled while already wrong.
        exposure = {r["assumed_speed_m_per_s"]: r
                    for r in result["exposure_rows"]}
        self.assertAlmostEqual(
            exposure[round(50.0 / 3.6, 4)][
                "distance_travelled_during_latency_m"]["30.0"],
            416.6667, places=4)
        # A periodic alert message costs its full interval worst-case.
        broadcast = {r["assumed_broadcast_interval_s"]: r
                     for r in result["broadcast_rows"]}
        self.assertAlmostEqual(broadcast[60.0]["mean_wait_s"], 30.0,
                               places=4)
        self.assertAlmostEqual(broadcast[60.0]["worst_case_wait_s"], 60.0,
                               places=4)
        with self.assertRaises(ValueError):
            integrity_time_to_alert_sensitivity(
                assumed_ramp_rates_m_per_s=(0.0,))
        with self.assertRaises(ValueError):
            integrity_time_to_alert_sensitivity(
                assumed_detection_threshold_m=30.0)

    def test_protection_level_is_not_accuracy(self):
        result = protection_level_sensitivity()
        rows = {r["assumed_integrity_risk"]: r for r in result["rows"]}
        # PL = K * sigma with K = Phi^-1(1 - p/2): an assumed risk
        # of 1e-7 needs K about 5.33, so an assumed sigma of 5 m
        # bounds at about 26.63 m -- about 2.72x the 95% figure.
        self.assertAlmostEqual(rows[1e-7]["multiplier_k"], 5.3267,
                               places=4)
        self.assertAlmostEqual(
            rows[1e-7]["protection_level_by_sigma_m"]["5.0"], 26.6337,
            places=3)
        self.assertAlmostEqual(result["protection_to_p95_ratio"],
                               2.718, places=3)
        # Availability: PL below an assumed 30 m alert limit needs
        # sigma below 30 / K, about 5.63 m at the assumed 1e-7 risk
        # and only about 1.88 m against an assumed 10 m limit.
        self.assertAlmostEqual(
            rows[1e-7]["max_sigma_by_alert_limit_m"]["30.0"], 5.632,
            places=3)
        self.assertAlmostEqual(
            rows[1e-7]["max_sigma_by_alert_limit_m"]["10.0"], 1.877,
            places=3)
        # Tail fragility: true sigma an assumed 1.5x the sizing
        # sigma turns the assumed 1e-7 risk into about 3.8e-4.
        fragility = {r["assumed_sigma_underestimation_factor"]: r
                     for r in result["fragility_rows"]}
        self.assertAlmostEqual(fragility[1.0]["delivered_risk"], 1e-7,
                               delta=1e-9)
        self.assertAlmostEqual(fragility[1.5]["delivered_risk"],
                               3.8355e-4, delta=1e-7)
        self.assertGreater(fragility[1.5]["risk_growth_factor"], 1000)
        with self.assertRaises(ValueError):
            protection_level_sensitivity(assumed_sigmas_m=(0.0,))
        with self.assertRaises(ValueError):
            protection_level_sensitivity(
                assumed_integrity_risks=(1.5,))

    def test_continuity_is_not_availability(self):
        result = continuity_risk_sensitivity()
        rows = {r["assumed_mtbf_hours"]: r for r in result["rows"]}
        # Assumed MTBF 1,000 h with assumed 1 h repair advertises
        # about 99.90% availability, yet an assumed 24 h operation
        # still loses the service with probability about 2.37%.
        self.assertAlmostEqual(
            rows[1000.0]["availability_at_assumed_mttr"], 0.999001,
            places=6)
        self.assertAlmostEqual(
            rows[1000.0]["loss_probability_by_operation_hours"]["24.0"],
            0.023714, places=6)
        self.assertAlmostEqual(
            rows[100.0]["loss_probability_by_operation_hours"]["24.0"],
            0.213372, places=6)
        # Inverting: an assumed 24 h operation at assumed
        # continuity risk 1e-3 demands MTBF of about 23,988 h,
        # and 1e-4 about ten times that.
        required = {r["assumed_operation_hours"]: r
                    for r in result["required_rows"]}
        self.assertAlmostEqual(
            required[24.0]["required_mtbf_hours_by_risk"]["0.001"],
            23988.0, delta=1.0)
        self.assertAlmostEqual(
            required[1.0]["required_mtbf_hours_by_risk"]["0.0001"],
            9999.5, delta=1.0)
        # A second independent layer squares the loss probability,
        # but an assumed 10% common-cause fraction floors it near
        # a tenth of the single-layer figure instead.
        dual = {r["assumed_common_cause_fraction"]: r
                for r in result["dual_rows"]}
        p_single = result["reference_single_layer_loss_probability"]
        self.assertAlmostEqual(
            dual[0.0]["dual_layer_loss_probability"], p_single ** 2,
            places=9)
        self.assertGreater(
            dual[0.1]["dual_layer_loss_probability"],
            5 * dual[0.0]["dual_layer_loss_probability"])
        with self.assertRaises(ValueError):
            continuity_risk_sensitivity(assumed_mtbf_hours=(0.0,))
        with self.assertRaises(ValueError):
            continuity_risk_sensitivity(
                assumed_continuity_risks=(1.5,))

    def test_correlated_fusion_naive_weights_can_hurt(self):
        result = correlated_fusion_sensitivity()
        rows = {r["assumed_correlation"]: r for r in result["rows"]}
        # Assumed sigmas 10 m and 20 m: inverse-variance weight
        # 0.8 claims about 8.94 m, true only at zero correlation.
        self.assertAlmostEqual(result["naive_weight_layer1"], 0.8,
                               places=6)
        self.assertAlmostEqual(result["naive_claimed_sigma_m"],
                               8.944272, places=6)
        self.assertAlmostEqual(rows[0.0]["naive_actual_sigma_m"],
                               8.944272, places=6)
        # Past assumed correlation 0.3125 naive fusion is worse
        # than the assumed 10 m layer alone; at 0.5 it delivers
        # about 10.58 m while still claiming 8.94 m.
        self.assertAlmostEqual(
            result["naive_break_even_correlation"], 0.3125, places=6)
        self.assertAlmostEqual(rows[0.5]["naive_actual_sigma_m"],
                               10.583005, places=6)
        self.assertGreater(rows[0.5]["naive_actual_sigma_m"], 10.0)
        # At assumed correlation 0.5 the optimum gives the worse
        # layer weight zero; at 0.8 it demands a negative weight,
        # a modelling bet on the shared error, not free accuracy.
        self.assertAlmostEqual(rows[0.5]["optimal_weight_layer2"],
                               0.0, places=6)
        self.assertAlmostEqual(rows[0.5]["optimal_fused_sigma_m"],
                               10.0, places=6)
        self.assertAlmostEqual(rows[0.8]["optimal_weight_layer2"],
                               -1 / 3, places=6)
        # Equal assumed 10 m layers: correlation 0.9 leaves about
        # 9.75 m, not the 7.07 m independence would promise.
        equal = {r["assumed_correlation"]: r
                 for r in result["equal_sigma_rows"]}
        self.assertAlmostEqual(equal[0.0]["optimal_fused_sigma_m"],
                               7.071068, places=6)
        self.assertAlmostEqual(equal[0.9]["optimal_fused_sigma_m"],
                               9.746794, places=6)
        with self.assertRaises(ValueError):
            correlated_fusion_sensitivity(assumed_sigma1_m=0.0)
        with self.assertRaises(ValueError):
            correlated_fusion_sensitivity(
                assumed_correlations=(1.0,))

    def test_antenna_lever_arm_rotation_is_apparent_motion(self):
        result = antenna_lever_arm_sensitivity()
        rows = {r["assumed_lever_arm_m"]: r for r in result["rows"]}
        # Uncorrected bias is exactly the assumed lever arm; a
        # half turn moves the reported point by twice it with no
        # radio error at all.
        self.assertAlmostEqual(rows[5.0]["uncorrected_bias_m"], 5.0)
        self.assertAlmostEqual(
            rows[5.0]["apparent_displacement_m"]["180"], 10.0)
        self.assertAlmostEqual(
            rows[15.0]["apparent_displacement_m"]["90"],
            21.213203, places=6)
        self.assertAlmostEqual(
            rows[0.3]["apparent_displacement_m"]["30"],
            0.155291, places=6)
        # Assumed 3 m budget: a quarter turn allows only about
        # 2.12 m of lever arm, a half turn 1.5 m.
        self.assertAlmostEqual(
            result["max_lever_arm_for_budget_m"]["90"],
            2.12132, places=5)
        self.assertAlmostEqual(
            result["max_lever_arm_for_budget_m"]["180"], 1.5)
        # Dual-antenna heading: handset baseline at assumed
        # 0.1 m sigma still leaves about 54 degrees; an assumed
        # 20 m baseline at assumed 1 m sigma leaves about 4.05.
        heading = {r["assumed_baseline_m"]: r
                   for r in result["dual_antenna_heading_rows"]}
        self.assertAlmostEqual(
            heading[0.15]["heading_sigma_deg"]["0.1"],
            54.018979, places=6)
        self.assertAlmostEqual(
            heading[20.0]["heading_sigma_deg"]["1.0"],
            4.051423, places=6)
        with self.assertRaises(ValueError):
            antenna_lever_arm_sensitivity(
                assumed_lever_arms_m=(0.0,))
        with self.assertRaises(ValueError):
            antenna_lever_arm_sensitivity(
                assumed_rotations_deg=(270.0,))

    def test_radial_error_metric_headline_needs_its_definition(self):
        result = radial_error_metric_sensitivity()
        rows = {r["headline_metric"]: r for r in result["rows"]}
        # Same assumed 30 m headline, different services: read as
        # per-axis sigma it implies P80 of about 53.82 m; read as
        # the plan's P80 it implies median about 19.69 m.
        self.assertAlmostEqual(
            rows["per_axis_sigma"]["implied_p80_m"],
            53.823677, places=5)
        self.assertAlmostEqual(
            rows["median_cep50"]["implied_p80_m"],
            45.713623, places=5)
        self.assertAlmostEqual(
            rows["rms_drms"]["implied_p80_m"], 38.059087, places=5)
        self.assertAlmostEqual(
            rows["p80"]["implied_median_m"], 19.687786, places=5)
        self.assertAlmostEqual(
            rows["p80"]["implied_p95_m"], 40.929425, places=5)
        self.assertAlmostEqual(
            rows["2drms"]["implied_p80_m"], 19.029544, places=5)
        # A radius of one per-axis sigma contains about 39.35%
        # of fixes under the premise, not 68%.
        containment = result[
            "containment_probability_at_radius_over_sigma"]
        self.assertAlmostEqual(containment["1.0"], 0.393469, places=6)
        self.assertAlmostEqual(containment["2.0"], 0.864665, places=6)
        self.assertAlmostEqual(result["p80_over_median"], 1.523787,
                               places=6)
        with self.assertRaises(ValueError):
            radial_error_metric_sensitivity(assumed_headline_m=0.0)


    def test_conditional_accuracy_hides_no_fix_attempts(self):
        result = conditional_accuracy_sensitivity()
        rows = {r["assumed_fix_probability"]: r
                for r in result["rows"]}
        # Conditional P80 never moves as the fix rate falls.
        for row in rows.values():
            self.assertAlmostEqual(row["conditional_p80_m"],
                                   17.941226, places=5)
        # Unconditional P80 inflates, then stops existing.
        self.assertAlmostEqual(rows[0.99]["unconditional_p80_m"],
                               18.1696, places=3)
        self.assertAlmostEqual(rows[0.90]["unconditional_p80_m"],
                               20.9629, places=3)
        self.assertAlmostEqual(rows[0.85]["unconditional_p80_m"],
                               23.8043, places=3)
        self.assertIsNone(rows[0.80]["unconditional_p80_m"])
        self.assertIsNone(rows[0.70]["unconditional_p80_m"])
        # Joint service figure at the assumed 30 m target.
        self.assertAlmostEqual(
            rows[0.90]["probability_fix_within_target"],
            0.890002, places=5)
        self.assertAlmostEqual(rows[0.90]["no_fix_hours_per_year"],
                               876.0, places=6)
        self.assertAlmostEqual(
            result["minimum_fix_probability_for_unconditional_"
                   "p80_within_target"], 0.808987, places=5)
        with self.assertRaises(ValueError):
            conditional_accuracy_sensitivity(
                assumed_fix_probabilities=(0.0,))


    def test_stratified_aggregation_pooling_reverses_winner(self):
        result = stratified_aggregation_sensitivity()
        a = result["layers"]["layer_a"]
        b = result["layers"]["layer_b"]
        # A wins every assumed stratum, loses pooled: its sample
        # is mostly the hard stratum, B's mostly the easy one.
        self.assertTrue(result["a_better_in_every_stratum"])
        self.assertTrue(result["a_worse_pooled"])
        self.assertAlmostEqual(a["pooled_success_rate"], 0.635)
        self.assertAlmostEqual(b["pooled_success_rate"], 0.86)
        self.assertAlmostEqual(a["pooled_mean_error_m"], 37.0)
        self.assertAlmostEqual(b["pooled_mean_error_m"], 15.3)
        # Common assumed 50/50 weights restore A.
        self.assertAlmostEqual(
            a["standardised_success_rate"], 0.775)
        self.assertAlmostEqual(
            b["standardised_success_rate"], 0.70)
        self.assertAlmostEqual(
            result["standardised_advantage_a"], 0.075)
        self.assertAlmostEqual(
            result["easy_share_a_needs_to_tie_pooled_b"],
            0.742857, places=6)
        with self.assertRaises(ValueError):
            stratified_aggregation_sensitivity(
                assumed_standard_weights={"easy": 0.9,
                                          "hard": 0.9})

    def test_winners_curse_selection_inflates_best_pilot(self):
        result = winners_curse_selection_sensitivity()
        by_count = result["by_assumed_candidate_count"]
        self.assertAlmostEqual(
            by_count["1"]["expected_best_estimate_m"], 20.0, places=3)
        self.assertAlmostEqual(
            by_count["5"]["expected_best_estimate_m"], 16.511, places=3)
        self.assertAlmostEqual(
            by_count["10"]["expected_best_estimate_m"], 15.384, places=3)
        self.assertAlmostEqual(
            by_count["20"]["expected_best_estimate_m"], 14.398, places=3)
        self.assertAlmostEqual(
            by_count["50"]["expected_best_estimate_m"], 13.253, places=3)
        for row in by_count.values():
            self.assertAlmostEqual(row["expected_replication_m"], 20.0)
        self.assertAlmostEqual(
            result["single_candidate_threshold_probability"],
            0.04779, places=5)
        self.assertAlmostEqual(
            by_count["20"]["prob_at_least_one_below_threshold"],
            0.6245, places=3)
        self.assertAlmostEqual(
            by_count["50"]["prob_at_least_one_below_threshold"],
            0.9136, places=3)
        with self.assertRaises(ValueError):
            winners_curse_selection_sensitivity(
                assumed_estimate_sigma_m=0.0)
        with self.assertRaises(ValueError):
            winners_curse_selection_sensitivity(
                assumed_candidate_counts=(0,))

    def test_regression_to_mean_flagged_sites_improve_alone(self):
        result = regression_to_mean_sensitivity()
        rows = result["by_assumed_within_campaign_sigma_m"]
        # A site observed at the assumed 35 m retests closer to the
        # assumed 20 m mean the noisier the campaign is: the
        # apparent gain needs no intervention at all.
        self.assertAlmostEqual(rows["2.5"]["reliability"], 0.8)
        self.assertAlmostEqual(rows["5.0"]["reliability"], 0.5)
        self.assertAlmostEqual(rows["10.0"]["reliability"], 0.2)
        self.assertAlmostEqual(
            rows["2.5"]["expected_retest_of_flagged_observation_m"],
            32.0)
        self.assertAlmostEqual(
            rows["5.0"]["expected_retest_of_flagged_observation_m"],
            27.5)
        self.assertAlmostEqual(
            rows["10.0"]["expected_retest_of_flagged_observation_m"],
            23.0)
        self.assertAlmostEqual(
            rows["10.0"]["apparent_gain_no_intervention_m"], 12.0)
        # Flagged group at/above the assumed 30 m threshold.
        self.assertAlmostEqual(
            rows["5.0"]["fraction_flagged_at_or_above_threshold"],
            0.078650, places=6)
        self.assertAlmostEqual(
            rows["5.0"]["mean_observed_flagged_m"], 33.1948, places=3)
        self.assertAlmostEqual(
            rows["5.0"]["mean_retest_flagged_m"], 26.5974, places=3)
        self.assertAlmostEqual(
            rows["5.0"]["apparent_mean_gain_no_intervention_m"],
            6.5974, places=3)
        # An assumed true 2 m gain is reported as about 8.60 m.
        self.assertAlmostEqual(
            rows["5.0"]["reported_gain_with_assumed_true_gain_m"],
            8.5974, places=3)
        self.assertAlmostEqual(
            rows["5.0"]["overstatement_factor"], 4.2987, places=3)
        with self.assertRaises(ValueError):
            regression_to_mean_sensitivity(
                assumed_within_campaign_sigmas_m=(0.0,))
        with self.assertRaises(ValueError):
            regression_to_mean_sensitivity(
                assumed_flag_threshold_m=20.0)


    def test_alert_base_rate_rare_faults_cry_wolf(self):
        result = alert_base_rate_sensitivity()
        rows = result["by_assumed_false_alarm_rate"]
        # Assumed 99% sensitivity, assumed 0.1% false-alarm rate:
        # the share of true alerts collapses as assumed fault
        # prevalence falls, with no change in the detector.
        by_prev = rows["0.001"]["by_assumed_fault_prevalence"]
        self.assertAlmostEqual(
            by_prev["0.001"]["positive_predictive_value"],
            0.497738, places=6)
        self.assertAlmostEqual(
            by_prev["0.0001"]["positive_predictive_value"],
            0.090090, places=6)
        self.assertAlmostEqual(
            by_prev["1e-05"]["positive_predictive_value"],
            0.009803, places=6)
        self.assertAlmostEqual(
            by_prev["1e-06"]["false_alerts_per_true_alert"],
            1010.100, places=3)
        # About 86.4 false alerts per receiver-day at one assumed
        # epoch per second; a 1e-5 rate cuts that below one a day.
        self.assertAlmostEqual(
            rows["0.001"]["false_alerts_per_receiver_day"], 86.4)
        self.assertAlmostEqual(
            rows["1e-05"]["false_alerts_per_receiver_day"], 0.864)
        # Half of alerts true needs the false-alarm rate at or
        # below about the prevalence; nine in ten, about 9x lower.
        max_far = result[
            "max_false_alarm_rate_by_assumed_prevalence"]
        self.assertAlmostEqual(
            max_far["1e-05"]["for_half_of_alerts_true"],
            9.9e-06, places=9)
        self.assertAlmostEqual(
            max_far["1e-05"]["for_nine_of_ten_alerts_true"],
            1.1e-06, places=9)
        with self.assertRaises(ValueError):
            alert_base_rate_sensitivity(assumed_sensitivity=0.0)
        with self.assertRaises(ValueError):
            alert_base_rate_sensitivity(
                assumed_fault_prevalences=(0.0,))


    def test_sequential_peeking_stop_when_it_passes(self):
        result = sequential_peeking_sensitivity()
        rows = result["by_assumed_looks"]
        # One look at assumed alpha 5% is 5%; repeated independent
        # looks inflate the false-pass chance far above it.
        self.assertAlmostEqual(
            rows["1"]["false_pass_probability_independent_looks"], 0.05)
        self.assertAlmostEqual(
            rows["5"]["false_pass_probability_independent_looks"],
            0.226219, places=6)
        self.assertAlmostEqual(
            rows["10"]["false_pass_probability_independent_looks"],
            0.401263, places=6)
        self.assertAlmostEqual(
            rows["50"]["false_pass_probability_independent_looks"],
            0.923055, places=6)
        # Holding the family-wise rate by Bonferroni costs sample:
        # about 1.70x at 10 looks, 2.18x at 50 (assumed 80% power).
        self.assertAlmostEqual(
            rows["10"]["bonferroni_per_look_alpha"], 0.005)
        self.assertAlmostEqual(
            rows["10"]["bonferroni_sample_factor"], 1.696125, places=6)
        self.assertAlmostEqual(
            rows["50"]["bonferroni_sample_factor"], 2.175425, places=6)
        with self.assertRaises(ValueError):
            sequential_peeking_sensitivity(assumed_alpha=0.0)
        with self.assertRaises(ValueError):
            sequential_peeking_sensitivity(assumed_looks=(0,))


    def test_empirical_percentile_is_a_small_count(self):
        result = empirical_percentile_uncertainty_sensitivity()
        rows = result["by_assumed_percentile"]
        # Assumed P95 from 20 assumed samples: about a 35.8% chance
        # no sample exceeds the true P95, one expected above it.
        p95 = rows["0.95"]["by_assumed_sample_size"]
        self.assertAlmostEqual(
            p95["20"]["probability_no_sample_above_true_percentile"],
            0.358486, places=6)
        self.assertAlmostEqual(p95["20"]["expected_samples_above"], 1.0)
        self.assertAlmostEqual(
            p95["100"]["relative_sd_of_exceedance_count"],
            0.435890, places=6)
        # Assumed P99 from 100 assumed samples still has about a
        # 36.6% chance the maximum sits below the true P99.
        p99 = rows["0.99"]["by_assumed_sample_size"]
        self.assertAlmostEqual(
            p99["100"]["probability_no_sample_above_true_percentile"],
            0.366032, places=6)
        # Minimum n for the maximum to bound the percentile at
        # assumed 95% confidence: 14 / 59 / 299.
        self.assertEqual(
            rows["0.8"]["min_sample_for_maximum_to_bound_at_confidence"], 14)
        self.assertEqual(
            rows["0.95"]["min_sample_for_maximum_to_bound_at_confidence"], 59)
        self.assertEqual(
            rows["0.99"]["min_sample_for_maximum_to_bound_at_confidence"], 299)
        with self.assertRaises(ValueError):
            empirical_percentile_uncertainty_sensitivity(
                assumed_percentiles=(1.0,))
        with self.assertRaises(ValueError):
            empirical_percentile_uncertainty_sensitivity(
                assumed_sample_sizes=(0,))


    def test_outlier_trimming_deletes_the_tail_it_reports(self):
        result = outlier_trimming_sensitivity()
        rows = result["by_assumed_trim_fraction"]
        # No trimming: reported P80/P95 are the true ones at the
        # assumed sigma of 10 m per axis.
        self.assertAlmostEqual(
            rows["0.0"]["by_reported_percentile"]["0.8"]["reported_value_m"],
            17.941226, places=6)
        self.assertAlmostEqual(
            rows["0.0"]["by_reported_percentile"]["0.95"]["reported_value_m"],
            24.477468, places=6)
        # Trimming the largest assumed 5% makes the reported P95
        # the true P90.25 and the reported P80 the true P76.
        five = rows["0.05"]["by_reported_percentile"]
        self.assertAlmostEqual(five["0.95"]["true_percentile_it_equals"], 0.9025)
        self.assertAlmostEqual(five["0.95"]["reported_value_m"], 21.5773, places=4)
        self.assertAlmostEqual(five["0.8"]["true_percentile_it_equals"], 0.76)
        self.assertAlmostEqual(five["0.8"]["reported_value_m"], 16.8945, places=4)
        # The removed tail carries far more than its sample share
        # of mean squared error: about 20.0% for the top assumed
        # 5%, about 52.2% for the top assumed 20%.
        self.assertAlmostEqual(
            rows["0.05"]["mean_square_share_removed"], 0.199787, places=6)
        self.assertAlmostEqual(
            rows["0.2"]["mean_square_share_removed"], 0.521888, places=6)
        self.assertAlmostEqual(rows["0.05"]["trimmed_mean_m"], 11.7148, places=4)
        with self.assertRaises(ValueError):
            outlier_trimming_sensitivity(assumed_trim_fractions=(1.0,))
        with self.assertRaises(ValueError):
            outlier_trimming_sensitivity(assumed_sigma_m=0.0)


    def test_uncertainty_calibration_nominal_circle_collapses(self):
        result = uncertainty_calibration_sensitivity()
        rows = result["by_assumed_sigma_ratio_true_over_reported"]
        # Calibrated (k=1): actual coverage equals nominal.
        self.assertAlmostEqual(
            rows["1.0"]["by_nominal_coverage"]["0.95"]["actual_coverage"], 0.95)
        self.assertAlmostEqual(
            rows["1.0"]["by_nominal_coverage"]["0.95"]["reported_radius_m"],
            24.477468, places=6)
        # True sigma an assumed 1.5x reported: nominal 95% circle
        # actually covers about 73.6%; at 2x, about 52.7%.
        self.assertAlmostEqual(
            rows["1.5"]["by_nominal_coverage"]["0.95"]["actual_coverage"],
            0.7359, places=4)
        self.assertAlmostEqual(
            rows["2.0"]["by_nominal_coverage"]["0.95"]["actual_coverage"],
            0.5271, places=4)
        self.assertAlmostEqual(
            rows["2.0"]["by_nominal_coverage"]["0.8"]["actual_coverage"],
            0.3313, places=4)
        # Restoring nominal coverage multiplies the radius by k.
        self.assertAlmostEqual(
            rows["1.5"]["by_nominal_coverage"]["0.95"]
            ["radius_needed_for_nominal_m"], 36.7162, places=4)
        # Verifying 95% coverage to +-2 points needs 457
        # independent samples; +-1 point needs 1,825.
        verify = result["independent_samples_to_verify_95pct_coverage"]
        self.assertEqual(verify["0.02"], 457)
        self.assertEqual(verify["0.01"], 1825)
        with self.assertRaises(ValueError):
            uncertainty_calibration_sensitivity(assumed_sigma_ratios=(0.0,))
        with self.assertRaises(ValueError):
            uncertainty_calibration_sensitivity(
                assumed_nominal_coverages=(1.0,))


    def test_anisotropic_ellipse_same_rms_hides_weak_axis(self):
        result = anisotropic_ellipse_sensitivity()
        rows = result["by_assumed_axis_ratio_minor_over_major"]
        # Isotropic (ratio 1): ellipse is the nominal circle.
        self.assertAlmostEqual(
            rows["1.0"]["ellipse95_semi_major_m"], 24.477468, places=5)
        self.assertAlmostEqual(
            rows["1.0"]["circle_radius_containing_95pct_m"],
            24.477468, places=3)
        # Same radial RMS, elongated: circular 95% radius shrinks
        # while the major semi-axis grows past 34 m at ratio 0.1.
        self.assertLess(
            rows["0.1"]["circle_radius_containing_95pct_m"],
            rows["1.0"]["circle_radius_containing_95pct_m"])
        self.assertAlmostEqual(
            rows["0.1"]["circle_radius_containing_95pct_m"],
            13.915, places=2)
        self.assertAlmostEqual(
            rows["0.1"]["ellipse95_semi_major_m"], 34.44, places=2)
        self.assertAlmostEqual(
            rows["0.25"]["ellipse95_semi_major_m"], 33.58, places=2)
        # Radial RMS is held fixed by construction.
        for row in rows.values():
            self.assertAlmostEqual(
                math.hypot(row["sigma_major_m"], row["sigma_minor_m"]),
                result["assumed_radial_rms_m"], places=5)
        with self.assertRaises(ValueError):
            anisotropic_ellipse_sensitivity(assumed_axis_ratios=(0.0,))
        with self.assertRaises(ValueError):
            anisotropic_ellipse_sensitivity(assumed_axis_ratios=(1.5,))


    def test_systematic_bias_averaging_never_washes_out_offset(self):
        result = systematic_bias_sensitivity()
        rows = result["by_assumed_bias_m"]
        # No bias: nominal circle is honest, averaging helps.
        self.assertAlmostEqual(
            rows["0.0"]["true_coverage_of_nominal95_circle"], 0.95, places=3)
        self.assertAlmostEqual(
            rows["0.0"]["rms_of_mean_of_assumed_count_m"], 1.414214, places=5)
        # Assumed 20 m bias: nominal 95% circle covers about 58.5%,
        # the true 95% radius is about 38.26 m, and the mean of 100
        # assumed fixes still sits about 20.05 m RMS from truth.
        self.assertAlmostEqual(
            rows["20.0"]["true_coverage_of_nominal95_circle"], 0.5846, places=3)
        self.assertAlmostEqual(
            rows["20.0"]["radius_containing_95pct_m"], 38.26, places=2)
        self.assertAlmostEqual(
            rows["20.0"]["rms_of_mean_of_assumed_count_m"], 20.05, places=2)
        self.assertAlmostEqual(
            rows["30.0"]["bias_share_of_mean_square_error"], 0.818182, places=5)
        # Coverage falls monotonically as the assumed bias grows.
        coverages = [row["true_coverage_of_nominal95_circle"]
                     for row in rows.values()]
        self.assertEqual(coverages, sorted(coverages, reverse=True))
        with self.assertRaises(ValueError):
            systematic_bias_sensitivity(assumed_biases_m=(-1.0,))
        with self.assertRaises(ValueError):
            systematic_bias_sensitivity(assumed_sigma_m=0.0)


    def test_device_variance_many_fixes_few_handsets_prove_little(self):
        result = device_variance_components_sensitivity()
        rows = result["by_assumed_allocation"]
        # Assumed within 10 m, between 8 m: population sigma ~12.81 m,
        # ICC ~0.390. Same assumed 1,000 fixes, different allocation.
        self.assertAlmostEqual(
            result["population_single_fix_sigma_per_axis_m"], 12.806248, places=5)
        self.assertAlmostEqual(result["intraclass_correlation"], 0.390244, places=5)
        self.assertAlmostEqual(
            rows["1x1000"]["standard_error_of_grand_mean_per_axis_m"], 8.0062, places=3)
        self.assertAlmostEqual(
            rows["10x100"]["standard_error_of_grand_mean_per_axis_m"], 2.5495, places=3)
        self.assertAlmostEqual(
            rows["1000x1"]["standard_error_of_grand_mean_per_axis_m"], 0.4050, places=3)
        # Clustering: 10x100 has design effect ~39.63, so 1,000 fixes
        # count as only about 25 independent ones.
        self.assertAlmostEqual(rows["10x100"]["design_effect"], 39.63, places=2)
        self.assertAlmostEqual(
            rows["10x100"]["effective_independent_fixes"], 25.23, places=2)
        ses = [r["standard_error_of_grand_mean_per_axis_m"] for r in rows.values()]
        self.assertEqual(ses, sorted(ses, reverse=True))
        with self.assertRaises(ValueError):
            device_variance_components_sensitivity(assumed_allocations=((0, 10),))
        with self.assertRaises(ValueError):
            device_variance_components_sensitivity(
                assumed_within_device_sigma_m=0.0)


    def test_confidence_interval_is_not_next_users_error(self):
        result = confidence_vs_prediction_interval_sensitivity()
        rows = result["by_assumed_sample_size"]
        # Assumed sigma 10 m/axis, z~1.96: prediction floor ~19.60 m
        # however large the assumed pilot grows.
        self.assertAlmostEqual(
            result["prediction_half_width_floor_m"], 19.59964, places=4)
        self.assertAlmostEqual(
            rows["n_100"]["confidence_half_width_for_mean_m"], 1.959964, places=5)
        self.assertAlmostEqual(
            rows["n_100"]["prediction_half_width_for_next_fix_m"], 19.697, places=2)
        self.assertAlmostEqual(
            rows["n_100"]["prediction_to_confidence_ratio"], 10.05, places=2)
        # Quoted as an individual bound, the n=100 confidence
        # interval covers only ~15.5% of fixes, ~4.9% at n=1000.
        self.assertAlmostEqual(
            rows["n_100"]["individual_fix_coverage_of_confidence_interval"],
            0.1554, places=3)
        self.assertAlmostEqual(
            rows["n_1000"]["individual_fix_coverage_of_confidence_interval"],
            0.0494, places=3)
        pis = [r["prediction_half_width_for_next_fix_m"] for r in rows.values()]
        self.assertTrue(all(p > 19.59964 for p in pis))
        with self.assertRaises(ValueError):
            confidence_vs_prediction_interval_sensitivity(
                assumed_sample_sizes=(0,))
        with self.assertRaises(ValueError):
            confidence_vs_prediction_interval_sensitivity(assumed_sigma_m=0.0)


    def test_no_significant_difference_is_not_equivalence(self):
        result = equivalence_testing_sensitivity()
        rows = result["by_assumed_fixes_per_layer"]
        # Assumed sigma 10 m/axis, margin 5 m: at an assumed 10 fixes
        # per layer the 90% interval half-width (~7.36 m) exceeds the
        # margin, so equivalence is impossible even at zero observed
        # difference -- yet a true difference equal to the whole
        # margin still tests non-significant ~79.9% of the time.
        self.assertFalse(
            rows["n_10_per_layer"]
            ["equivalence_possible_at_zero_observed_difference"])
        self.assertAlmostEqual(
            rows["n_10_per_layer"]["equivalence_interval_half_width_m"],
            7.356, places=2)
        self.assertAlmostEqual(
            rows["n_10_per_layer"]
            ["power_to_declare_equivalence_at_true_zero"], 0.0)
        self.assertAlmostEqual(
            rows["n_10_per_layer"]
            ["nonsignificant_probability_at_true_difference_equals_margin"],
            0.799, places=2)
        # At an assumed 25 per layer equivalence power at true zero
        # is only ~9.8%, while non-significance at the margin is
        # ~57.6%; at 100 per layer power reaches ~94.1%.
        self.assertAlmostEqual(
            rows["n_25_per_layer"]
            ["power_to_declare_equivalence_at_true_zero"], 0.0978, places=3)
        self.assertAlmostEqual(
            rows["n_25_per_layer"]
            ["nonsignificant_probability_at_true_difference_equals_margin"],
            0.576, places=2)
        self.assertAlmostEqual(
            rows["n_100_per_layer"]
            ["power_to_declare_equivalence_at_true_zero"], 0.941, places=2)
        self.assertEqual(
            result["minimum_fixes_per_layer_for_equivalence_to_be_possible"],
            22)
        self.assertEqual(
            result["fixes_per_layer_for_80_percent_equivalence_power_at_true_zero"],
            69)
        with self.assertRaises(ValueError):
            equivalence_testing_sensitivity(assumed_margin_m=0.0)
        with self.assertRaises(ValueError):
            equivalence_testing_sensitivity(assumed_fixes_per_layer=(0,))


    def test_per_fix_percentile_does_not_bound_fleet_maximum(self):
        result = fleet_maximum_error_sensitivity()
        rows = result["by_assumed_fix_count"]
        # Assumed sigma 10 m/axis: per-fix P80 ~17.94 m and even
        # P99.9 ~37.17 m sit inside the assumed 50 m limit, which
        # one fix crosses with probability ~3.73e-6.
        self.assertAlmostEqual(result["per_fix_p80_m"], 17.941, places=2)
        self.assertAlmostEqual(result["per_fix_p99_9_m"], 37.169, places=2)
        self.assertAlmostEqual(
            result["per_fix_probability_beyond_limit"], 3.7267e-6, places=9)
        # But the median worst fix grows with the assumed fleet:
        # ~38.14 m at 1,000 fixes, ~53.26 m at 1,000,000, where
        # ~3.73 exceedances are expected and at least one occurs
        # ~97.6% of the time.
        self.assertAlmostEqual(
            rows["n_1000_fixes"]["median_of_maximum_radial_error_m"],
            38.143, places=2)
        self.assertAlmostEqual(
            rows["n_1000000_fixes"]["median_of_maximum_radial_error_m"],
            53.258, places=2)
        self.assertAlmostEqual(
            rows["n_1000000_fixes"]["expected_fixes_beyond_limit"],
            3.727, places=2)
        self.assertAlmostEqual(
            rows["n_1000000_fixes"]
            ["probability_at_least_one_beyond_limit"], 0.9759, places=3)
        self.assertAlmostEqual(
            rows["n_100000_fixes"]
            ["probability_at_least_one_beyond_limit"], 0.3111, places=3)
        # Holding the median maximum at the assumed limit over an
        # assumed 1,000,000 fixes needs sigma ~9.39 m; a 1% chance
        # of any exceedance needs ~8.24 m.
        self.assertAlmostEqual(
            result["sigma_for_median_maximum_at_limit_at_1m_fixes_m"],
            9.388, places=2)
        self.assertAlmostEqual(
            result["sigma_for_1_percent_any_exceedance_at_1m_fixes_m"],
            8.239, places=2)
        with self.assertRaises(ValueError):
            fleet_maximum_error_sensitivity(assumed_limit_m=0.0)
        with self.assertRaises(ValueError):
            fleet_maximum_error_sensitivity(assumed_fix_counts=(0,))

    def test_population_coverage_is_not_area_coverage(self):
        result = coverage_weighting_sensitivity()
        rows = result["by_assumed_sparse_coverage"]
        # Assumed dense zone: 10% of area, 80% of population, 99%
        # covered. With the assumed sparse zone half covered, the
        # same service reads 89.2% by population but only 54.9%
        # by area -- a 34.3-point gap -- leaving 108,000 uncovered
        # per million assumed people.
        self.assertAlmostEqual(
            rows["sparse_0.50"]["population_weighted_coverage"],
            0.892, places=3)
        self.assertAlmostEqual(
            rows["sparse_0.50"]["area_weighted_coverage"],
            0.549, places=3)
        self.assertAlmostEqual(
            rows["sparse_0.50"]["gap_percentage_points"], 34.3, places=1)
        self.assertAlmostEqual(
            rows["sparse_0.50"]
            ["uncovered_per_million_assumed_people"], 108_000, places=0)
        # Sparse zone uncovered: 79.2% of people, 9.9% of area.
        self.assertAlmostEqual(
            rows["sparse_0.00"]["population_weighted_coverage"],
            0.792, places=3)
        self.assertAlmostEqual(
            rows["sparse_0.00"]["area_weighted_coverage"], 0.099, places=3)
        # An assumed 95% target demands assumed sparse coverage of
        # 79.0% read by population but about 94.6% read by area.
        self.assertAlmostEqual(
            result["sparse_coverage_needed_for_population_target"],
            0.79, places=3)
        self.assertAlmostEqual(
            result["sparse_coverage_needed_for_area_target"],
            0.9456, places=3)
        with self.assertRaises(ValueError):
            coverage_weighting_sensitivity(
                assumed_dense_area_share=1.0)
        with self.assertRaises(ValueError):
            coverage_weighting_sensitivity(
                assumed_sparse_coverage_values=(1.5,))

    def test_last_coverage_point_costs_more_sites_than_first(self):
        result = coverage_diminishing_returns_sensitivity()
        rows = result["by_assumed_site_footprint_fraction"][
            "footprint_0.10"]
        # Assumed site footprint of 10% of the territory, sited
        # without coordination: coverage after n sites is
        # 1 - 0.9**n, so assumed 50% needs about 6.58 sites, 90%
        # about 21.85 and 99% about 43.71 -- the last nine points
        # cost as many sites as the first ninety.
        self.assertAlmostEqual(
            rows["coverage_0.500"]["assumed_sites_needed"],
            6.579, places=2)
        self.assertAlmostEqual(
            rows["coverage_0.900"]["assumed_sites_needed"],
            21.854, places=2)
        self.assertAlmostEqual(
            rows["coverage_0.990"]["assumed_sites_needed"],
            43.709, places=2)
        self.assertAlmostEqual(
            result["sites_90_to_99_over_sites_0_to_90"], 1.0,
            places=6)
        # Marginal assumed sites per extra percentage point grow
        # as 1 / (1 - coverage): about 0.19 at assumed 50%, about
        # 0.95 at 90% and about 9.49 at 99%, where 99% of each new
        # site's footprint overlaps coverage already present.
        self.assertAlmostEqual(
            rows["coverage_0.500"]
            ["marginal_assumed_sites_per_percentage_point"],
            0.190, places=2)
        self.assertAlmostEqual(
            rows["coverage_0.990"]
            ["marginal_assumed_sites_per_percentage_point"],
            9.491, places=2)
        self.assertAlmostEqual(
            rows["coverage_0.990"]
            ["overlap_share_of_new_site_footprint"], 0.99, places=6)
        with self.assertRaises(ValueError):
            coverage_diminishing_returns_sensitivity(
                assumed_site_footprint_fractions=(1.0,))
        with self.assertRaises(ValueError):
            coverage_diminishing_returns_sensitivity(
                assumed_target_coverages=(1.0,))

    def test_signal_coverage_is_not_fix_coverage(self):
        result = signal_coverage_vs_fix_coverage_sensitivity()
        rows = result["by_assumed_mean_transmitters_in_range"]
        # Assumed Poisson count in range: assumed mean 3 puts at
        # least one transmitter in range about 95.0% of places but
        # at least four only about 35.3%; assumed mean 5 reads
        # about 99.3% for one signal and about 73.5% for four.
        self.assertAlmostEqual(
            rows["mean_3.0"]["at_least_1"], 0.9502, places=3)
        self.assertAlmostEqual(
            rows["mean_3.0"]["at_least_4"], 0.3528, places=3)
        self.assertAlmostEqual(
            rows["mean_5.0"]["at_least_1"], 0.9933, places=3)
        self.assertAlmostEqual(
            rows["mean_5.0"]["at_least_4"], 0.7350, places=3)
        # An assumed 95% chance needs assumed mean about 3.00 for
        # one transmitter but about 7.75 for four -- about 2.59x
        # the density for the same headline percentage.
        needed = result["assumed_mean_needed_by_minimum_count"]
        self.assertAlmostEqual(
            needed["at_least_1"]["target_0.95"], 2.996, places=2)
        self.assertAlmostEqual(
            needed["at_least_4"]["target_0.95"], 7.754, places=2)
        self.assertAlmostEqual(
            result[
                "mean_ratio_at_least_4_over_at_least_1_at_0.95"],
            2.588, places=2)
        with self.assertRaises(ValueError):
            signal_coverage_vs_fix_coverage_sensitivity(
                assumed_mean_transmitters_in_range=(0.0,))
        with self.assertRaises(ValueError):
            signal_coverage_vs_fix_coverage_sensitivity(
                assumed_minimum_counts=(0,))

    def test_series_chain_availability_is_a_product(self):
        result = series_chain_availability_sensitivity()
        rows = result["by_assumed_per_link_availability"]
        # Five assumed links at an assumed 99.9% each deliver
        # about 99.50% end to end (about 43.7 h/year down), not
        # 99.9%; five at an assumed 99% deliver about 95.10%.
        five = rows["per_link_0.9990"]["links_5"]
        self.assertAlmostEqual(five["end_to_end"], 0.9950, places=3)
        self.assertAlmostEqual(
            five["downtime_hours_per_year"], 43.71, places=1)
        self.assertAlmostEqual(
            rows["per_link_0.9900"]["links_5"]["end_to_end"],
            0.9510, places=3)
        self.assertAlmostEqual(
            rows["per_link_0.9990"]["links_10"]["end_to_end"],
            0.9900, places=3)
        # An assumed 99.9% end-to-end target over five equal
        # assumed links forces each link to about 99.980%
        # (about 1.75 h/year of downtime budget per link).
        required = result["required_per_link_by_assumed_target"]
        self.assertAlmostEqual(
            required["target_0.999"]["links_5"]
            ["required_per_link"], 0.99980, places=4)
        self.assertAlmostEqual(
            required["target_0.999"]["links_5"]
            ["downtime_hours_per_link_year"], 1.753, places=2)
        # One assumed 99% weak link caps four assumed 99.99%
        # links at about 98.96%; duplicating the weak link in
        # parallel lifts the chain to about 99.95%.
        weak = result["weak_link_chain"]
        self.assertAlmostEqual(weak["end_to_end"], 0.9896, places=3)
        self.assertAlmostEqual(
            weak["cap_if_strong_links_were_perfect"], 0.99, places=6)
        self.assertAlmostEqual(
            weak["end_to_end_with_weak_link_duplicated"],
            0.9995, places=3)
        with self.assertRaises(ValueError):
            series_chain_availability_sensitivity(
                assumed_per_link_availabilities=(1.0,))
        with self.assertRaises(ValueError):
            series_chain_availability_sensitivity(
                assumed_link_counts=(0,))

    def test_common_cause_caps_parallel_redundancy(self):
        result = common_cause_redundancy_sensitivity()
        rows = result["by_assumed_unavailability_and_beta"]
        q99 = rows["per_link_unavailability_0.010"]
        # Two assumed 99% links read 99.99% only at assumed
        # beta zero (about 0.876 h/year down); at an assumed
        # beta of 0.1 they read about 99.891% (about 9.548
        # h/year), and a third copy gains under 1 h/year.
        self.assertAlmostEqual(
            q99["beta_0.00"]["copies_2"]["availability"],
            0.9999, places=4)
        self.assertAlmostEqual(
            q99["beta_0.10"]["copies_2"]["availability"],
            0.99891, places=4)
        self.assertAlmostEqual(
            q99["beta_0.10"]["copies_2"]
            ["downtime_hours_per_year"], 9.548, places=2)
        gain = (q99["beta_0.10"]["copies_2"]
                ["downtime_hours_per_year"]
                - q99["beta_0.10"]["copies_3"]
                ["downtime_hours_per_year"])
        self.assertLess(gain, 1.0)
        # At an assumed beta of 0.5 the pair is back near one
        # link: about 99.495%, about 44.238 h/year.
        self.assertAlmostEqual(
            q99["beta_0.50"]["copies_2"]["availability"],
            0.99495, places=4)
        # Meeting an assumed 99.9% target with two assumed 99%
        # links needs beta at or below about 0.0909; an assumed
        # 99.99% target is unreachable at any beta above zero.
        max_beta = result["max_common_cause_fraction_two_copies"]
        self.assertAlmostEqual(
            max_beta["per_link_unavailability_0.010"]
            ["target_unavailability_0.0010"], 0.090909, places=4)
        self.assertAlmostEqual(
            max_beta["per_link_unavailability_0.010"]
            ["target_unavailability_0.0001"], 0.0, places=6)
        with self.assertRaises(ValueError):
            common_cause_redundancy_sensitivity(
                assumed_common_cause_fractions=(1.5,))
        with self.assertRaises(ValueError):
            common_cause_redundancy_sensitivity(
                assumed_redundant_counts=(1,))

    def test_failover_gap_and_untested_standby_spend_the_budget(self):
        result = failover_gap_sensitivity()
        gaps = result["switchover_gap_by_assumed_primary_mtbf"]
        # Assumed 1,000 h MTBF: about 8.76 failures a year, so
        # an assumed 60 s gap costs about 0.146 h/year and an
        # assumed one-hour gap about 8.76 h/year -- the whole
        # assumed 99.9% budget before anything else is counted.
        mtbf1000 = gaps["primary_mtbf_1000h"]
        self.assertAlmostEqual(
            mtbf1000["expected_failures_per_year"], 8.76, places=2)
        self.assertAlmostEqual(
            mtbf1000["gap_downtime_hours_per_year"]["gap_60s"],
            0.146, places=3)
        self.assertAlmostEqual(
            mtbf1000["gap_downtime_hours_per_year"]["gap_3600s"],
            8.76, places=2)
        # Gap alone fits an assumed 99.99% target only up to an
        # assumed 360 s at that MTBF; at assumed 100 h MTBF an
        # assumed 99.9% target allows only 360 s.
        self.assertAlmostEqual(
            mtbf1000["max_gap_seconds_for_target"]
            ["target_unavailability_0.0001"], 360.0, places=1)
        self.assertAlmostEqual(
            gaps["primary_mtbf_100h"]["max_gap_seconds_for_target"]
            ["target_unavailability_0.0010"], 360.0, places=1)
        # Assumed dormant MTBF of 10,000 h: proof-tested yearly
        # the standby is dead on demand about a third of the
        # time, monthly about 3.5%, weekly under 1%.
        dormant = result[
            "standby_dead_on_demand_by_assumed_proof_test"]
        standby = dormant["dormant_mtbf_10000h"]
        self.assertAlmostEqual(
            standby["proof_test_8760h"]
            ["probability_dead_on_demand"], 0.3338, places=3)
        self.assertAlmostEqual(
            standby["proof_test_720h"]
            ["probability_dead_on_demand"], 0.0352, places=3)
        self.assertLess(
            standby["proof_test_168h"]
            ["probability_dead_on_demand"], 0.01)
        with self.assertRaises(ValueError):
            failover_gap_sensitivity(
                assumed_switchover_gaps_seconds=(-1.0,))
        with self.assertRaises(ValueError):
            failover_gap_sensitivity(
                assumed_proof_test_intervals_hours=(0.0,))

    def test_spare_stockout_caps_repair_time(self):
        result = spare_stockout_sensitivity()
        rows = result[
            "stockout_by_assumed_rate_lead_time_and_spares"]
        # Assumed 10 failures/year, assumed 90-day lead time:
        # mu about 2.47, 3 assumed spares still stock out about
        # 23.5% of cycles; 7 needed for assumed 1% target.
        mid = rows["failures_10_per_year"]["lead_90d"]
        self.assertAlmostEqual(
            mid["expected_demand_in_lead_time"], 2.4658, places=3)
        self.assertAlmostEqual(
            mid["stockout_probability_by_spares"]["spares_3"],
            0.2351, places=3)
        self.assertEqual(mid["spares_needed_for_target"], 7)
        # Assumed 50/year, 90 days: mu about 12.33, 5 spares
        # stock out about 98.3%; 21 needed for 1%.
        high = rows["failures_50_per_year"]["lead_90d"]
        self.assertAlmostEqual(
            high["stockout_probability_by_spares"]["spares_5"],
            0.9835, places=3)
        self.assertEqual(high["spares_needed_for_target"], 21)
        # Short lead time rescues a thin shelf: assumed 2/year,
        # 7 days, 1 spare stocks out well under 1%.
        low = rows["failures_2_per_year"]["lead_7d"]
        self.assertLess(
            low["stockout_probability_by_spares"]["spares_1"], 0.01)
        with self.assertRaises(ValueError):
            spare_stockout_sensitivity(
                assumed_lead_times_days=(0.0,))
        with self.assertRaises(ValueError):
            spare_stockout_sensitivity(
                assumed_spares_on_shelf=(-1,))

    def test_repair_crew_queue_wait_explodes_near_full_use(self):
        result = repair_crew_queue_sensitivity()
        rows = result["queue_by_assumed_rate_repair_and_crews"]
        # Assumed 50 failures/year, assumed 7-day mean repair:
        # one assumed crew at utilisation about 0.959 waits
        # about 163 days on average before repair starts;
        # 2 assumed crews about 2.09 days, 3 about 0.28 days.
        mid = rows["failures_50_per_year"]["repair_7d"]["by_crews"]
        self.assertAlmostEqual(
            mid["crews_1"]["utilisation"], 0.9589, places=3)
        self.assertAlmostEqual(
            mid["crews_1"]["mean_queue_wait_days"], 163.33,
            delta=1.0)
        self.assertAlmostEqual(
            mid["crews_2"]["mean_queue_wait_days"], 2.089,
            places=2)
        self.assertAlmostEqual(
            mid["crews_3"]["mean_queue_wait_days"], 0.281,
            places=2)
        # Assumed 100/year, 7 days: 2 crews again near full
        # use (about 80 days mean wait); 5 crews about
        # 0.12 days. At/above full use there is no steady
        # state: wait is None, not a large finite number.
        high = rows["failures_100_per_year"]["repair_7d"]["by_crews"]
        self.assertAlmostEqual(
            high["crews_2"]["mean_queue_wait_days"], 79.95,
            delta=1.0)
        self.assertAlmostEqual(
            high["crews_5"]["mean_queue_wait_days"], 0.116,
            places=2)
        self.assertIsNone(high["crews_1"]["mean_queue_wait_days"])
        with self.assertRaises(ValueError):
            repair_crew_queue_sensitivity(assumed_crews=(0,))
        with self.assertRaises(ValueError):
            repair_crew_queue_sensitivity(
                assumed_mean_repair_days=(0.0,))


    def test_depot_travel_time_falls_only_with_sqrt_depots(self):
        result = depot_travel_time_sensitivity()
        rows = result["travel_by_assumed_area_and_depots"]
        # Assumed 1,000,000 km2, circuity 1.3, 50 km/h:
        # 1 assumed depot means about 382.6 km / 9.95 h mean
        # travel, 707.1 km / 18.38 h worst; 9 depots about
        # 3.32 h mean, 25 about 1.99 h.
        big = rows["area_1000000_km2"]["by_depots"]
        self.assertAlmostEqual(
            big["depots_1"]["mean_distance_km"], 382.6, delta=0.1)
        self.assertAlmostEqual(
            big["depots_1"]["worst_distance_km"], 707.1, delta=0.1)
        self.assertAlmostEqual(
            big["depots_1"]["mean_travel_h"], 9.95, delta=0.01)
        self.assertAlmostEqual(
            big["depots_1"]["worst_travel_h"], 18.38, delta=0.01)
        self.assertAlmostEqual(
            big["depots_9"]["mean_travel_h"], 3.32, delta=0.01)
        self.assertAlmostEqual(
            big["depots_25"]["mean_travel_h"], 1.99, delta=0.01)
        # Halving mean travel takes four times the depots:
        # assumed targets 4 h / 2 h / 1 h need 7 / 25 / 99.
        needed = rows["area_1000000_km2"][
            "depots_needed_for_mean_travel_target"]
        self.assertEqual(needed["mean_travel_4h"], 7)
        self.assertEqual(needed["mean_travel_2h"], 25)
        self.assertEqual(needed["mean_travel_1h"], 99)
        # Smaller assumed area, same premises: 1 depot still
        # means about 3.15 h mean travel.
        small = rows["area_100000_km2"]["by_depots"]
        self.assertAlmostEqual(
            small["depots_1"]["mean_travel_h"], 3.15, delta=0.01)
        with self.assertRaises(ValueError):
            depot_travel_time_sensitivity(assumed_depot_counts=(0,))
        with self.assertRaises(ValueError):
            depot_travel_time_sensitivity(assumed_road_circuity=0.5)


    def test_first_time_fix_revisits_can_unstable_the_queue(self):
        result = first_time_fix_sensitivity()
        rows = result["revisits_by_assumed_first_time_fix_rate"]
        # Assumed p=0.70: about 1.43 expected visits, 30%
        # revisited, 9% at least three visits, assumed 4 h
        # travel per visit becomes about 5.71 h per fault.
        mid = rows["first_time_fix_0.70"]
        self.assertAlmostEqual(
            mid["expected_visits_per_fault"], 1.4286, places=3)
        self.assertAlmostEqual(
            mid["extra_work_fraction"], 0.4286, places=3)
        self.assertAlmostEqual(
            mid["probability_at_least_second_visit"], 0.30,
            places=6)
        self.assertAlmostEqual(
            mid["probability_at_least_third_visit"], 0.09,
            places=6)
        self.assertAlmostEqual(
            mid["expected_travel_h_per_fault"], 5.714, places=2)
        # Assumed base utilisation 0.80 at p=0.70 becomes
        # about 1.14: no steady state. At p=0.85 it is
        # already about 0.94, and holding an assumed 0.80
        # effective target from 0.80 base needs p >= 1.
        high = mid["by_base_utilisation"]["base_utilisation_0.80"]
        self.assertAlmostEqual(
            high["effective_utilisation"], 1.1429, places=3)
        self.assertFalse(high["queue_has_steady_state"])
        self.assertAlmostEqual(
            high["min_first_time_fix_for_target"], 1.0, places=6)
        better = rows["first_time_fix_0.85"][
            "by_base_utilisation"]["base_utilisation_0.80"]
        self.assertAlmostEqual(
            better["effective_utilisation"], 0.9412, places=3)
        self.assertTrue(better["queue_has_steady_state"])
        # Assumed p=0.50 doubles the work and the travel.
        low = rows["first_time_fix_0.50"]
        self.assertAlmostEqual(
            low["expected_visits_per_fault"], 2.0, places=6)
        self.assertAlmostEqual(
            low["expected_travel_h_per_fault"], 8.0, places=6)
        with self.assertRaises(ValueError):
            first_time_fix_sensitivity(
                assumed_first_time_fix_rates=(0.0,))
        with self.assertRaises(ValueError):
            first_time_fix_sensitivity(
                assumed_base_utilisations=(1.0,))

    def test_repair_variability_same_mean_longer_queue(self):
        result = repair_time_variability_sensitivity()
        rows = result["queue_wait_by_assumed_service_cv"]
        for cv, wait in (("0.0", 14.0), ("1.0", 28.0),
                         ("2.0", 70.0), ("3.0", 140.0)):
            self.assertAlmostEqual(
                rows[f"service_cv_{cv}"]["by_utilisation"][
                    "utilisation_0.80"]["mean_queue_wait_days"],
                wait, places=6)
        self.assertAlmostEqual(
            rows["service_cv_1.0"][
                "variability_factor_vs_exponential"], 1.0, places=6)
        self.assertAlmostEqual(
            rows["service_cv_2.0"][
                "variability_factor_vs_exponential"], 2.5, places=6)
        for cv, cap in (("0.0", 0.6667), ("1.0", 0.50),
                        ("2.0", 0.2857), ("3.0", 0.1667)):
            self.assertAlmostEqual(
                rows[f"service_cv_{cv}"][
                    "max_utilisation_for_wait_target"], cap, places=3)
        self.assertAlmostEqual(
            rows["service_cv_1.0"]["by_utilisation"][
                "utilisation_0.50"]["mean_queue_wait_days"],
            7.0, places=6)
        with self.assertRaises(ValueError):
            repair_time_variability_sensitivity(
                assumed_service_cv=(-1.0,))
        with self.assertRaises(ValueError):
            repair_time_variability_sensitivity(
                assumed_utilisations=(1.0,))

    def test_inspection_delay_latent_fault_waits(self):
        result = inspection_detection_delay_sensitivity()
        rows = result["detection_delay_by_assumed_probability"]
        # Assumed monthly inspection: mean detection delay is
        # 15.00 days even with perfect detection, about 18.33
        # at assumed q=0.9 and 45.00 at assumed q=0.5 -- more
        # than the assumed 7-day mean repair itself.
        for q, delay in (("1.00", 15.0), ("0.90", 18.3333),
                         ("0.50", 45.0)):
            self.assertAlmostEqual(
                rows[f"detection_probability_{q}"]["by_interval"][
                    "interval_30_days"]["mean_detection_delay_days"],
                delay, places=3)
        # Assumed MTBF 365 days + assumed 7-day repair:
        # availability about 97.99% daily/perfect, about
        # 94.32% monthly/perfect, about 87.53% monthly at
        # assumed q=0.5 and about 71.99% quarterly at q=0.5.
        self.assertAlmostEqual(
            rows["detection_probability_1.00"]["by_interval"][
                "interval_1_days"]["availability"], 0.9799, places=3)
        self.assertAlmostEqual(
            rows["detection_probability_1.00"]["by_interval"][
                "interval_30_days"]["availability"], 0.9432, places=3)
        self.assertAlmostEqual(
            rows["detection_probability_0.50"]["by_interval"][
                "interval_30_days"]["availability"], 0.8753, places=3)
        self.assertAlmostEqual(
            rows["detection_probability_0.50"]["by_interval"][
                "interval_90_days"]["mean_detection_delay_days"],
            135.0, places=6)
        # Assumed 1-day mean-detection target caps the
        # interval at 2.00 / about 1.64 / about 0.67 days.
        for q, cap in (("1.00", 2.0), ("0.90", 1.6364),
                       ("0.50", 0.6667)):
            self.assertAlmostEqual(
                rows[f"detection_probability_{q}"][
                    "max_interval_for_detection_target_days"],
                cap, places=3)
        with self.assertRaises(ValueError):
            inspection_detection_delay_sensitivity(
                assumed_detection_probabilities=(0.0,))
        with self.assertRaises(ValueError):
            inspection_detection_delay_sensitivity(
                assumed_inspection_intervals_days=(0.0,))

    def test_preventive_replacement_only_pays_under_wearout(self):
        result = preventive_replacement_sensitivity()
        rows = result["preventive_replacement_by_assumed_shape"]
        # Assumed memoryless shape 1: replacement every
        # assumed 90 days barely moves failures (about
        # 0.97/year vs about 0.98/year with none) while
        # adding about 3.48 planned replacements/year and
        # cutting availability from about 98.12% to 97.18%.
        memoryless = rows["weibull_shape_1"]
        self.assertAlmostEqual(
            memoryless["no_preventive_availability"], 0.9812,
            places=3)
        self.assertAlmostEqual(
            memoryless["by_replacement_age"]["age_90_days"][
                "availability"], 0.9718, places=3)
        self.assertAlmostEqual(
            memoryless["by_replacement_age"]["age_90_days"][
                "failures_per_year"], 0.972, places=2)
        self.assertAlmostEqual(
            memoryless["by_replacement_age"]["age_90_days"][
                "planned_replacements_per_year"], 3.475, places=2)
        # Assumed shape 0.5 is worse still; assumed shape 3
        # (strong wear-out) at assumed 180 days cuts failures
        # from about 1.10/year to about 0.23/year and raises
        # availability to about 99.05%, while assumed 90 days
        # is already too often.
        self.assertLess(
            rows["weibull_shape_0.5"]["by_replacement_age"][
                "age_90_days"]["availability"],
            rows["weibull_shape_0.5"][
                "no_preventive_availability"])
        wearout = rows["weibull_shape_3"]
        self.assertAlmostEqual(
            wearout["by_replacement_age"]["age_180_days"][
                "availability"], 0.9905, places=3)
        self.assertAlmostEqual(
            wearout["by_replacement_age"]["age_180_days"][
                "failures_per_year"], 0.234, places=2)
        self.assertLess(
            wearout["by_replacement_age"]["age_90_days"][
                "availability"],
            wearout["by_replacement_age"]["age_180_days"][
                "availability"])
        with self.assertRaises(ValueError):
            preventive_replacement_sensitivity(
                assumed_weibull_shapes=(0.0,))
        with self.assertRaises(ValueError):
            preventive_replacement_sensitivity(
                assumed_replacement_ages_days=(0.0,))

    def test_spare_pooling_saving_vanishes_with_correlation(self):
        result = spare_pooling_sensitivity()
        rows = result["spare_pooling_by_assumed_site_count"]
        # Assumed mean lead-time demand 4/site, assumed
        # z ~ 1.645: about 3.29 units/site held separately,
        # about 29.61 for assumed 9 sites.
        nine = rows["sites_9"]
        self.assertAlmostEqual(
            nine["separate_safety_stock_units"], 29.61, places=2)
        # Independent demand: pooling 9 sites cuts safety
        # stock to about 9.87 units (ratio 1/3); 25 sites
        # keep a ratio of 0.2.
        independent = nine["by_assumed_correlation"][
            "correlation_0"]
        self.assertAlmostEqual(
            independent["pooled_safety_stock_units"], 9.87,
            places=2)
        self.assertAlmostEqual(
            independent["ratio_vs_separate"], 1.0 / 3.0, places=6)
        self.assertAlmostEqual(
            rows["sites_25"]["by_assumed_correlation"][
                "correlation_0"]["ratio_vs_separate"], 0.2,
            places=6)
        # Assumed correlation 0.5 leaves only about a 25.5%
        # saving at 9 sites; correlation 1 saves exactly zero.
        self.assertAlmostEqual(
            nine["by_assumed_correlation"]["correlation_0.5"][
                "saving_fraction"], 0.2546, places=3)
        self.assertAlmostEqual(
            nine["by_assumed_correlation"]["correlation_1"][
                "saving_fraction"], 0.0, places=9)
        # A pooled lead time 4x the local one leaves ratio
        # sqrt(4/9) = 2/3 at 9 sites; break-even is m = n.
        self.assertAlmostEqual(
            nine["ratio_if_lead_time_x4_independent"], 2.0 / 3.0,
            places=6)
        self.assertEqual(nine["lead_time_multiplier_break_even"], 9)
        with self.assertRaises(ValueError):
            spare_pooling_sensitivity(
                assumed_demand_correlations=(1.5,))
        with self.assertRaises(ValueError):
            spare_pooling_sensitivity(assumed_site_counts=(0,))

    def test_spare_obsolescence_mean_stock_is_a_coin_flip(self):
        result = spare_obsolescence_sensitivity()
        rows = result["spare_obsolescence_by_assumed_horizon"]
        # Assumed demand 1/year, assumed stock 10: ample for
        # an assumed 5 years, a coin flip at 10, nearly
        # certain to run out by 20.
        self.assertAlmostEqual(
            rows["horizon_5_years"]["sufficiency_at_assumed_stock"],
            0.9863, places=3)
        self.assertAlmostEqual(
            rows["horizon_10_years"]["runout_at_assumed_stock"],
            0.4170, places=3)
        self.assertAlmostEqual(
            rows["horizon_20_years"]["runout_at_assumed_stock"],
            0.9892, places=3)
        # Assumed 95% sufficiency needs 15/28/39 units for
        # assumed 10/20/30 years, well above the mean.
        self.assertEqual(
            rows["horizon_10_years"][
                "stock_for_assumed_target_units"], 15)
        self.assertEqual(
            rows["horizon_20_years"][
                "stock_for_assumed_target_units"], 28)
        self.assertEqual(
            rows["horizon_30_years"][
                "stock_for_assumed_target_units"], 39)
        # Shelf ageing: assumed mean shelf life 7 years, one
        # spare stored 7 years works about 36.8% of the time;
        # 3 same-age spares give at least one usable about
        # 74.7% at 7 years and about 35.4% at 14.
        shelf = result["spare_shelf_ageing_by_assumed_storage"]
        self.assertAlmostEqual(
            shelf["stored_7_years"][
                "one_spare_usable_probability"], 0.3679, places=3)
        self.assertAlmostEqual(
            shelf["stored_7_years"][
                "at_least_one_usable_probability"], 0.7474, places=3)
        self.assertAlmostEqual(
            shelf["stored_14_years"][
                "at_least_one_usable_probability"], 0.3535, places=3)
        with self.assertRaises(ValueError):
            spare_obsolescence_sensitivity(
                assumed_sufficiency_target=1.0)
        with self.assertRaises(ValueError):
            spare_obsolescence_sensitivity(
                assumed_mean_shelf_life_years=0.0)

    def test_integer_spare_stock_rounding_moves_service(self):
        result = integer_spare_stock_sensitivity()
        rows = result["integer_stock_by_assumed_mean_demand"]
        # Assumed mu 0.2: continuous stock about 0.94 units;
        # ceiling 1 delivers about 98.2% service, floor 0 only
        # about 81.9% -- no whole stock gives nominal 95%.
        small = rows["mean_lead_demand_0.2"]["per_site"]
        self.assertAlmostEqual(
            small["continuous_stock_units"], 0.9357, places=3)
        self.assertEqual(small["ceiling_stock_units"], 1)
        self.assertAlmostEqual(
            small["service_at_ceiling"], 0.9825, places=3)
        self.assertAlmostEqual(
            small["service_at_floor"], 0.8187, places=3)
        # Assumed mu 1, 25 assumed sites: separate ceilings
        # total 75 units vs about 66.1 continuous (+13.4%);
        # pooled ceiling is 34 vs about 33.2 (+2.3%).
        mid = rows["mean_lead_demand_1"][
            "by_assumed_site_count"]["sites_25"]
        self.assertEqual(mid["separate_ceiling_total_units"], 75)
        self.assertAlmostEqual(
            mid["separate_continuous_total_units"], 66.125,
            places=3)
        self.assertEqual(
            mid["pooled"]["ceiling_stock_units"], 34)
        self.assertAlmostEqual(
            mid["pooled"]["ceiling_overhead_fraction"], 0.0233,
            places=3)
        self.assertAlmostEqual(
            mid["pooled"]["service_at_ceiling"], 0.9662,
            places=3)
        # Granularity is not monotonic: pooling 9 assumed
        # sites at assumed mu 0.2 lands near 4.01 continuous
        # units, so ceiling 5 costs about 24.8% overhead.
        pooled_small = rows["mean_lead_demand_0.2"][
            "by_assumed_site_count"]["sites_9"]["pooled"]
        self.assertAlmostEqual(
            pooled_small["ceiling_overhead_fraction"], 0.2478,
            places=3)
        with self.assertRaises(ValueError):
            integer_spare_stock_sensitivity(assumed_z=0.0)
        with self.assertRaises(ValueError):
            integer_spare_stock_sensitivity(
                assumed_mean_lead_demand_per_site=(0.0,))


    def test_lead_time_variability_owns_the_variance(self):
        result = lead_time_variability_sensitivity()
        rows = result["lead_time_variability_by_assumed_demand"]
        # Assumed mu 12: lead-time share of variance is about
        # 42.9%/75.0%/92.3% at assumed CV 0.25/0.5/1.0, and
        # safety stock must grow about 1.32x/2.00x/3.61x.
        big = rows["mean_lead_demand_12"]
        self.assertEqual(big["fixed_lead_stock_units"], 18)
        by_cv = big["by_assumed_lead_time_cv"]
        self.assertAlmostEqual(
            by_cv["lead_cv_0.5"]["lead_time_variance_share"],
            0.75, places=3)
        self.assertAlmostEqual(
            by_cv["lead_cv_1"]["lead_time_variance_share"],
            0.9231, places=3)
        self.assertAlmostEqual(
            by_cv["lead_cv_1"]
            ["safety_stock_factor_vs_fixed_lead"],
            3.606, places=3)
        # Fixed-lead stock of 18 then delivers only about
        # 91.3%/83.8%/78.2% against assumed 95% target; exact
        # negative-binomial stock is 20/25/37 units, above the
        # variance-corrected normal ceiling of 33 at CV 1.
        self.assertAlmostEqual(
            by_cv["lead_cv_0.25"]["service_at_fixed_lead_stock"],
            0.9127, places=3)
        self.assertAlmostEqual(
            by_cv["lead_cv_1"]["service_at_fixed_lead_stock"],
            0.7815, places=3)
        self.assertEqual(
            by_cv["lead_cv_0.5"]["exact_stock_for_target"], 25)
        self.assertEqual(
            by_cv["lead_cv_1"]["exact_stock_for_target"], 37)
        self.assertAlmostEqual(
            by_cv["lead_cv_1"]["service_at_continuous_ceiling"],
            0.9342, places=3)
        # Crossover: lead term passes demand term at mu 1/CV^2.
        self.assertAlmostEqual(
            big["variance_crossover_mean_demand"]["lead_cv_0.5"],
            4.0, places=6)
        with self.assertRaises(ValueError):
            lead_time_variability_sensitivity(
                assumed_lead_time_cvs=(-0.1,))
        with self.assertRaises(ValueError):
            lead_time_variability_sensitivity(
                assumed_service_target=1.0)


    def test_rotable_pipeline_stock_follows_turnaround(self):
        result = rotable_repair_pipeline_sensitivity()
        rows = result["rotable_pipeline_by_assumed_failure_rate"]
        fleet = rows["failures_per_year_50"]
        by_days = fleet["by_assumed_turnaround"]
        # Assumed 50 failures/year: assumed turnaround of
        # 30/90/180 days means about 4.11/12.33/24.66 units in
        # the pipeline and 8/18/33 spares for assumed 95%
        # no-backorder service (9/21/37 for 99%).
        self.assertEqual(fleet["reference_stock_units"], 8)
        self.assertAlmostEqual(
            by_days["turnaround_days_90"]
            ["mean_units_in_pipeline"], 12.3288, places=3)
        self.assertEqual(
            by_days["turnaround_days_30"]["stock_for_target"], 8)
        self.assertEqual(
            by_days["turnaround_days_90"]["stock_for_target"], 18)
        self.assertEqual(
            by_days["turnaround_days_180"]["stock_for_target"], 33)
        self.assertEqual(
            by_days["turnaround_days_90"]
            ["stock_for_99_percent"], 21)
        # Stock frozen at 8: service collapses to about 56.2%
        # at assumed 60 days (interpolated via a direct call)
        # and about 13.5% at assumed 90 days, with about 4.47
        # expected backorders against about 0.04 at design.
        self.assertAlmostEqual(
            by_days["turnaround_days_90"]
            ["service_at_reference_stock"], 0.1346, places=3)
        self.assertAlmostEqual(
            by_days["turnaround_days_90"]
            ["expected_backorders_at_reference_stock"],
            4.4678, places=3)
        self.assertAlmostEqual(
            by_days["turnaround_days_30"]
            ["expected_backorders_at_reference_stock"],
            0.0396, places=3)
        slipped = rotable_repair_pipeline_sensitivity(
            assumed_turnaround_days=(60.0, 45.0))
        slipped_days = slipped[
            "rotable_pipeline_by_assumed_failure_rate"][
            "failures_per_year_50"]["by_assumed_turnaround"]
        self.assertAlmostEqual(
            slipped_days["turnaround_days_60"]
            ["service_at_reference_stock"], 0.5620, places=3)
        # Halving assumed turnaround 90 -> 45 days frees 8 of
        # the 18 spares; the 8-unit stock holds assumed 95%
        # only up to about 34.3 days mean turnaround.
        self.assertEqual(
            slipped_days["turnaround_days_45"]
            ["stock_for_target"], 10)
        self.assertAlmostEqual(
            fleet["max_turnaround_days_for_reference_stock"],
            34.28, places=1)
        with self.assertRaises(ValueError):
            rotable_repair_pipeline_sensitivity(
                assumed_turnaround_days=(0.0,))
        with self.assertRaises(ValueError):
            rotable_repair_pipeline_sensitivity(
                assumed_service_target=1.0)

    def test_repair_condemnation_swaps_loops(self):
        result = repair_condemnation_sensitivity()
        block = result["repair_condemnation"]
        by_p = block["by_assumed_condemnation_fraction"]
        # Stock sized for assumed p of 0.05 is 9 units; it holds
        # the assumed 95% target only up to assumed p ~0.064.
        self.assertEqual(block["reference_stock_units"], 9)
        self.assertAlmostEqual(
            block["max_condemnation_fraction_for_reference_stock"],
            0.064, places=3)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["mean_units_in_pipeline"], 8.219, places=3)
        self.assertEqual(
            by_p["condemnation_fraction_0"]["stock_for_target"], 8)
        self.assertEqual(
            by_p["condemnation_fraction_0.2"]["stock_for_target"],
            13)
        self.assertEqual(
            by_p["condemnation_fraction_0.4"]["stock_for_target"],
            18)
        # Frozen 9-unit stock: service falls to about 68.9% at
        # assumed p of 0.20 and about 21.5% at 0.40.
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["service_at_reference_stock"], 0.689, places=3)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.4"]
            ["service_at_reference_stock"], 0.215, places=3)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.4"]
            ["expected_backorders_at_reference_stock"],
            3.602, places=3)
        # Permanent purchase stream and cost ownership.
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]["new_units_per_year"],
            10.0, places=6)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["new_units_over_horizon"], 200.0, places=6)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["mean_failure_cycles_per_unit"], 5.0, places=6)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["annual_cost_in_repair_units"], 140.0, places=6)
        self.assertAlmostEqual(
            by_p["condemnation_fraction_0.2"]
            ["years_to_drain_8_spares_without_purchases"],
            0.8, places=6)
        self.assertIsNone(
            by_p["condemnation_fraction_0"]
            ["mean_failure_cycles_per_unit"])
        with self.assertRaises(ValueError):
            repair_condemnation_sensitivity(
                assumed_condemnation_fractions=(1.0,))
        with self.assertRaises(ValueError):
            repair_condemnation_sensitivity(
                assumed_new_unit_lead_days=0.0)

    def test_no_fault_found_removal_spends_shelf_and_bench(self):
        result = no_fault_found_sensitivity()
        block = result["no_fault_found"]
        by_f = block["by_assumed_no_fault_found_fraction"]
        # Stock sized for assumed f = 0 is 8 units; fast assumed
        # 10-day bench clearing holds the assumed 95% target up
        # to assumed f ~0.30.
        self.assertEqual(block["reference_stock_units"], 8)
        self.assertAlmostEqual(
            block["max_no_fault_found_fraction_for_reference_stock"],
            0.299, places=3)
        half = by_f["no_fault_found_fraction_0.5"]
        # At assumed f of 0.50 removals double to 100 a year,
        # half of them no-fault-found.
        self.assertAlmostEqual(half["removals_per_year"], 100.0)
        self.assertAlmostEqual(
            half["no_fault_found_removals_per_year"], 50.0)
        self.assertAlmostEqual(
            half["mean_units_in_pipeline"], 5.479, places=3)
        self.assertEqual(half["stock_for_target"], 10)
        # Queueing the full assumed repair turnaround instead
        # would need 13 spares for the same assumed target.
        self.assertEqual(
            half["stock_if_nff_queues_full_repair_turnaround"], 13)
        self.assertAlmostEqual(
            half["service_at_reference_stock"], 0.896, places=3)
        self.assertAlmostEqual(
            by_f["no_fault_found_fraction_0.7"]
            ["service_at_reference_stock"], 0.688, places=3)
        self.assertAlmostEqual(
            by_f["no_fault_found_fraction_0.2"]
            ["service_at_reference_stock"], 0.962, places=3)
        # Bench load and apparent-MTBF corruption scale with
        # removals, not with true failures.
        self.assertAlmostEqual(half["bench_days_per_year"], 200.0)
        self.assertAlmostEqual(half["apparent_mtbf_factor"], 0.5)
        with self.assertRaises(ValueError):
            no_fault_found_sensitivity(
                assumed_no_fault_found_fractions=(1.0,))
        with self.assertRaises(ValueError):
            no_fault_found_sensitivity(
                assumed_no_fault_found_turnaround_days=0.0)

    def test_phantom_inventory_record_is_not_shelf(self):
        result = phantom_inventory_sensitivity()
        block = result["phantom_inventory"]
        by_q = block["by_assumed_phantom_fraction"]
        # Assumed 8 recorded units hold the assumed 95% target
        # only up to assumed phantom fraction about 0.075.
        self.assertAlmostEqual(
            block["max_phantom_fraction_for_recorded_stock"],
            0.075, places=3)
        self.assertAlmostEqual(
            by_q["phantom_fraction_0"]["delivered_service"],
            0.975, places=3)
        tenth = by_q["phantom_fraction_0.1"]
        self.assertAlmostEqual(tenth["expected_usable_units"], 7.2)
        self.assertAlmostEqual(
            tenth["probability_at_least_one_phantom"], 0.570,
            places=3)
        self.assertAlmostEqual(
            tenth["delivered_service"], 0.939, places=3)
        self.assertEqual(tenth["recorded_units_for_target"], 9)
        half = by_q["phantom_fraction_0.5"]
        # At assumed q of 0.50 service collapses to about 58.1%
        # and 17 recorded units are bought to stand still.
        self.assertAlmostEqual(
            half["delivered_service"], 0.581, places=3)
        self.assertAlmostEqual(
            half["expected_backorders"], 1.026, places=3)
        self.assertEqual(half["recorded_units_for_target"], 17)
        # A clean count of a small shelf is weak evidence.
        self.assertAlmostEqual(
            by_q["phantom_fraction_0.05"]
            ["detection_probability_counting_20_recorded"],
            0.642, places=3)
        with self.assertRaises(ValueError):
            phantom_inventory_sensitivity(
                assumed_phantom_fractions=(1.0,))
        with self.assertRaises(ValueError):
            phantom_inventory_sensitivity(
                assumed_recorded_stock_units=-1)

    def test_cannibalization_moves_the_hole(self):
        block = cannibalization_sensitivity()["cannibalization"]
        # Equal priority: 31 site-days lost against 30 waiting.
        self.assertAlmostEqual(
            block["unweighted_site_days_waiting"], 30.0)
        self.assertAlmostEqual(
            block["unweighted_site_days_cannibalized"], 31.0)
        self.assertAlmostEqual(
            block["breakeven_priority_weight"], 1.034, places=3)
        by_w = block["by_assumed_priority_weight"]
        self.assertAlmostEqual(
            by_w["priority_weight_1"]
            ["weighted_reduction_fraction"], -0.033, places=3)
        self.assertAlmostEqual(
            by_w["priority_weight_5"]
            ["weighted_reduction_fraction"], 0.767, places=3)
        # The donor hole is exposed to the next failure.
        self.assertAlmostEqual(
            block["probability_another_failure_during_hole"],
            0.542, places=3)
        self.assertAlmostEqual(
            block["probability_at_least_one_donor_hole"],
            0.186, places=3)
        self.assertAlmostEqual(
            block["donor_site_days_per_year"], 75.0)
        with self.assertRaises(ValueError):
            cannibalization_sensitivity(
                assumed_transfer_days=30.0)
        with self.assertRaises(ValueError):
            cannibalization_sensitivity(assumed_fleet_sites=1)

    def test_maintenance_induced_failures_multiply_events(self):
        block = maintenance_induced_failure_sensitivity()[
            "maintenance_induced_failure"]
        self.assertAlmostEqual(
            block["baseline_site_days_per_year"], 150.0)
        by_p = block["by_assumed_induced_probability"]
        # Geometric multiplier 1/(1-p) on events and site-days.
        self.assertAlmostEqual(
            by_p["induced_probability_0.1"]["event_multiplier"],
            1.111, places=3)
        self.assertAlmostEqual(
            by_p["induced_probability_0.1"]
            ["site_days_per_year"], 166.667, places=3)
        self.assertAlmostEqual(
            by_p["induced_probability_0.2"]
            ["extra_site_days_per_year"], 37.5)
        # Even a small assumed p is near-certain somewhere at
        # the assumed scale of 50 original failures a year.
        self.assertAlmostEqual(
            by_p["induced_probability_0.02"]
            ["probability_at_least_one_induced"], 0.636,
            places=3)
        self.assertAlmostEqual(
            by_p["induced_probability_0.05"]
            ["probability_at_least_one_induced"], 0.923,
            places=3)
        # Verifying everything only pays above the break-even
        # induced probability; below it, it costs site-days.
        self.assertAlmostEqual(
            block["verification_breakeven_induced_probability"],
            0.085, places=3)
        self.assertGreater(
            by_p["induced_probability_0.02"]
            ["site_days_with_verification"],
            by_p["induced_probability_0.02"]
            ["site_days_per_year"])
        self.assertLess(
            by_p["induced_probability_0.2"]
            ["site_days_with_verification"],
            by_p["induced_probability_0.2"]
            ["site_days_per_year"])
        self.assertAlmostEqual(
            block["site_days_saved_halving_p_0.10_to_0.05"],
            8.772, places=3)
        with self.assertRaises(ValueError):
            maintenance_induced_failure_sensitivity(
                assumed_induced_probabilities=(1.0,))
        with self.assertRaises(ValueError):
            maintenance_induced_failure_sensitivity(
                assumed_verification_catch_fraction=1.5)

    def test_deferred_maintenance_backlog_never_clears_at_parity(self):
        block = deferred_maintenance_backlog_sensitivity()[
            "deferred_maintenance_backlog"]
        by_cap = block["by_assumed_capacity"]
        # Capacity 10% below arrivals grows the backlog by the
        # shortfall every year; the wait grows with it.
        short = by_cap["capacity_45_per_year"]
        self.assertAlmostEqual(short["backlog_after_1_year"], 15.0)
        self.assertAlmostEqual(short["backlog_after_5_years"], 35.0)
        self.assertAlmostEqual(
            short["wait_days_joining_after_5_years"], 283.889,
            places=3)
        self.assertIsNone(short["years_to_clear_initial_backlog"])
        # Capacity exactly equal to arrivals freezes the backlog
        # and its wait forever; it clears nothing.
        parity = by_cap["capacity_50_per_year"]
        self.assertAlmostEqual(parity["backlog_after_5_years"], 10.0)
        self.assertAlmostEqual(
            parity["wait_days_joining_after_5_years"], 73.0)
        self.assertIsNone(parity["years_to_clear_initial_backlog"])
        # Only surplus capacity clears, in backlog/surplus years.
        self.assertAlmostEqual(
            by_cap["capacity_55_per_year"]
            ["years_to_clear_initial_backlog"], 2.0)
        self.assertAlmostEqual(
            by_cap["capacity_60_per_year"]
            ["years_to_clear_initial_backlog"], 1.0)
        self.assertAlmostEqual(
            by_cap["capacity_60_per_year"]["backlog_after_3_years"],
            0.0)
        # Catch-up capacity is arrivals plus backlog/horizon.
        self.assertAlmostEqual(
            block["capacity_to_clear_initial_in_1_year"], 60.0)
        self.assertAlmostEqual(
            block["capacity_to_clear_initial_in_5_years"], 52.0)
        # A later surge must first repay five years of growth.
        self.assertAlmostEqual(
            short["surge_years_to_clear_after_5_years"], 2.333,
            places=3)
        # Deferral compounds the job's own cost.
        self.assertAlmostEqual(
            block["cost_multiplier_by_years_deferred"]
            ["deferred_5_years"], 2.488, places=3)
        with self.assertRaises(ValueError):
            deferred_maintenance_backlog_sensitivity(
                assumed_capacities_jobs_per_year=(0.0,))
        with self.assertRaises(ValueError):
            deferred_maintenance_backlog_sensitivity(
                assumed_initial_backlog_jobs=-1.0)

    def test_crew_turnover_headcount_is_not_capacity(self):
        block = crew_turnover_training_sensitivity()[
            "crew_turnover_training"]
        by_rate = block["by_assumed_turnover_rate"]
        # Each departure repays vacancy + training ramp + mentor
        # load: 0.25 + 0.50 + 0.10 assumed FTE-years.
        self.assertAlmostEqual(
            block["fte_years_lost_per_departure"], 0.85)
        # At 20% assumed turnover a nominal 20-head crew is a
        # 16.6-effective crew; 20 effective needs about 24.10.
        mid = by_rate["turnover_0.2_per_year"]
        self.assertAlmostEqual(mid["departures_per_year"], 4.0)
        self.assertAlmostEqual(mid["effective_fte_lost"], 3.4)
        self.assertAlmostEqual(mid["capacity_loss_fraction"], 0.17)
        self.assertAlmostEqual(
            mid["effective_fte_from_nominal_headcount"], 16.6)
        self.assertAlmostEqual(
            mid["headcount_for_full_effective_crew"], 24.096,
            places=3)
        self.assertAlmostEqual(mid["trainees_in_pipeline"], 4.0)
        # Experience mix moves with turnover, not just count.
        self.assertAlmostEqual(mid["share_under_two_years"], 0.36)
        self.assertAlmostEqual(
            mid["median_tenure_years"], 3.106, places=3)
        self.assertAlmostEqual(
            mid["pair_both_under_two_years_probability"], 0.1296)
        high = by_rate["turnover_0.3_per_year"]
        self.assertAlmostEqual(high["capacity_loss_fraction"], 0.255)
        self.assertAlmostEqual(high["share_under_two_years"], 0.51)
        self.assertAlmostEqual(
            high["pair_both_under_two_years_probability"], 0.2601)
        # A 5% assumed capacity-loss budget caps turnover near
        # 5.88% a year under these premises.
        self.assertAlmostEqual(
            block["turnover_ceiling_for_5_percent_capacity_loss"],
            0.058824, places=6)
        self.assertAlmostEqual(
            block["turnover_ceiling_for_10_percent_capacity_loss"],
            0.117647, places=6)
        with self.assertRaises(ValueError):
            crew_turnover_training_sensitivity(
                assumed_annual_turnover_rates=(1.0,))
        with self.assertRaises(ValueError):
            crew_turnover_training_sensitivity(
                assumed_trainee_productivity_fraction=1.5)

    def test_shift_coverage_one_post_is_not_four_people(self):
        block = shift_coverage_sensitivity()["shift_coverage"]
        by_fraction = block["by_assumed_unavailable_fraction"]
        # 8,760 assumed post hours over 2,080 assumed nominal
        # hours is already about 4.21 workers before any
        # assumed absence.
        zero = by_fraction["unavailable_0"]
        self.assertAlmostEqual(
            zero["workers_required_per_post"], 4.212, places=3)
        self.assertAlmostEqual(
            zero["roster_4_uncovered_hours_year"], 440.0)
        mid = by_fraction["unavailable_0.2"]
        self.assertAlmostEqual(
            mid["workers_required_per_post"], 5.264, places=3)
        self.assertAlmostEqual(
            mid["roster_4_coverage_fraction"], 0.759817, places=6)
        self.assertAlmostEqual(
            mid["roster_4_uncovered_hours_year"], 2104.0)
        self.assertAlmostEqual(
            mid["roster_5_uncovered_hours_year"], 440.0)
        high = by_fraction["unavailable_0.3"]
        self.assertAlmostEqual(
            high["workers_required_per_post"], 6.016, places=3)
        # Four assumed heads tolerate no absence at all; five
        # tolerate about 15.77% assumed unavailability.
        ceilings = block["max_unavailable_fraction_by_roster"]
        self.assertLess(ceilings["roster_4"], 0.0)
        self.assertAlmostEqual(
            ceilings["roster_5"], 0.157692, places=6)
        self.assertAlmostEqual(
            ceilings["roster_6"], 0.298077, places=6)
        # Most of a continuous post is outside office hours.
        self.assertAlmostEqual(
            block["share_of_post_outside_assumed_office_week"],
            0.761905, places=6)
        with self.assertRaises(ValueError):
            shift_coverage_sensitivity(
                assumed_unavailable_fractions=(1.0,))
        with self.assertRaises(ValueError):
            shift_coverage_sensitivity(assumed_roster_sizes=(0,))

    def test_oncall_escalation_name_is_not_acknowledgement(self):
        block = oncall_escalation_sensitivity()["oncall_escalation"]
        by_ack = block["by_assumed_ack_probability"]
        # One assumed responder at assumed p of 0.8 leaves
        # about 20% of incidents unacknowledged -- about 10
        # a year at an assumed 50 incidents.
        mid = by_ack["ack_0.8"]
        self.assertAlmostEqual(
            mid["chain_1"]["no_acknowledgement_probability"], 0.2)
        self.assertAlmostEqual(
            mid["chain_1"]
            ["expected_unacknowledged_incidents_year"], 10.0)
        self.assertAlmostEqual(
            mid["chain_3"]["no_acknowledgement_probability"],
            0.008)
        self.assertAlmostEqual(
            mid["chain_4"]["expected_unacknowledged_incidents_year"],
            0.08)
        # Depth is bought with time: four assumed 15-minute
        # windows exhaust only after 60 assumed minutes.
        self.assertAlmostEqual(
            mid["chain_4"]
            ["worst_case_minutes_to_exhaust_chain"], 60.0)
        self.assertAlmostEqual(
            mid["chain_4"]["expected_attempts"], 1.248)
        # Assumed 0.1% no-acknowledgement needs 6/5/3
        # assumed responders at assumed p of 0.7/0.8/0.9.
        self.assertEqual(
            by_ack["ack_0.7"]["chain_for_no_ack_at_most_0.001"], 6)
        self.assertEqual(mid["chain_for_no_ack_at_most_0.001"], 5)
        self.assertEqual(
            by_ack["ack_0.9"]["chain_for_no_ack_at_most_0.001"], 3)
        # A common unavailable fraction is a floor no chain
        # length crosses: assumed 5% keeps even four assumed
        # responders above 5% unacknowledged.
        common = block["common_unavailability_floor_at_ack_0.8"]
        self.assertAlmostEqual(
            common["common_0.05"]["chain_2_no_ack_at_ack_0.8"],
            0.088)
        self.assertAlmostEqual(
            common["common_0.05"]["chain_4_no_ack_at_ack_0.8"],
            0.05152)
        self.assertGreater(
            common["common_0.1"]["chain_4_no_ack_at_ack_0.8"], 0.1)
        with self.assertRaises(ValueError):
            oncall_escalation_sensitivity(
                assumed_ack_probabilities=(1.0,))
        with self.assertRaises(ValueError):
            oncall_escalation_sensitivity(
                assumed_chain_lengths=(0,))

    def test_simultaneous_incidents_occupancy_is_not_availability(self):
        block = simultaneous_incident_sensitivity()[
            "simultaneous_incidents"]
        base = block["by_assumed_rate_per_day"]["rate_1_per_day"]
        # Assumed 1 incident/day x assumed 4 h handling is
        # only about 0.167 erlangs, yet one assumed responder
        # blocks about 14.3% of arrivals -- about 52 a year.
        self.assertAlmostEqual(base["offered_load_erlangs"], 0.166667)
        self.assertAlmostEqual(
            base["responders_1"]["blocking_probability"], 0.142857)
        self.assertAlmostEqual(
            base["responders_1"]["blocked_incidents_per_year"],
            52.142857, places=5)
        self.assertAlmostEqual(
            base["responders_2"]["blocking_probability"], 0.011765)
        self.assertAlmostEqual(
            base["responders_3"]["blocking_probability"], 0.000653)
        # Assumed 1% blocking already needs 3 assumed
        # responders at the base rate, not 2.
        self.assertEqual(
            base["responders_for_blocking_at_most_0.01"], 3)
        self.assertEqual(
            base["responders_for_blocking_at_most_0.001"], 3)
        # Doubling the assumed rate (or handling time) doubles
        # the load: one assumed responder blocks 25%.
        double = block["by_assumed_rate_per_day"]["rate_2_per_day"]
        self.assertAlmostEqual(
            double["responders_1"]["blocking_probability"], 0.25)
        self.assertAlmostEqual(
            double["responders_2"]["blocking_probability"], 0.04)
        # Surge breaks a base-sized roster: assumed x10 rate
        # blocks about 34.2% with two assumed responders and
        # needs 6 for assumed 1%, 8 for assumed 0.1%.
        surge = block["surge_on_assumed_rate_1_per_day"]
        self.assertAlmostEqual(
            surge["surge_x10_on_rate_1"]["responders_2"]
            ["blocking_probability"], 0.342466, places=5)
        self.assertAlmostEqual(
            surge["surge_x5_on_rate_1"]["responders_4"]
            ["blocking_probability"], 0.008747, places=5)
        self.assertEqual(
            surge["surge_x5_on_rate_1"]
            ["responders_for_blocking_at_most_0.01"], 4)
        self.assertEqual(
            surge["surge_x10_on_rate_1"]
            ["responders_for_blocking_at_most_0.01"], 6)
        self.assertEqual(
            surge["surge_x20_on_rate_1"]
            ["responders_for_blocking_at_most_0.001"], 11)
        with self.assertRaises(ValueError):
            simultaneous_incident_sensitivity(
                assumed_handling_hours=0.0)
        with self.assertRaises(ValueError):
            simultaneous_incident_sensitivity(
                assumed_responder_counts=(0,))

    def test_incident_priority_labelling_everything_urgent(self):
        block = incident_priority_sensitivity()[
            "incident_priority"]["by_assumed_total_rate_per_day"]
        base = block["rate_4_per_day"]
        # Assumed 4/day x assumed 4 h handling: utilization
        # about 0.667, FCFS queue wait about 8 h, and even a
        # vanishingly rare high class waits the residual
        # floor of about 2.67 h (no preemption).
        self.assertAlmostEqual(base["utilization"], 0.666667)
        self.assertAlmostEqual(base["fcfs_queue_wait_hours"], 8.0)
        self.assertAlmostEqual(base["residual_floor_hours"], 2.666667)
        # Assumed 10% high: high about 2.86 h, low about
        # 8.57 h. Assumed 50% high taxes the urgent (about
        # 4 h) and starves the rest (about 12 h).
        self.assertAlmostEqual(
            base["high_fraction_0.1"]["high_queue_wait_hours"],
            2.857143, places=5)
        self.assertAlmostEqual(
            base["high_fraction_0.1"]["low_queue_wait_hours"],
            8.571429, places=5)
        self.assertAlmostEqual(
            base["high_fraction_0.5"]["high_queue_wait_hours"], 4.0)
        self.assertAlmostEqual(
            base["high_fraction_0.5"]["low_queue_wait_hours"], 12.0)
        # Priority only moves waiting: the utilization-
        # weighted mean is conserved across assumed shares.
        for fraction in ("0.1", "0.25", "0.5"):
            self.assertAlmostEqual(
                base[f"high_fraction_{fraction}"]
                ["utilization_weighted_wait_hours"],
                0.666667 * 8.0, places=4)
        # Near saturation the low class pays: assumed 5/day,
        # assumed 50% high, low waits about 34.3 h against
        # about 20 h FCFS (penalty factor about 1.714).
        hot = block["rate_5_per_day"]
        self.assertAlmostEqual(hot["fcfs_queue_wait_hours"], 20.0)
        self.assertAlmostEqual(
            hot["high_fraction_0.5"]["low_queue_wait_hours"],
            34.285714, places=5)
        self.assertAlmostEqual(
            hot["high_fraction_0.5"]
            ["low_penalty_factor_over_fcfs"], 1.714286, places=5)
        with self.assertRaises(ValueError):
            incident_priority_sensitivity(
                assumed_high_priority_fractions=(1.0,))
        with self.assertRaises(ValueError):
            incident_priority_sensitivity(
                assumed_total_rates_per_day=(6.0,))



    def test_preemption_restart_cost_erases_low_job(self):
        block = preemption_restart_cost_sensitivity()[
            "preemption_restart_cost"][
            "by_assumed_high_rate_per_day"]
        # Assumed 4 h low job, assumed 4 h high handling.
        # Assumed 0.4 high/day: resume about 4.27 h, restart
        # about 4.41 h, hourly checkpoints about 4.30 h.
        low = block["high_rate_0.4_per_day"]
        self.assertAlmostEqual(
            low["prob_preempted_in_first_attempt"],
            0.064493, places=5)
        self.assertAlmostEqual(
            low["resume_completion_hours"], 4.266667, places=5)
        self.assertAlmostEqual(
            low["restart_completion_hours"], 4.4121, places=3)
        self.assertAlmostEqual(
            low["checkpointed_completion_hours"], 4.3024,
            places=3)
        # Assumed 2.0/2.5 high/day: restart wastes about
        # 1.00/1.36 h over resume; checkpoints recover most.
        for key, restart, waste in (
                ("high_rate_2_per_day", 6.3298, 0.9965),
                ("high_rate_2.5_per_day", 7.0298, 1.3631)):
            row = block[key]
            self.assertAlmostEqual(
                row["restart_completion_hours"], restart,
                places=3)
            self.assertAlmostEqual(
                row["restart_waste_over_resume_hours"], waste,
                places=3)
            self.assertLess(
                row["checkpointed_completion_hours"],
                row["restart_completion_hours"])
            self.assertGreater(
                row["checkpointed_completion_hours"],
                row["resume_completion_hours"])
        # rate x work = 1 and 2: restart explodes to about
        # 13.75/38.3 h against 8/12 h with resume.
        self.assertAlmostEqual(
            block["high_rate_6_per_day"]["rate_times_work"], 1.0)
        self.assertAlmostEqual(
            block["high_rate_6_per_day"]
            ["restart_completion_hours"], 13.7463, places=3)
        self.assertAlmostEqual(
            block["high_rate_12_per_day"]
            ["restart_completion_hours"], 38.3343, places=3)
        self.assertAlmostEqual(
            block["high_rate_12_per_day"]
            ["resume_completion_hours"], 12.0)
        with self.assertRaises(ValueError):
            preemption_restart_cost_sensitivity(
                assumed_checkpoint_interval_hours=5.0)
        with self.assertRaises(ValueError):
            preemption_restart_cost_sensitivity(
                assumed_high_rates_per_day=(0.0,))

    def test_shift_handover_drops_facts_at_boundaries(self):
        block = shift_handover_sensitivity()["shift_handover"]
        by_duration = block["by_assumed_duration_hours"]
        # Assumed 12 h shift, assumed 0.5 h re-brief,
        # assumed drop probability 0.10 per handover.
        # Short assumed incidents cross with chance D/L.
        for key, cross, drop in (
                ("duration_2_hours", 0.166667, 0.016667),
                ("duration_4_hours", 0.333333, 0.033333),
                ("duration_8_hours", 0.666667, 0.066667)):
            row = by_duration[key]
            self.assertAlmostEqual(
                row["prob_at_least_one_handover"], cross,
                places=5)
            self.assertAlmostEqual(
                row["prob_at_least_one_dropped_fact"], drop,
                places=5)
        # A full assumed shift or more always hands over:
        # assumed 12/24/48 h expect 1/2/4 handovers and
        # drop chances of about 10/19/34.4%.
        for key, expected, rebrief, drop in (
                ("duration_12_hours", 1.0, 0.5, 0.10),
                ("duration_24_hours", 2.0, 1.0, 0.19),
                ("duration_48_hours", 4.0, 2.0, 0.3439)):
            row = by_duration[key]
            self.assertEqual(
                row["prob_at_least_one_handover"], 1.0)
            self.assertAlmostEqual(
                row["expected_handovers"], expected)
            self.assertAlmostEqual(
                row["expected_rebrief_hours"], rebrief)
            self.assertAlmostEqual(
                row["prob_at_least_one_dropped_fact"], drop,
                places=5)
        # Assumed 24 h incident: assumed 8/12/24 h shifts
        # expect 3/2/1 handovers, drop about 27.1/19/10%.
        by_shift = block[
            "assumed_24_hour_incident_by_assumed_shift_hours"]
        for key, expected, drop in (
                ("shift_8_hours", 3.0, 0.271),
                ("shift_12_hours", 2.0, 0.19),
                ("shift_24_hours", 1.0, 0.10)):
            self.assertAlmostEqual(
                by_shift[key]["expected_handovers"], expected)
            self.assertAlmostEqual(
                by_shift[key][
                    "prob_at_least_one_dropped_fact"],
                drop, places=5)
        # Assumed structured q = 0.02 cuts the assumed
        # 48 h drop chance from about 34.4% to about 7.8%.
        structured = block[
            "longest_assumed_incident_structured_handover"]
        self.assertAlmostEqual(
            structured["prob_at_least_one_dropped_fact"],
            0.077632, places=5)
        with self.assertRaises(ValueError):
            shift_handover_sensitivity(
                assumed_shift_length_hours=0.0)
        with self.assertRaises(ValueError):
            shift_handover_sensitivity(
                assumed_drop_probability_per_handover=1.5)

    def test_shift_fatigue_grows_superlinearly_with_length(self):
        block = shift_fatigue_sensitivity()["shift_fatigue"]
        by_shift = block["by_assumed_shift_hours"]
        # Assumed baseline 0.01 errors/hour, assumed hazard
        # doubling every 8 h of continuous duty. Covering an
        # assumed day with longer shifts expects MORE errors,
        # not fewer: about 0.346/0.422/0.519/0.808 per day.
        for key, per_shift, per_day, prob, avg, end, half in (
                ("shift_8_hours", 0.115416, 0.346247, 0.292662,
                 1.442695, 2.0, 0.585786),
                ("shift_12_hours", 0.211029, 0.422058, 0.344304,
                 1.758575, 2.828427, 0.627115),
                ("shift_16_hours", 0.346247, 0.519370, 0.405105,
                 2.164043, 4.0, 0.666667),
                ("shift_24_hours", 0.807909, 0.807909, 0.554211,
                 3.366288, 8.0, 0.738796)):
            row = by_shift[key]
            self.assertAlmostEqual(
                row["expected_errors_per_shift"], per_shift,
                places=5)
            self.assertAlmostEqual(
                row["expected_errors_per_covered_day"], per_day,
                places=5)
            self.assertAlmostEqual(
                row["prob_at_least_one_error_per_day"], prob,
                places=5)
            self.assertAlmostEqual(
                row["average_hazard_multiplier"], avg, places=5)
            self.assertAlmostEqual(
                row["end_of_shift_hazard_multiplier"], end,
                places=5)
            self.assertAlmostEqual(
                row["share_of_expected_errors_in_second_half"],
                half, places=5)
        # The assumed doubling time dominates: assumed 24 h
        # shift, assumed H of 6/8/12 h.
        by_doubling = block[
            "longest_assumed_shift_by_assumed_doubling_hours"]
        for key, expected, prob in (
                ("doubling_6_hours", 1.298426, 0.727039),
                ("doubling_8_hours", 0.807909, 0.554211),
                ("doubling_12_hours", 0.519370, 0.405105)):
            self.assertAlmostEqual(
                by_doubling[key]["expected_errors_per_shift"],
                expected, places=5)
            self.assertAlmostEqual(
                by_doubling[key][
                    "prob_at_least_one_error_per_day"],
                prob, places=5)
        with self.assertRaises(ValueError):
            shift_fatigue_sensitivity(
                assumed_fatigue_doubling_hours=0.0)
        with self.assertRaises(ValueError):
            shift_fatigue_sensitivity(
                assumed_shift_lengths_hours=(0.0,))

    def test_rest_recovery_never_resets_the_clock(self):
        block = rest_recovery_sensitivity()["rest_recovery"]
        # Assumed 12 h shift, lambda0 0.01/h, fatigue
        # doubling H 8 h, recovery half-life Hr 8 h. Fresh
        # shift expects about 0.211 errors; assumed rest of
        # 8/12/16/24/48 h settles at starting age about
        # 12.0/6.56/4.0/1.71/0.19 h -- never zero -- so the
        # assumed 12-on/12-off rotation runs at about 1.77x
        # the fresh hazard forever.
        self.assertAlmostEqual(
            block["fresh_shift_expected_errors"], 0.211029,
            places=5)
        by_rest = block["by_assumed_rest_hours"]
        for key, age, mult, errors, prob in (
                ("rest_8_hours", 12.0, 2.828427, 0.596880,
                 0.449474),
                ("rest_12_hours", 6.563018, 1.765868, 0.372649,
                 0.311093),
                ("rest_16_hours", 4.0, 1.414214, 0.298440,
                 0.258025),
                ("rest_24_hours", 1.714286, 1.160129, 0.244821,
                 0.217155),
                ("rest_48_hours", 0.190476, 1.016640, 0.214541,
                 0.193088)):
            row = by_rest[key]
            self.assertAlmostEqual(
                row["steady_starting_age_hours"], age, places=5)
            self.assertAlmostEqual(
                row["hazard_multiplier_vs_fresh"], mult,
                places=5)
            self.assertAlmostEqual(
                row["expected_errors_per_shift"], errors,
                places=5)
            self.assertAlmostEqual(
                row["prob_at_least_one_error_per_shift"], prob,
                places=5)
        # Holding the penalty down is expensive in rest:
        # assumed targets 5/10/25/50/100% need about
        # 35.8/28.6/20.0/14.7/10.6 assumed hours.
        targets = block["assumed_rest_hours_for_penalty_target"]
        for key, rest in (
                ("penalty_at_most_1.05", 35.837),
                ("penalty_at_most_1.1", 28.592),
                ("penalty_at_most_1.25", 20.005),
                ("penalty_at_most_1.5", 14.669),
                ("penalty_at_most_2", 10.575)):
            self.assertAlmostEqual(targets[key], rest, places=2)
        # The assumed recovery half-life dominates: at
        # assumed 12 h rest, Hr 4/8/12/24 h multiplies the
        # hazard by about 1.16/1.77/2.83/12.3.
        by_half = block[
            "reference_rest_by_assumed_half_life_hours"]
        for key, mult in (
                ("half_life_4_hours", 1.160129),
                ("half_life_8_hours", 1.765868),
                ("half_life_12_hours", 2.828427),
                ("half_life_24_hours", 12.306259)):
            self.assertAlmostEqual(
                by_half[key]["hazard_multiplier_vs_fresh"],
                mult, places=3)
        with self.assertRaises(ValueError):
            rest_recovery_sensitivity(
                assumed_rest_lengths_hours=(0.0,))
        with self.assertRaises(ValueError):
            rest_recovery_sensitivity(
                assumed_recovery_half_life_hours=0.0)

    def test_circadian_night_same_shift_not_same_at_night(self):
        block = circadian_night_sensitivity()["circadian_night"]
        # Assumed lambda0 0.01/h, fatigue doubling H 8 h,
        # assumed night window 00:00-06:00, assumed night
        # multiplier k 2. The assumed 22:00-06:00 shift
        # expects about 1.81x the same shift with no night
        # factor, and about 89.6% of its expected errors
        # fall in the assumed night window.
        by_start = block["by_assumed_shift_start_and_length"]
        for key, errors, prob, mult, share in (
                ("start_6_length_8_hours", 0.115416, 0.109004,
                 1.0, 0.0),
                ("start_14_length_8_hours", 0.115416, 0.109004,
                 1.0, 0.0),
                ("start_22_length_8_hours", 0.208994, 0.188600,
                 1.810793, 0.895511),
                ("start_7_length_12_hours", 0.211029, 0.190249,
                 1.0, 0.0),
                ("start_19_length_12_hours", 0.332385, 0.282789,
                 1.575067, 0.730213)):
            row = by_start[key]
            self.assertAlmostEqual(
                row["expected_errors_per_shift"], errors,
                places=5)
            self.assertAlmostEqual(
                row["prob_at_least_one_error_per_shift"], prob,
                places=5)
            self.assertAlmostEqual(
                row["multiplier_vs_no_night_factor"], mult,
                places=5)
            self.assertAlmostEqual(
                row["share_of_expected_errors_at_night"], share,
                places=5)
        # The assumed night multiplier dominates the
        # reference assumed 22:00 shift.
        by_k = block[
            "reference_shift_by_assumed_night_multiplier"]
        for key, errors in (
                ("night_multiplier_1", 0.115416),
                ("night_multiplier_1.5", 0.162205),
                ("night_multiplier_2", 0.208994),
                ("night_multiplier_3", 0.302572)):
            self.assertAlmostEqual(
                by_k[key]["expected_errors_per_shift"], errors,
                places=5)
        # Alignment alone moves the covered day: same
        # assumed night hours, about 0.425 expected errors
        # per day at assumed offset 0 against about 0.440
        # at assumed offset 6.
        by_offset = block["rotation_by_assumed_offset_hours"]
        for key, total, prob in (
                ("rotation_offset_0_hours", 0.424936, 0.346189),
                ("rotation_offset_2_hours", 0.430780, 0.349998),
                ("rotation_offset_4_hours", 0.435693, 0.353184),
                ("rotation_offset_6_hours", 0.439825, 0.355851)):
            self.assertAlmostEqual(
                by_offset[key][
                    "expected_errors_per_covered_day"], total,
                places=5)
            self.assertAlmostEqual(
                by_offset[key][
                    "prob_at_least_one_error_per_day"], prob,
                places=5)
        with self.assertRaises(ValueError):
            circadian_night_sensitivity(
                assumed_night_multiplier=0.0)
        with self.assertRaises(ValueError):
            circadian_night_sensitivity(
                assumed_night_start_hour=6.0,
                assumed_night_end_hour=0.0)
        with self.assertRaises(ValueError):
            circadian_night_sensitivity(
                assumed_rotation_shift_length_hours=7.0)

    def test_independent_check_only_as_good_as_independence(self):
        block = independent_check_sensitivity()[
            "independent_check"]
        # Assumed p 0.01 per action, assumed detection
        # d 0.9, assumed 1,000 actions a year. Escape
        # fraction given an error is exactly
        # beta + (1-beta)(1-d): tenfold only at beta 0.
        by_beta = block["by_assumed_common_cause_share"]
        for key, fraction, escape, factor, per_year in (
                ("common_cause_share_0", 0.1, 0.001, 10.0, 1.0),
                ("common_cause_share_0.05", 0.145, 0.00145,
                 6.896552, 1.45),
                ("common_cause_share_0.1", 0.19, 0.0019,
                 5.263158, 1.9),
                ("common_cause_share_0.25", 0.325, 0.00325,
                 3.076923, 3.25),
                ("common_cause_share_0.5", 0.55, 0.0055,
                 1.818182, 5.5),
                ("common_cause_share_0.9", 0.91, 0.0091,
                 1.098901, 9.1)):
            row = by_beta[key]
            self.assertAlmostEqual(
                row["escape_fraction_given_error"], fraction,
                places=5)
            self.assertAlmostEqual(
                row["escape_prob_per_action"], escape, places=5)
            self.assertAlmostEqual(
                row["reduction_factor_vs_no_check"], factor,
                places=5)
            self.assertAlmostEqual(
                row["expected_escapes_per_year"], per_year,
                places=5)
        self.assertAlmostEqual(
            by_beta["common_cause_share_0"][
                "prob_at_least_one_escape_per_year"],
            0.632305, places=5)
        # Extra checkers hit the assumed beta 0.1 floor.
        by_n = block[
            "by_assumed_checker_count_at_reference_share"]
        for key, fraction in (
                ("checkers_0", 1.0), ("checkers_1", 0.19),
                ("checkers_2", 0.109), ("checkers_3", 0.1009)):
            self.assertAlmostEqual(
                by_n[key]["escape_fraction_given_error"],
                fraction, places=5)
        # Coverage at assumed beta 0: checking an assumed
        # half leaves 0.55; assumed 90% leaves 0.19, the
        # same as full coverage at assumed beta 0.1.
        by_cov = block[
            "by_assumed_coverage_at_zero_common_cause"]
        for key, fraction in (
                ("coverage_0.5", 0.55), ("coverage_0.8", 0.28),
                ("coverage_0.9", 0.19), ("coverage_0.99", 0.109),
                ("coverage_1", 0.1)):
            self.assertAlmostEqual(
                by_cov[key]["escape_fraction_given_error"],
                fraction, places=5)
        # A tenfold target is impossible at assumed
        # beta 0.1 and demands near-perfect detection
        # just below it.
        required = block[
            "required_detection_for_assumed_target"]
        for key, feasible, detection in (
                ("common_cause_share_0", True, 0.9),
                ("common_cause_share_0.05", True, 0.947368),
                ("common_cause_share_0.09", True, 0.989011),
                ("common_cause_share_0.1", False, None)):
            self.assertEqual(
                required[key]["target_feasible"], feasible)
            if detection is None:
                self.assertIsNone(
                    required[key]["required_detection_prob"])
            else:
                self.assertAlmostEqual(
                    required[key]["required_detection_prob"],
                    detection, places=5)
        with self.assertRaises(ValueError):
            independent_check_sensitivity(
                assumed_common_cause_shares=(1.5,))
        with self.assertRaises(ValueError):
            independent_check_sensitivity(
                assumed_detection_prob=1.5)
        with self.assertRaises(ValueError):
            independent_check_sensitivity(
                assumed_coverage_fractions=(-0.1,))

    def test_skill_decay_training_is_perishable(self):
        block = skill_decay_sensitivity()["skill_decay"]
        # Assumed floor 0.5: readiness f + (1-f) 2^(-t/H).
        # At assumed half-life 6 months an assumed annual
        # refresher leaves worst/average about
        # 0.625/0.770; quarterly about 0.854/0.923.
        by_h = block["by_assumed_half_life"]
        rows = by_h["half_life_months_6"][
            "by_assumed_refresher_interval"]
        for key, worst, avg in (
                ("interval_months_1", 0.945449, 0.9722),
                ("interval_months_3", 0.853553, 0.922556),
                ("interval_months_6", 0.75, 0.860674),
                ("interval_months_12", 0.625, 0.770505)):
            self.assertAlmostEqual(
                rows[key]["worst_readiness"], worst, places=5)
            self.assertAlmostEqual(
                rows[key]["average_readiness"], avg, places=5)
        # Holding the worst moment at an assumed 0.9 needs
        # at most about 0.322 x H months: annual meets it
        # under none of the assumed half-lives.
        for key, limit in (
                ("half_life_months_3", 0.965784),
                ("half_life_months_6", 1.931569),
                ("half_life_months_12", 3.863137),
                ("half_life_months_24", 7.726274)):
            self.assertAlmostEqual(
                by_h[key][
                    "max_interval_for_assumed_worst_case"
                    "_target_months"], limit, places=5)
            self.assertLess(limit, 12.0)
        # Staggering: an assumed team of 4 on an assumed
        # annual cycle keeps a freshest member at the
        # quarterly numbers without extra drills.
        by_team = block[
            "by_assumed_staggered_team_size_at_reference"]
        self.assertAlmostEqual(
            by_team["team_1"]["freshest_worst_readiness"],
            0.625, places=5)
        self.assertAlmostEqual(
            by_team["team_4"]["freshest_max_age_months"],
            3.0, places=5)
        self.assertAlmostEqual(
            by_team["team_4"]["freshest_worst_readiness"],
            0.853553, places=5)
        self.assertAlmostEqual(
            by_team["team_12"]["freshest_average_readiness"],
            0.9722, places=5)
        # The retained floor dominates the long run.
        by_floor = block[
            "by_assumed_retained_floor_at_reference"]
        for key, worst, avg in (
                ("floor_0", 0.25, 0.541011),
                ("floor_0.25", 0.4375, 0.655758),
                ("floor_0.5", 0.625, 0.770505),
                ("floor_0.75", 0.8125, 0.885253)):
            self.assertAlmostEqual(
                by_floor[key]["worst_readiness"], worst,
                places=5)
            self.assertAlmostEqual(
                by_floor[key]["average_readiness"], avg,
                places=5)
        with self.assertRaises(ValueError):
            skill_decay_sensitivity(assumed_retained_floor=1.0)
        with self.assertRaises(ValueError):
            skill_decay_sensitivity(
                assumed_half_life_months=(0.0,))
        with self.assertRaises(ValueError):
            skill_decay_sensitivity(
                assumed_staggered_team_sizes=(0,))

    def test_version_skew_ninety_percent_is_not_all(self):
        block = version_skew_sensitivity()["version_skew"]
        by_p = block[
            "by_assumed_per_site_update_probability"]
        # Assumed p = 0.9: whole fleet current p^N, so an
        # assumed fleet of 25 is all-current only about
        # 7.2% of the time, with 2.5 stale sites expected.
        rows = by_p["p_0.9"]["by_assumed_fleet_size"]
        for key, all_cur, stale in (
                ("fleet_10", 0.348678, 1.0),
                ("fleet_25", 0.07179, 2.5),
                ("fleet_50", 0.005154, 5.0),
                ("fleet_100", 0.000027, 10.0)):
            self.assertAlmostEqual(
                rows[key]["probability_all_current"],
                all_cur, places=5)
            self.assertAlmostEqual(
                rows[key]["expected_stale_sites"],
                stale, places=5)
        # Even assumed p = 0.99 leaves an assumed fleet
        # of 100 all-current only about 36.6% of the time.
        self.assertAlmostEqual(
            by_p["p_0.99"]["by_assumed_fleet_size"][
                "fleet_100"]["probability_all_current"],
            0.366032, places=5)
        # A random pair disagrees with assumed 2p(1-p).
        self.assertAlmostEqual(
            by_p["p_0.9"][
                "probability_random_pair_disagrees"],
            0.18, places=5)
        self.assertAlmostEqual(
            by_p["p_0.95"][
                "probability_random_pair_disagrees"],
            0.095, places=5)
        # The per-site bar for an assumed 0.9 all-current
        # target rises with fleet size.
        required = block[
            "required_per_site_probability_for_assumed_"
            "all_current_target"]
        for key, bar in (("fleet_10", 0.989519),
                         ("fleet_25", 0.995794),
                         ("fleet_50", 0.997895),
                         ("fleet_100", 0.998947)):
            self.assertAlmostEqual(
                required[key], bar, places=5)
        # Retries: the last site sets the clock. Assumed
        # per-round 0.5, fleet of 25: fully current after
        # assumed 5/7/10 rounds about 45.2/82.2/97.6%.
        retry = block["retry_convergence_at_reference_fleet"]
        rows = retry["p_0.5"]["by_assumed_retry_rounds"]
        for key, all_cur in (("rounds_5", 0.452161),
                             ("rounds_7", 0.821947),
                             ("rounds_10", 0.97587)):
            self.assertAlmostEqual(
                rows[key]["probability_all_current"],
                all_cur, places=5)
        self.assertAlmostEqual(
            retry["p_0.5"]["expected_rounds_to_all_current"],
            6.0053, places=3)
        self.assertAlmostEqual(
            retry["p_0.9"]["expected_rounds_to_all_current"],
            2.1779, places=3)
        with self.assertRaises(ValueError):
            version_skew_sensitivity(
                assumed_per_site_update_probabilities=(0.0,))
        with self.assertRaises(ValueError):
            version_skew_sensitivity(assumed_fleet_sizes=(0,))
        with self.assertRaises(ValueError):
            version_skew_sensitivity(
                assumed_all_current_target=1.0)

    def test_canary_rollout_only_catches_loud_defects(self):
        block = canary_rollout_sensitivity()["canary_rollout"]
        by_q = block[
            "by_assumed_manifestation_probability"]
        # Assumed q = 0.1: detection 1 - 0.9^n.
        rows = by_q["q_0.1"]["by_assumed_canary_size"]
        for key, det, exposed in (
                ("canary_1", 0.1, 90.1),
                ("canary_3", 0.271, 73.713),
                ("canary_5", 0.40951, 61.09655),
                ("canary_10", 0.651322, 41.38106),
                ("canary_25", 0.92821, 30.384235)):
            self.assertAlmostEqual(
                rows[key]["probability_detected"],
                det, places=5)
            self.assertAlmostEqual(
                rows[key]["expected_exposed_sites"],
                exposed, places=4)
        # A quiet assumed defect escapes even a large
        # canary, and 90% detection can exceed the fleet.
        self.assertAlmostEqual(
            by_q["q_0.01"]["by_assumed_canary_size"][
                "canary_25"]["probability_detected"],
            0.222179, places=5)
        for q, need90, need95 in (
                ("q_0.01", 230, 299), ("q_0.05", 45, 59),
                ("q_0.1", 22, 29), ("q_0.25", 9, 11)):
            req = by_q[q][
                "required_canary_for_assumed_"
                "detection_target"]
            self.assertEqual(req["target_0.9"], need90)
            self.assertEqual(req["target_0.95"], need95)
        # Exposure is not monotone in canary size: the
        # optimum moves with assumed q.
        for q, best, exposed in (
                ("q_0.01", 44, 79.98625),
                ("q_0.05", 30, 45.02471),
                ("q_0.1", 21, 29.6441),
                ("q_0.25", 11, 14.75893)):
            self.assertEqual(
                by_q[q]["exposure_minimising_canary_size"],
                best)
            self.assertAlmostEqual(
                by_q[q]["minimum_expected_exposed_sites"],
                exposed, places=4)
        with self.assertRaises(ValueError):
            canary_rollout_sensitivity(
                assumed_manifestation_probabilities=(0.0,))
        with self.assertRaises(ValueError):
            canary_rollout_sensitivity(
                assumed_canary_sizes=(101,))
        with self.assertRaises(ValueError):
            canary_rollout_sensitivity(
                assumed_detection_targets=(1.0,))


    def test_rollback_is_a_fleet_operation(self):
        block = rollback_sensitivity()["rollback"]
        by_rate = block[
            "by_assumed_rollback_rate_per_hour"]
        # Assumed N = 100: full revert N/r hours,
        # exposure triangle N^2/(2r) site-hours.
        for key, hours, t90, exposure in (
                ("rate_1", 100.0, 90.0, 5000.0),
                ("rate_5", 20.0, 18.0, 1000.0),
                ("rate_10", 10.0, 9.0, 500.0),
                ("rate_25", 4.0, 3.6, 200.0)):
            self.assertAlmostEqual(
                by_rate[key]["hours_to_revert_all"],
                hours, places=6)
            self.assertAlmostEqual(
                by_rate[key][
                    "hours_to_revert_90_percent"],
                t90, places=6)
            self.assertAlmostEqual(
                by_rate[key][
                    "exposure_site_hours_while_"
                    "reverting"],
                exposure, places=6)
        # Decision delay exposes the whole fleet:
        # assumed 6 h costs more than reverting at
        # assumed rate 10.
        by_delay = block["by_assumed_decision_delay"]
        for key, exposure in (
                ("delay_0.25h", 25.0), ("delay_1h", 100.0),
                ("delay_6h", 600.0), ("delay_24h", 2400.0)):
            self.assertAlmostEqual(
                by_delay[key][
                    "exposure_site_hours_before_"
                    "rollback"],
                exposure, places=6)
        self.assertGreater(
            by_delay["delay_6h"][
                "exposure_site_hours_before_rollback"],
            by_rate["rate_10"][
                "exposure_site_hours_while_reverting"])
        # The unreachable tail dominates the horizon.
        by_f = block[
            "by_assumed_unreachable_fraction"]
        for key, residual, reach_exp, resid_exp in (
                ("f_0.01", 1.0, 490.05, 168.0),
                ("f_0.05", 5.0, 451.25, 840.0),
                ("f_0.1", 10.0, 405.0, 1680.0),
                ("f_0.2", 20.0, 320.0, 3360.0)):
            self.assertAlmostEqual(
                by_f[key]["residual_exposed_sites"],
                residual, places=6)
            self.assertAlmostEqual(
                by_f[key][
                    "reachable_exposure_site_hours_"
                    "at_rate_10"],
                reach_exp, places=6)
            self.assertAlmostEqual(
                by_f[key][
                    "residual_exposure_site_hours_"
                    "over_horizon"],
                resid_exp, places=6)
        with self.assertRaises(ValueError):
            rollback_sensitivity(
                assumed_rollback_rates_per_hour=(0.0,))
        with self.assertRaises(ValueError):
            rollback_sensitivity(
                assumed_decision_delays_hours=(-1.0,))
        with self.assertRaises(ValueError):
            rollback_sensitivity(
                assumed_unreachable_fractions=(1.0,))

    def test_backup_is_not_a_restore(self):
        block = backup_restore_sensitivity()[
            "backup_restore"]
        # Moving an assumed 100 GB takes 800 Gbit / rate;
        # a full verification read doubles it.
        by_rate = block["by_assumed_restore_rate_mbit_s"]
        for key, hours in (
                ("rate_10", 22.222222), ("rate_50", 4.444444),
                ("rate_100", 2.222222), ("rate_500", 0.444444)):
            self.assertAlmostEqual(
                by_rate[key]["hours_to_restore"], hours,
                places=6)
            self.assertAlmostEqual(
                by_rate[key]["hours_to_restore_and_verify"],
                2.0 * hours, places=5)
        # The interval bounds loss: expected age is half
        # the interval, worst a full interval.
        by_interval = block["by_assumed_backup_interval"]
        for key, exp_lost, worst_lost in (
                ("interval_1h", 50.0, 100.0),
                ("interval_6h", 300.0, 600.0),
                ("interval_24h", 1200.0, 2400.0),
                ("interval_168h", 8400.0, 16800.0)):
            self.assertAlmostEqual(
                by_interval[key]["expected_updates_lost"],
                exp_lost, places=6)
            self.assertAlmostEqual(
                by_interval[key]["worst_updates_lost"],
                worst_lost, places=6)
        # Copies help only while independent; the assumed
        # common cause floors the gain.
        by_p = block["by_assumed_unusable_probability"]
        self.assertAlmostEqual(
            by_p["p_0.1"]["copies_3_all_unusable_percent"],
            0.1, places=6)
        for k, pct in ((1, 10.9), (2, 1.99), (3, 1.099),
                       (4, 1.0099)):
            self.assertAlmostEqual(
                by_p["p_0.1"][
                    f"copies_{k}_with_common_cause_percent"],
                pct, places=6)
        with self.assertRaises(ValueError):
            backup_restore_sensitivity(
                assumed_restore_rates_mbit_s=(0.0,))
        with self.assertRaises(ValueError):
            backup_restore_sensitivity(
                assumed_backup_intervals_hours=(0.0,))
        with self.assertRaises(ValueError):
            backup_restore_sensitivity(
                assumed_unusable_probabilities=(1.0,))

    def test_issued_together_expires_together(self):
        block = credential_expiry_sensitivity()[
            "credential_expiry"]
        # Renewal traffic scales as fleet x 365 / L;
        # staggering spreads the same-day cliff.
        by_lifetime = block["by_assumed_lifetime"]
        for key, per_year, per_day in (
                ("lifetime_30d", 1216.666667, 3.333333),
                ("lifetime_90d", 405.555556, 1.111111),
                ("lifetime_365d", 100.0, 0.273973),
                ("lifetime_730d", 50.0, 0.136986)):
            self.assertAlmostEqual(
                by_lifetime[key]["renewals_per_year"],
                per_year, places=6)
            self.assertAlmostEqual(
                by_lifetime[key][
                    "staggered_expiries_per_day"],
                per_day, places=6)
            self.assertEqual(
                by_lifetime[key]["same_day_batch_expiries"],
                100)
        # Capacity sets the minimum renewal lead time.
        by_capacity = block["by_assumed_renewal_capacity"]
        for key, days in (
                ("capacity_1_per_day", 100.0),
                ("capacity_5_per_day", 20.0),
                ("capacity_20_per_day", 5.0)):
            self.assertAlmostEqual(
                by_capacity[key]["days_to_renew_fleet"],
                days, places=6)
        # Retries help only inside the window, and the
        # assumed channel outage floors the gain.
        by_p = block[
            "by_assumed_renewal_success_probability"]
        for window, pct in (
                ("window_1d", 50.0), ("window_3d", 12.5),
                ("window_7d", 0.78125),
                ("window_14d", 0.006104)):
            self.assertAlmostEqual(
                by_p["p_0.5"][window][
                    "unrenewed_at_expiry_percent"],
                pct, places=6)
            self.assertAlmostEqual(
                by_p["p_0.5"][window][
                    "expected_sites_expired"],
                pct, places=6)
        self.assertAlmostEqual(
            by_p["p_0.9"]["window_3d"][
                "unrenewed_at_expiry_percent"],
            0.1, places=6)
        self.assertAlmostEqual(
            by_p["p_0.9"]["window_3d"][
                "with_channel_outage_percent"],
            1.099, places=6)
        self.assertAlmostEqual(
            by_p["p_0.9"]["window_7d"][
                "with_channel_outage_percent"],
            1.00001, places=5)
        with self.assertRaises(ValueError):
            credential_expiry_sensitivity(
                assumed_lifetimes_days=(0.0,))
        with self.assertRaises(ValueError):
            credential_expiry_sensitivity(
                assumed_renewal_capacities_per_day=(0.0,))
        with self.assertRaises(ValueError):
            credential_expiry_sensitivity(
                assumed_renewal_success_probabilities=(1.0,))

    def test_revoked_is_not_yet_distrusted(self):
        block = revocation_propagation_sensitivity()[
            "revocation_propagation"]
        # Polling delay: mean T/2, worst T.
        by_poll = block["by_assumed_poll_interval"]
        for key, mean, worst in (
                ("poll_1h", 0.5, 1.0),
                ("poll_6h", 3.0, 6.0),
                ("poll_24h", 12.0, 24.0),
                ("poll_168h", 84.0, 168.0)):
            self.assertAlmostEqual(
                by_poll[key]["mean_delay_hours"],
                mean, places=6)
            self.assertAlmostEqual(
                by_poll[key]["worst_delay_hours"],
                worst, places=6)
        # Unreachable sites keep trusting; at least one
        # is the rule, not the exception.
        by_f = block["by_assumed_unreachable_fraction"]
        for key, expected, pct in (
                ("f_0.01", 1.0, 63.396766),
                ("f_0.05", 5.0, 99.407947),
                ("f_0.1", 10.0, 99.997344),
                ("f_0.2", 20.0, 100.0)):
            self.assertAlmostEqual(
                by_f[key]["expected_sites_still_trusting"],
                expected, places=6)
            self.assertAlmostEqual(
                by_f[key]["at_least_one_trusting_percent"],
                pct, places=6)
        # A full list on a slow link rivals the poll.
        by_list = block["by_assumed_revocation_list_size"]
        for key, kb, seconds in (
                ("entries_100", 3.2, 2.56),
                ("entries_1000", 32.0, 25.6),
                ("entries_10000", 320.0, 256.0),
                ("entries_100000", 3200.0, 2560.0)):
            self.assertAlmostEqual(
                by_list[key]["size_kilobytes"],
                kb, places=6)
            self.assertAlmostEqual(
                by_list[key]["download_seconds"],
                seconds, places=6)
        # Short lifetimes cap what revocation misses.
        by_life = block["by_assumed_credential_lifetime"]
        self.assertAlmostEqual(
            by_life["lifetime_1d"][
                "worst_exposure_vs_slowest_poll_hours"],
            24.0, places=6)
        for key in ("lifetime_7d", "lifetime_30d",
                    "lifetime_90d"):
            self.assertAlmostEqual(
                by_life[key][
                    "worst_exposure_vs_slowest_poll_hours"],
                168.0, places=6)
        with self.assertRaises(ValueError):
            revocation_propagation_sensitivity(
                assumed_poll_intervals_hours=(0.0,))
        with self.assertRaises(ValueError):
            revocation_propagation_sensitivity(
                assumed_unreachable_fractions=(1.0,))
        with self.assertRaises(ValueError):
            revocation_propagation_sensitivity(
                assumed_revocation_list_entries=(0,))

    def test_one_site_compromise_reaches_whole_group(self):
        block = shared_key_blast_radius_sensitivity()[
            "shared_key_blast_radius"]
        # Sharing multiplies expected damage at the
        # same compromise rate; blast is the group.
        by_group = block["by_assumed_group_size"]
        for key, exposed, blast, days in (
                ("group_1", 1.0, 1, 0.2),
                ("group_5", 4.900995, 5, 1.0),
                ("group_10", 9.561792, 10, 2.0),
                ("group_25", 22.217864, 25, 5.0),
                ("group_100", 63.396766, 100, 20.0)):
            self.assertAlmostEqual(
                by_group[key]["expected_sites_exposed"],
                exposed, places=6)
            self.assertEqual(
                by_group[key]["conditional_blast_sites"],
                blast)
            self.assertAlmostEqual(
                by_group[key]["rekey_days"],
                days, places=6)
        # Grouping does not change whether something
        # happens, only what it costs.
        self.assertAlmostEqual(
            block["at_least_one_compromised_percent"],
            63.396766, places=6)
        by_p = block["by_assumed_compromise_probability"]
        for key, exposed, pct in (
                ("p_0.001", 0.995512, 9.520785),
                ("p_0.01", 9.561792, 63.396766),
                ("p_0.05", 40.126306, 99.407947)):
            self.assertAlmostEqual(
                by_p[key][
                    "expected_sites_exposed_reference_group"],
                exposed, places=6)
            self.assertAlmostEqual(
                by_p[key][
                    "at_least_one_compromised_percent"],
                pct, places=6)
        with self.assertRaises(ValueError):
            shared_key_blast_radius_sensitivity(
                assumed_group_sizes=(0,))
        with self.assertRaises(ValueError):
            shared_key_blast_radius_sensitivity(
                assumed_group_sizes=(101,))
        with self.assertRaises(ValueError):
            shared_key_blast_radius_sensitivity(
                assumed_compromise_probability_per_site_year=1.0)
        with self.assertRaises(ValueError):
            shared_key_blast_radius_sensitivity(
                assumed_rekey_capacity_sites_per_day=0.0)

    def test_hash_chain_without_anchor_is_rewritable(self):
        block = audit_log_anchor_window_sensitivity()[
            "audit_log_anchor_window"]
        # The rewritable window is everything since the
        # last external anchor; detection adds the
        # verification lag on top of the anchor lag.
        by_interval = block["by_assumed_anchor_interval_hours"]
        for key, max_rec, exp_rec, exp_det, max_det in (
                ("interval_1h", 416.666667, 208.333333, 12.5, 25.0),
                ("interval_6h", 2500.0, 1250.0, 15.0, 30.0),
                ("interval_24h", 10000.0, 5000.0, 24.0, 48.0),
                ("interval_168h", 70000.0, 35000.0, 96.0, 192.0)):
            self.assertAlmostEqual(
                by_interval[key]["max_records_rewritable"],
                max_rec, places=6)
            self.assertAlmostEqual(
                by_interval[key]["expected_records_rewritable"],
                exp_rec, places=6)
            self.assertAlmostEqual(
                by_interval[key]["expected_hours_to_detection"],
                exp_det, places=6)
            self.assertAlmostEqual(
                by_interval[key]["max_hours_to_detection"],
                max_det, places=6)
        # Missed anchors stretch the gap geometrically.
        by_missed = block[
            "by_assumed_missed_anchor_probability"]
        for key, gap, two, three in (
                ("q_0", 24.0, 0.0, 0.0),
                ("q_0.01", 24.242424, 1.0, 0.01),
                ("q_0.1", 26.666667, 10.0, 1.0),
                ("q_0.5", 48.0, 50.0, 25.0)):
            self.assertAlmostEqual(
                by_missed[key][
                    "expected_hours_between_successful_anchors"],
                gap, places=6)
            self.assertAlmostEqual(
                by_missed[key][
                    "gap_at_least_two_intervals_percent"],
                two, places=6)
            self.assertAlmostEqual(
                by_missed[key][
                    "gap_at_least_three_intervals_percent"],
                three, places=6)
        # Independent witnesses make erasure hard;
        # one witness is a single point of failure.
        by_witness = block["by_assumed_witness_count"]
        for key, retains in (
                ("witnesses_1", 90.0),
                ("witnesses_2", 99.0),
                ("witnesses_3", 99.9),
                ("witnesses_5", 99.999)):
            self.assertAlmostEqual(
                by_witness[key][
                    "at_least_one_retains_original_percent"],
                retains, places=6)
        with self.assertRaises(ValueError):
            audit_log_anchor_window_sensitivity(
                assumed_anchor_intervals_hours=(0.0,))
        with self.assertRaises(ValueError):
            audit_log_anchor_window_sensitivity(
                assumed_missed_anchor_probabilities=(1.0,))
        with self.assertRaises(ValueError):
            audit_log_anchor_window_sensitivity(
                assumed_witness_counts=(0,))
        with self.assertRaises(ValueError):
            audit_log_anchor_window_sensitivity(
                assumed_records_per_day=0.0)

    def test_quorum_threshold_trades_safety_for_availability(self):
        block = quorum_threshold_sensitivity()[
            "quorum_threshold"]
        by_quorum = block["by_assumed_quorum"]
        # Raising m buys safety with availability, exactly.
        for key, avail, reach, hours in (
                ("2_of_5", 99.954, 2.25925, 0.45),
                ("3_of_5", 99.144, 0.115813, 0.783333),
                ("4_of_5", 91.854, 0.003, 1.283333),
                ("5_of_5", 59.049, 0.000031, 2.283333),
                ("2_of_3", 97.2, 0.725, 0.833333),
                ("4_of_7", 99.7272, 0.019358, 0.759524)):
            self.assertAlmostEqual(
                by_quorum[key]["quorum_available_percent"],
                avail, places=6)
            self.assertAlmostEqual(
                by_quorum[key][
                    "attacker_reaches_quorum_percent"],
                reach, places=6)
            self.assertAlmostEqual(
                by_quorum[key]["expected_hours_to_assemble"],
                hours, places=6)
        # More holders at a similar fraction help both
        # sides: 4-of-7 beats 3-of-5 on both numbers.
        self.assertGreater(
            by_quorum["4_of_7"]["quorum_available_percent"],
            by_quorum["3_of_5"]["quorum_available_percent"])
        self.assertLess(
            by_quorum["4_of_7"][
                "attacker_reaches_quorum_percent"],
            by_quorum["3_of_5"][
                "attacker_reaches_quorum_percent"])
        # Common cause floors/caps both sides.
        ref = block["reference_3_of_5_with_common_cause"]
        self.assertAlmostEqual(
            ref["available_percent_capped_by_common_outage"],
            98.15256, places=6)
        self.assertAlmostEqual(
            ref["attacker_percent_floored_by_common_cause"],
            1.114654, places=6)
        with self.assertRaises(ValueError):
            quorum_threshold_sensitivity(
                assumed_holder_counts=(0,))
        with self.assertRaises(ValueError):
            quorum_threshold_sensitivity(
                assumed_holder_availability=0.0)
        with self.assertRaises(ValueError):
            quorum_threshold_sensitivity(
                assumed_holder_compromise_probability=1.0)
        with self.assertRaises(ValueError):
            quorum_threshold_sensitivity(
                assumed_response_mean_hours=0.0)

    def test_delayed_action_timelock_buys_veto_window(self):
        block = delayed_action_timelock_sensitivity()[
            "delayed_action_timelock"]
        by_delay = block["by_assumed_delay"]
        # Detection rises with delay; blocking caps at
        # the assumed veto success; emergency in-time
        # falls with the same delay.
        for key, detected, blocked, in_time in (
                ("0_h", 0.0, 0.0, 100.0),
                ("1_h", 39.346934, 35.412241, 84.648172),
                ("4_h", 86.466472, 77.819825, 51.341712),
                ("12_h", 99.752125, 89.776912, 13.533528),
                ("24_h", 99.999386, 89.999447, 1.831564)):
            self.assertAlmostEqual(
                by_delay[key][
                    "detected_before_effect_percent"],
                detected, places=6)
            self.assertAlmostEqual(
                by_delay[key]["blocked_percent"],
                blocked, places=6)
            self.assertAlmostEqual(
                by_delay[key][
                    "emergency_still_in_time_percent"],
                in_time, places=6)
        # No delay removes the veto-failure floor.
        self.assertAlmostEqual(
            by_delay["72_h"]["attacker_succeeds_percent"],
            10.0, places=6)
        self.assertAlmostEqual(
            block["delay_hours_for_90_percent_detection"],
            4.60517, places=6)
        self.assertAlmostEqual(
            block["delay_hours_for_99_percent_detection"],
            9.21034, places=6)
        # Serialised retries multiply calendar time.
        self.assertAlmostEqual(
            by_delay["4_h"][
                "expected_serial_attacker_calendar_hours"],
            18.034122, places=6)
        self.assertAlmostEqual(
            by_delay["24_h"][
                "expected_serial_attacker_calendar_hours"],
            239.986729, places=6)
        # Detection speed dominates delay length.
        by_mean = block[
            "blocked_percent_at_assumed_24h_by_"
            "detection_mean"]
        self.assertAlmostEqual(by_mean["8_h"], 85.519164,
                               places=6)
        self.assertAlmostEqual(by_mean["24_h"], 56.89085,
                               places=6)
        with self.assertRaises(ValueError):
            delayed_action_timelock_sensitivity(
                assumed_delays_hours=(-1.0,))
        with self.assertRaises(ValueError):
            delayed_action_timelock_sensitivity(
                assumed_detection_mean_hours=0.0)
        with self.assertRaises(ValueError):
            delayed_action_timelock_sensitivity(
                assumed_veto_success_given_detection=1.1)
        with self.assertRaises(ValueError):
            delayed_action_timelock_sensitivity(
                assumed_emergency_deadline_mean_hours=0.0)

    def test_break_glass_exception_is_also_attack_path(self):
        block = break_glass_exception_sensitivity()[
            "break_glass_exception"]
        by_p = block[
            "by_assumed_attacker_invocation_probability"]
        for key, plain, reversed_ in (
                ("0", 10.0, 10.0), ("0.01", 10.9, 10.14),
                ("0.05", 14.5, 10.7), ("0.1", 19.0, 11.4),
                ("0.25", 32.5, 13.5), ("0.5", 55.0, 17.0),
                ("1", 100.0, 24.0)):
            self.assertAlmostEqual(by_p[key][
                "attacker_success_without_reversal_percent"],
                plain, places=6)
            self.assertAlmostEqual(by_p[key][
                "attacker_success_with_reversal_percent"],
                reversed_, places=6)
        self.assertAlmostEqual(
            block["assumed_overall_reversal_share"], 0.76,
            places=6)
        self.assertAlmostEqual(block[
            "invocation_probability_doubling_success_"
            "without_reversal"], 0.111111, places=6)
        self.assertAlmostEqual(block[
            "invocation_probability_doubling_success_"
            "with_reversal"], 0.714286, places=6)
        legit = block["emergency_in_time_percent_by_"
                      "assumed_legitimate_invocation"]
        self.assertAlmostEqual(legit["0.9"], 89.283156,
                               places=6)
        self.assertAlmostEqual(legit["1"], 99.0, places=6)
        window = block["misuse_percent_by_assumed_"
                       "grant_window"]
        self.assertAlmostEqual(window["1_h"], 0.995017,
                               places=6)
        self.assertAlmostEqual(window["72_h"], 51.324774,
                               places=6)
        scope = block["exposure_site_hours_by_assumed_"
                      "scope_share"]
        self.assertAlmostEqual(scope["1"], 400.0, places=6)
        self.assertAlmostEqual(scope["0.01"], 4.0, places=6)
        with self.assertRaises(ValueError):
            break_glass_exception_sensitivity(
                assumed_bypass_invocation_probabilities=(1.1,))
        with self.assertRaises(ValueError):
            break_glass_exception_sensitivity(
                assumed_timelock_blocked_share=-0.1)
        with self.assertRaises(ValueError):
            break_glass_exception_sensitivity(
                assumed_misuse_hazard_per_hour=-0.01)
        with self.assertRaises(ValueError):
            break_glass_exception_sensitivity(
                assumed_fleet_sites=0.0)

    def test_audit_sampling_clean_sample_only_bounds(self):
        block = audit_sampling_sensitivity()["audit_sampling"]
        by_k = block[
            "detection_percent_by_assumed_defective_count"]
        self.assertAlmostEqual(by_k["10"]["sample_30"],
                               26.360811, places=5)
        self.assertAlmostEqual(by_k["10"]["sample_100"],
                               65.307229, places=5)
        self.assertAlmostEqual(by_k["10"]["sample_300"],
                               97.229617, places=5)
        self.assertAlmostEqual(by_k["1"]["sample_100"], 10.0,
                               places=6)
        self.assertAlmostEqual(by_k["50"]["sample_60"],
                               95.819, places=3)
        self.assertAlmostEqual(by_k["100"]["sample_30"],
                               95.965, places=3)
        required = block[
            "sample_for_95_percent_detection_by_assumed_"
            "defect_rate_binomial"]
        self.assertEqual(required["0.001"], 2995)
        self.assertEqual(required["0.01"], 299)
        self.assertEqual(required["0.05"], 59)
        zero = block["zero_found_95_percent_upper_rate_percent"]
        self.assertAlmostEqual(zero["sample_30"], 9.503,
                               places=3)
        self.assertAlmostEqual(zero["sample_300"], 0.994,
                               places=3)
        self.assertEqual(block[
            "single_defect_sample_for_95_percent_detection"],
            950)
        with self.assertRaises(ValueError):
            audit_sampling_sensitivity(assumed_population=0)
        with self.assertRaises(ValueError):
            audit_sampling_sensitivity(
                assumed_defective_counts=(1001,))
        with self.assertRaises(ValueError):
            audit_sampling_sensitivity(
                assumed_sample_sizes=(1001,))
        with self.assertRaises(ValueError):
            audit_sampling_sensitivity(
                assumed_detection_target=1.0)

    def test_segregation_of_duties_is_team_size_claim(self):
        block = segregation_of_duties_sensitivity()[
            "segregation_of_duties"]
        self_appr = block[
            "self_approval_percent_if_drawn_independently"]
        self.assertAlmostEqual(self_appr["team_2"], 50.0,
                               places=6)
        self.assertAlmostEqual(self_appr["team_5"], 20.0,
                               places=6)
        self.assertAlmostEqual(self_appr["team_20"], 5.0,
                               places=6)
        pairs = block["pair_count_by_assumed_team_size"]
        self.assertEqual(pairs["team_10"], 45)
        self.assertEqual(pairs["team_50"], 1225)
        two = block["at_least_two_dishonest_percent"]
        self.assertAlmostEqual(two["0.01"]["team_20"], 1.686,
                               places=3)
        self.assertAlmostEqual(two["0.05"]["team_50"], 72.057,
                               places=3)
        self.assertAlmostEqual(two["0.01"]["team_2"], 0.010,
                               places=3)
        meets = block["colluding_partner_meets_percent"]
        self.assertAlmostEqual(meets["team_10"]["actions_50"],
                               99.723, places=3)
        self.assertAlmostEqual(meets["team_20"]["actions_50"],
                               93.302, places=3)
        self.assertEqual(block[
            "expected_actions_to_colluding_pairing"]["team_10"],
            9)
        none_left = block["no_eligible_checker_percent"]
        self.assertAlmostEqual(none_left["team_2"], 20.0,
                               places=6)
        self.assertAlmostEqual(none_left["team_5"], 0.16,
                               places=6)
        with self.assertRaises(ValueError):
            segregation_of_duties_sensitivity(
                assumed_team_sizes=(1,))
        with self.assertRaises(ValueError):
            segregation_of_duties_sensitivity(
                assumed_dishonest_rates=(1.5,))
        with self.assertRaises(ValueError):
            segregation_of_duties_sensitivity(
                assumed_unavailable_rate=-0.1)

    def test_mandatory_leave_block_length_is_the_detector(self):
        block = mandatory_leave_rotation_sensitivity()[
            "mandatory_leave_rotation"]
        hits = block["intervention_falls_in_absence_percent"]
        self.assertAlmostEqual(
            hits["block_14_days"]["interval_14_days"], 100.0,
            places=6)
        self.assertAlmostEqual(
            hits["block_14_days"]["interval_30_days"], 46.667,
            places=3)
        self.assertAlmostEqual(
            hits["block_14_days"]["interval_90_days"], 15.556,
            places=3)
        self.assertAlmostEqual(
            hits["block_5_days"]["interval_7_days"], 71.429,
            places=3)
        split = block["split_absence_hit_percent"]
        self.assertAlmostEqual(split["blocks_1"], 66.667,
                               places=3)
        self.assertAlmostEqual(split["blocks_4"], 51.775,
                               places=3)
        self.assertAlmostEqual(split["blocks_20"], 49.238,
                               places=3)
        detect = block[
            "detection_percent_reference_block_14_interval_30"]
        self.assertAlmostEqual(detect["0.8"], 37.333, places=3)
        remote = block[
            "exposure_percent_by_retained_remote_access"]
        self.assertAlmostEqual(remote["0.9"], 4.667, places=3)
        self.assertAlmostEqual(remote["1"], 0.0, places=6)
        survive = block["scheme_survives_past_12_months_percent"]
        self.assertAlmostEqual(
            survive["rotation_12_months"], 0.0, places=6)
        self.assertAlmostEqual(
            survive["rotation_60_months"], 80.0, places=6)
        self.assertAlmostEqual(
            block["absence_share_of_year_percent"][
                "block_14_days"], 3.836, places=3)
        with self.assertRaises(ValueError):
            mandatory_leave_rotation_sensitivity(
                assumed_leave_blocks_days=(0,))
        with self.assertRaises(ValueError):
            mandatory_leave_rotation_sensitivity(
                assumed_remote_access_rates=(1.5,))
        with self.assertRaises(ValueError):
            mandatory_leave_rotation_sensitivity(
                assumed_rotation_months=(-6,))


    def test_anonymous_reporting_set_is_the_claim(self):
        block = anonymous_reporting_sensitivity()[
            "anonymous_reporting"]
        guess = block["random_guess_percent_by_knowers"]
        self.assertAlmostEqual(guess["knowers_3"], 33.333, places=3)
        self.assertAlmostEqual(guess["knowers_20"], 5.0, places=6)
        self.assertAlmostEqual(
            block["anonymity_entropy_bits_by_knowers"]["knowers_20"],
            4.322, places=3)
        details = block["guess_percent_by_details_reference_knowers"]
        self.assertAlmostEqual(details["details_0"], 5.0, places=6)
        self.assertAlmostEqual(details["details_3"], 40.0, places=6)
        self.assertAlmostEqual(details["details_5"], 100.0, places=6)
        self.assertAlmostEqual(
            block["guess_percent_by_subset_fraction"]["0.1"], 50.0,
            places=6)
        self.assertAlmostEqual(
            block["guess_percent_by_intersecting_reports"]["reports_3"],
            16.0, places=6)
        pooled = block["pooled_guess_percent_by_batch_units"]
        self.assertAlmostEqual(pooled["units_1"], 20.0, places=6)
        self.assertAlmostEqual(pooled["units_20"], 1.0, places=6)
        self.assertAlmostEqual(
            block["expected_first_reporter_wait_months_by_batch"][
                "batch_10"], 4.5, places=6)
        self.assertEqual(block["minimum_knowers_for_guess_ceiling"][
            "5_percent"], 20)
        self.assertEqual(block["detail_budget_keeping_set_at_least_10"][
            "knowers_50"], 2)
        with self.assertRaises(ValueError):
            anonymous_reporting_sensitivity(assumed_knower_counts=(0,))
        with self.assertRaises(ValueError):
            anonymous_reporting_sensitivity(
                assumed_subset_fractions=(0.0,))
        with self.assertRaises(ValueError):
            anonymous_reporting_sensitivity(
                assumed_pooled_reports_per_month=0)

    def test_cooling_off_knowledge_decays_favour_does_not(self):
        block = cooling_off_revolving_door_sensitivity()[
            "cooling_off_revolving_door"]
        rem = block[
            "knowledge_remaining_percent_by_half_life_and_months"]
        self.assertAlmostEqual(
            rem["half_life_6"]["months_12"], 25.0, places=6)
        self.assertAlmostEqual(
            rem["half_life_12"]["months_12"], 50.0, places=6)
        self.assertAlmostEqual(
            rem["half_life_3"]["months_12"], 6.25, places=6)
        self.assertAlmostEqual(
            rem["half_life_6"]["months_36"], 1.5625, places=6)
        ceil = block["months_to_knowledge_ceiling_by_half_life"]
        self.assertAlmostEqual(
            ceil["half_life_6"]["10_percent"], 19.932, places=3)
        self.assertAlmostEqual(
            ceil["half_life_12"]["1_percent"], 79.726, places=3)
        contract = block[
            "contract_term_remaining_percent_by_cooling"]
        self.assertAlmostEqual(contract["months_12"], 80.0, places=6)
        self.assertAlmostEqual(contract["months_24"], 60.0, places=6)
        conflict = block[
            "at_least_one_conflicted_decision_percent"]
        self.assertAlmostEqual(
            conflict["p_0.01"]["decisions_100"], 63.397, places=3)
        self.assertAlmostEqual(
            conflict["p_0.05"]["decisions_20"], 64.151, places=3)
        self.assertAlmostEqual(
            block["residual_route_percent_by_scope_coverage"]["0.8"],
            20.0, places=6)
        self.assertAlmostEqual(
            block["combined_residual_percent_12_months_by_scope"][
                "0.8"], 5.0, places=6)
        with self.assertRaises(ValueError):
            cooling_off_revolving_door_sensitivity(
                assumed_half_lives_months=(0.0,))
        with self.assertRaises(ValueError):
            cooling_off_revolving_door_sensitivity(
                assumed_scope_coverage_fractions=(1.5,))
        with self.assertRaises(ValueError):
            cooling_off_revolving_door_sensitivity(
                assumed_contract_months=0)


    def test_single_bid_competition_is_effective_bidders(self):
        block = single_bid_competition_sensitivity()[
            "single_bid_competition"]
        exp = block["expected_lowest_bid_percent_by_bidder_count"]
        self.assertAlmostEqual(exp["bidders_1"], 50.0, places=6)
        self.assertAlmostEqual(exp["bidders_5"], 16.667, places=3)
        self.assertAlmostEqual(exp["bidders_10"], 9.091, places=3)
        above = block["lowest_bid_above_threshold_percent"]
        self.assertAlmostEqual(
            above["threshold_30"]["bidders_1"], 70.0, places=6)
        self.assertAlmostEqual(
            above["threshold_50"]["bidders_5"], 3.125, places=6)
        tail = block[
            "zero_or_one_bid_percent_by_invited_and_participation"]
        self.assertAlmostEqual(tail["p_0.2"]["invited_5"], 73.728,
                               places=3)
        self.assertAlmostEqual(tail["p_0.3"]["invited_10"], 14.931,
                               places=3)
        self.assertAlmostEqual(tail["p_0.5"]["invited_20"], 0.002,
                               places=3)
        spec = block[
            "expected_lowest_bid_percent_by_spec_exclusion"]
        self.assertAlmostEqual(spec["0"], 4.762, places=3)
        self.assertAlmostEqual(spec["0.8"], 20.0, places=6)
        self.assertAlmostEqual(spec["0.95"], 50.0, places=6)
        ring = block[
            "expected_lowest_bid_premium_percent_by_ring_size"]
        self.assertAlmostEqual(ring["ring_5"], 57.143, places=3)
        self.assertAlmostEqual(ring["ring_10"], 450.0, places=6)
        need = block[
            "minimum_effective_bidders_for_expected_minimum_target"]
        self.assertEqual(need["10_percent"], 9)
        self.assertEqual(need["5_percent"], 19)
        with self.assertRaises(ValueError):
            single_bid_competition_sensitivity(
                assumed_bidder_counts=(0,))
        with self.assertRaises(ValueError):
            single_bid_competition_sensitivity(
                assumed_ring_sizes=(11,))
        with self.assertRaises(ValueError):
            single_bid_competition_sensitivity(
                assumed_spec_exclusion_fractions=(1.5,))



    def test_contract_amendment_cap_base_is_the_control(self):
        block = contract_amendment_creep_sensitivity()[
            "contract_amendment_creep"]
        comp = block[
            "cumulative_percent_of_original_compounded_on_current"]
        self.assertAlmostEqual(
            comp["0.1"]["amendments_3"], 33.1, places=6)
        self.assertAlmostEqual(
            comp["0.1"]["amendments_10"], 159.374, places=3)
        self.assertAlmostEqual(
            comp["0.25"]["amendments_4"], 144.141, places=3)
        add = block[
            "cumulative_percent_of_original_additive_on_original"]
        self.assertAlmostEqual(
            add["0.1"]["amendments_10"], 100.0, places=6)
        exceed = block["amendments_to_exceed_cap"]
        self.assertEqual(exceed["cap_0.25"]["0.05"], 5)
        self.assertEqual(exceed["cap_0.5"]["0.1"], 5)
        self.assertEqual(exceed["cap_1"]["0.05"], 15)
        final = block[
            "final_percent_of_honest_price_by_lowball_and_recovery"]
        self.assertAlmostEqual(
            final["discount_0.2"]["recovery_0.25"], 100.0,
            places=6)
        self.assertAlmostEqual(
            final["discount_0.3"]["recovery_0.5"], 105.0,
            places=6)
        self.assertAlmostEqual(
            block["breakeven_amendment_percent_of_bid"][
                "discount_0.4"], 66.667, places=3)
        self.assertAlmostEqual(
            block["unit_price_increase_percent_by_quantity_cut"][
                "0.25"], 33.333, places=3)
        creep = block["at_least_one_scope_creep_percent"]
        self.assertAlmostEqual(
            creep["q_0.1"]["amendments_10"], 65.132, places=3)
        self.assertAlmostEqual(
            creep["q_0.2"]["amendments_20"], 98.847, places=3)
        with self.assertRaises(ValueError):
            contract_amendment_creep_sensitivity(
                assumed_lowball_discounts=(1.0,))
        with self.assertRaises(ValueError):
            contract_amendment_creep_sensitivity(
                assumed_quantity_cuts=(1.0,))
        with self.assertRaises(ValueError):
            contract_amendment_creep_sensitivity(
                assumed_amendment_counts=(0,))

    def test_performance_bond_fraction_is_not_coverage(self):
        block = performance_bond_sensitivity()[
            "performance_bond"]
        cov = block["coverage_percent_of_loss"]
        self.assertAlmostEqual(
            cov["loss_0.25"]["bond_0.1"], 40.0, places=6)
        self.assertAlmostEqual(
            cov["loss_1"]["bond_0.5"], 50.0, places=6)
        self.assertAlmostEqual(
            block["shortfall_percent_of_contract"][
                "loss_0.5"]["bond_0.1"], 40.0, places=6)
        self.assertAlmostEqual(
            block["premium_percent_of_contract"][
                "rate_0.02"]["bond_0.3"], 0.6, places=6)
        be = block["breakeven_default_probability_percent"][
            "rate_0.02"]
        self.assertAlmostEqual(
            be["loss_0.5"]["bond_0.5"], 2.0, places=6)
        self.assertAlmostEqual(
            be["loss_0.1"]["bond_0.5"], 10.0, places=6)
        self.assertAlmostEqual(
            block["expected_payout_percent_of_contract"][
                "p_0.05"]["loss_0.5"]["bond_0.2"], 1.0,
            places=6)
        self.assertAlmostEqual(
            block["effective_percent_of_nominal_bond_"
                  "after_nonpayment"]["q_0.2"], 80.0,
            places=6)
        self.assertAlmostEqual(
            block["expires_before_discovery_percent"][
                "mean_2"]["term_2"], 36.788, places=3)
        self.assertAlmostEqual(
            block["surety_capacity_exceeded_percent"][
                "contracts_25"]["capacity_0.1"], 12.711,
            places=3)
        self.assertAlmostEqual(
            block["expected_unpaid_claims"][
                "contracts_25"]["capacity_0.1"], 0.170,
            places=3)
        with self.assertRaises(ValueError):
            performance_bond_sensitivity(
                assumed_bond_fractions=(0.0,))
        with self.assertRaises(ValueError):
            performance_bond_sensitivity(
                assumed_completion_loss_fractions=(0.0,))
        with self.assertRaises(ValueError):
            performance_bond_sensitivity(
                assumed_portfolio_default_probability=1.5)

    def test_liquidated_damages_cap_switches_deterrence_off(self):
        block = liquidated_damages_sensitivity()[
            "liquidated_damages"]
        self.assertAlmostEqual(
            block["days_to_cap"]["cap_0.1"]["rate_0.005"],
            20.0, places=6)
        self.assertAlmostEqual(
            block["days_to_cap"]["cap_0.1"]["rate_0.001"],
            100.0, places=6)
        pen = block["penalty_percent_of_contract"][
            "cap_0.1"]["rate_0.005"]
        self.assertAlmostEqual(pen["delay_7"], 3.5, places=6)
        self.assertAlmostEqual(pen["delay_30"], 10.0, places=6)
        self.assertAlmostEqual(pen["delay_365"], 10.0, places=6)
        self.assertAlmostEqual(
            block["expected_penalty_percent_of_contract"][
                "mean_30"]["cap_0.1"]["rate_0.005"],
            7.299, places=3)
        self.assertAlmostEqual(
            block["cap_binds_percent"]["mean_30"][
                "cap_0.1"]["rate_0.005"], 51.342, places=3)
        cov = block["coverage_percent_of_buyer_loss"][
            "loss_rate_0.005"]
        self.assertAlmostEqual(cov["delay_30"], 66.667, places=3)
        self.assertAlmostEqual(cov["delay_365"], 5.479, places=3)
        net = block["net_gain_from_delay_percent_of_contract"][
            "saving_0.0025"]
        self.assertAlmostEqual(net["delay_30"], -2.5, places=6)
        self.assertAlmostEqual(net["delay_90"], 12.5, places=6)
        self.assertAlmostEqual(
            block["effective_daily_rate_percent"]["q_0.25"],
            0.125, places=6)
        with self.assertRaises(ValueError):
            liquidated_damages_sensitivity(
                assumed_daily_rates=(0.0,))
        with self.assertRaises(ValueError):
            liquidated_damages_sensitivity(
                assumed_caps=(0.0,))
        with self.assertRaises(ValueError):
            liquidated_damages_sensitivity(
                assumed_enforcement_probabilities=(1.5,))

    def test_advance_payment_paid_ahead_of_value(self):
        block = advance_payment_exposure_sensitivity()[
            "advance_payment_exposure"]
        exp = block["exposure_percent_of_contract"][
            "advance_0.2"]
        self.assertAlmostEqual(exp["progress_0"], 20.0,
                               places=6)
        self.assertAlmostEqual(exp["progress_0.5"], 10.0,
                               places=6)
        self.assertAlmostEqual(exp["progress_0.9"], 2.0,
                               places=6)
        self.assertAlmostEqual(exp["progress_1"], 0.0,
                               places=6)
        self.assertAlmostEqual(
            block["fully_recovered_at_progress_percent"][
                "k_2"], 50.0, places=6)
        self.assertAlmostEqual(
            block["exposure_with_recovery_factor_percent"][
                "k_2"]["progress_0.25"], 10.0, places=6)
        self.assertAlmostEqual(
            block["loss_on_default_percent_of_contract"][
                "recovery_0.25"]["progress_0"], 15.0,
            places=6)
        self.assertAlmostEqual(
            block["expected_loss_percent_uniform_timing"][
                "p_0.05"]["recovery_0.25"], 0.375, places=6)
        self.assertAlmostEqual(
            block["expected_loss_percent_at_start"][
                "p_0.05"]["recovery_0.25"], 0.75, places=6)
        self.assertAlmostEqual(
            block["financing_value_percent_of_contract"][
                "advance_0.2"]["rate_0.1"]["years_2"], 2.0,
            places=6)
        self.assertAlmostEqual(
            block["net_zero_at_progress_percent"][
                "retention_0.05"], 80.0, places=6)
        self.assertAlmostEqual(
            block["net_position_percent_of_contract"][
                "retention_0.1"]["progress_0.5"], 5.0,
            places=6)
        with self.assertRaises(ValueError):
            advance_payment_exposure_sensitivity(
                assumed_advance_fractions=(0.0,))
        with self.assertRaises(ValueError):
            advance_payment_exposure_sensitivity(
                assumed_progress_fractions=(1.5,))
        with self.assertRaises(ValueError):
            advance_payment_exposure_sensitivity(
                assumed_recovery_factors=(0.0,))

    def test_price_indexation_index_is_not_cost(self):
        block = price_indexation_mismatch_sensitivity()[
            "price_indexation_mismatch"]
        margin = block["margin_percent_of_current_price"]
        self.assertAlmostEqual(margin["years_0"], 10.0,
                               places=6)
        self.assertAlmostEqual(margin["years_3"], 2.063207,
                               places=5)
        self.assertLess(margin["years_4"], 0.0)
        be = block["break_even_years"]["cost_share_0.9"]
        self.assertAlmostEqual(
            be["cost_growth_0.08"]["index_growth_0.05"],
            3.740051, places=5)
        self.assertAlmostEqual(
            be["cost_growth_0.05"]["index_growth_0"],
            2.159462, places=5)
        self.assertIsNone(
            be["cost_growth_0.08"]["index_growth_0.08"])
        self.assertAlmostEqual(
            block["lag_shortfall_percent"][
                "index_growth_0.08"]["lag_months_12"],
            7.407407, places=5)
        self.assertAlmostEqual(
            block["cap_shortfall_percent"]["cap_0.05"][
                "years_5"], 13.138421, places=5)
        self.assertAlmostEqual(
            block["basket_cost_growth_percent"], 8.0,
            places=6)
        self.assertAlmostEqual(
            block["basket_index_growth_percent"], 5.0,
            places=6)
        fx = block["fx_shock_margin_percent_of_price"][
            "imported_share_0.4"]
        self.assertAlmostEqual(fx["depreciation_0.2"], 2.8,
                               places=6)
        self.assertAlmostEqual(fx["depreciation_0.3"], -0.8,
                               places=6)
        self.assertAlmostEqual(
            block["fx_break_even_depreciation_percent"][
                "imported_share_0.4"], 27.777778, places=5)
        self.assertAlmostEqual(
            block["windfall_margin_percent_of_current_price"][
                "years_5"], 21.824579, places=5)
        with self.assertRaises(ValueError):
            price_indexation_mismatch_sensitivity(
                assumed_cost_shares=(1.0,))
        with self.assertRaises(ValueError):
            price_indexation_mismatch_sensitivity(
                assumed_cost_weights=(0.5, 0.3, 0.3))
        with self.assertRaises(ValueError):
            price_indexation_mismatch_sensitivity(
                assumed_lag_months=(-1.0,))

    def test_performance_payment_cap_is_the_incentive(self):
        block = performance_payment_deduction_sensitivity()[
            "performance_payment_deduction"]
        ded = block["deduction_percent_of_payment"]
        self.assertAlmostEqual(ded["shortfall_pp_0"], 0.0,
                               places=6)
        self.assertAlmostEqual(ded["shortfall_pp_2"], 4.0,
                               places=6)
        self.assertAlmostEqual(ded["shortfall_pp_5"], 10.0,
                               places=6)
        # cap binds: worse service, same deduction
        self.assertAlmostEqual(ded["shortfall_pp_7.5"], 15.0,
                               places=6)
        self.assertAlmostEqual(ded["shortfall_pp_20"], 15.0,
                               places=6)
        sat = block["saturation_shortfall_pp"]
        self.assertAlmostEqual(sat["cap_15"]["rate_2"], 7.5,
                               places=6)
        self.assertAlmostEqual(sat["cap_15"]["rate_5"], 3.0,
                               places=6)
        db = block[
            "deduction_with_deadband_percent_of_payment"]
        self.assertAlmostEqual(db["shortfall_pp_0.5"], 0.0,
                               places=6)
        self.assertAlmostEqual(db["shortfall_pp_5"], 9.0,
                               places=6)
        false_ded = block[
            "expected_false_deduction_percent_of_payment"]
        self.assertAlmostEqual(false_ded["sigma_pp_0.5"],
                               0.398942, places=5)
        self.assertAlmostEqual(
            block["p95_false_deduction_percent_of_payment"][
                "sigma_pp_0.5"], 1.644854, places=5)
        window = block[
            "window_expected_false_deduction_percent"]
        self.assertAlmostEqual(window["months_12"],
                               0.115165, places=5)
        self.assertLess(window["months_12"],
                        window["months_1"])
        margin = block["deduction_as_percent_of_margin"]
        self.assertAlmostEqual(margin["shortfall_pp_5"],
                               100.0, places=6)
        self.assertAlmostEqual(margin["shortfall_pp_7.5"],
                               150.0, places=6)
        self.assertAlmostEqual(
            block["any_kpi_deducts_percent_of_periods"][
                "kpis_5"], 67.232, places=5)
        self.assertAlmostEqual(
            block["stacked_cap_percent_of_payment"][
                "kpis_5"], 75.0, places=6)
        with self.assertRaises(ValueError):
            performance_payment_deduction_sensitivity(
                assumed_deduction_rates=(0.0,))
        with self.assertRaises(ValueError):
            performance_payment_deduction_sensitivity(
                assumed_caps_percent=(0.0,))
        with self.assertRaises(ValueError):
            performance_payment_deduction_sensitivity(
                assumed_shortfalls_pp=(-1.0,))

    def test_retention_held_cash_is_not_coverage(self):
        block = retention_holdback_sensitivity()[
            "retention_holdback"]
        reach = block["cap_reached_at_progress_percent"]
        self.assertAlmostEqual(reach["rate_5"]["cap_5"],
                               100.0, places=6)
        self.assertAlmostEqual(reach["rate_10"]["cap_5"],
                               50.0, places=6)
        # cap above the rate is never reached
        self.assertIsNone(reach["rate_2.5"]["cap_5"])
        self.assertAlmostEqual(
            block["max_retained_percent_of_contract"]
            ["rate_2.5"]["cap_5"], 2.5, places=6)
        fin = block["financing_cost_percent_of_contract"]
        self.assertAlmostEqual(fin["retained_5"]["years_1"],
                               0.5, places=6)
        self.assertAlmostEqual(fin["retained_5"]["years_2"],
                               1.05, places=6)
        self.assertAlmostEqual(fin["retained_10"]["years_2"],
                               2.1, places=6)
        full = block["balance_percent_years_full_release"]
        half = block["balance_percent_years_half_release"]
        self.assertAlmostEqual(full["defect_years_1"], 10.0,
                               places=6)
        self.assertAlmostEqual(full["defect_years_2"], 15.0,
                               places=6)
        self.assertAlmostEqual(half["defect_years_2"], 10.0,
                               places=6)
        exceed = block["defect_exceeds_retention_percent"]
        self.assertAlmostEqual(
            exceed["mean_3"]["retained_5"], 18.888, places=3)
        uncovered = block["expected_uncovered_defect_percent"]
        self.assertAlmostEqual(
            uncovered["mean_3"]["retained_5"], 0.567, places=3)
        self.assertLess(uncovered["mean_3"]["retained_10"],
                        uncovered["mean_3"]["retained_2.5"])
        after = block["discovered_after_release_percent"]
        self.assertAlmostEqual(
            after["latency_mean_2"]["release_years_1"],
            60.653, places=3)
        self.assertAlmostEqual(
            after["latency_mean_2"]["release_years_5"],
            8.209, places=3)
        eff = block[
            "effective_expected_covered_defect_percent"]
        self.assertAlmostEqual(eff["release_years_1"],
                               0.957, places=3)
        self.assertAlmostEqual(eff["release_years_5"],
                               2.234, places=3)
        self.assertLess(eff["release_years_5"], 3.0)
        margin = block["retention_as_percent_of_margin"]
        self.assertAlmostEqual(margin["retained_5"], 50.0,
                               places=6)
        self.assertAlmostEqual(margin["retained_10"], 100.0,
                               places=6)
        delay = block[
            "release_delay_cost_percent_of_contract"]
        self.assertAlmostEqual(delay["months_12"], 0.5,
                               places=6)
        with self.assertRaises(ValueError):
            retention_holdback_sensitivity(
                assumed_retention_rates_percent=(0.0,))
        with self.assertRaises(ValueError):
            retention_holdback_sensitivity(
                assumed_caps_percent=(0.0,))
        with self.assertRaises(ValueError):
            retention_holdback_sensitivity(
                assumed_defect_cost_means_percent=(0.0,))

    def test_termination_exit_clause_is_not_continuity(self):
        block = termination_transition_sensitivity()[
            "termination_transition"]
        ready = block["replacement_ready_percent"]
        self.assertAlmostEqual(
            ready["lead_mean_12"]["notice_months_6"],
            39.347, places=3)
        self.assertAlmostEqual(
            ready["lead_mean_12"]["notice_months_24"],
            86.466, places=3)
        gap = block["expected_gap_months"]
        self.assertAlmostEqual(
            gap["lead_mean_12"]["notice_months_3"],
            9.346, places=3)
        self.assertAlmostEqual(
            gap["lead_mean_18"]["notice_months_24"],
            4.745, places=3)
        self.assertGreater(
            gap["lead_mean_18"]["notice_months_24"], 0.0)
        staff = block["key_staff_remaining_percent"]
        self.assertAlmostEqual(
            staff["attrition_5"]["months_12"],
            54.036, places=3)
        self.assertAlmostEqual(
            staff["attrition_10"]["months_12"],
            28.243, places=3)
        unam = block["unamortized_capital_percent"]
        self.assertAlmostEqual(
            unam["term_years_10"]["exit_year_2"],
            80.0, places=6)
        self.assertAlmostEqual(
            unam["term_years_20"]["exit_year_5"],
            75.0, places=6)
        self.assertAlmostEqual(
            unam["term_years_5"]["exit_year_5"],
            0.0, places=6)
        hand = block["handover_complete_percent"]
        self.assertAlmostEqual(
            hand["items_200"]["missing_1"],
            13.398, places=3)
        self.assertAlmostEqual(
            hand["items_1000"]["missing_0.1"],
            36.770, places=3)
        self.assertAlmostEqual(
            block["expected_missing_items"]
            ["items_200"]["missing_1"], 2.0, places=6)
        dual = block[
            "dual_running_cost_percent_of_service_year"]
        self.assertAlmostEqual(
            dual["overlap_months_6"], 50.0, places=6)
        with self.assertRaises(ValueError):
            termination_transition_sensitivity(
                assumed_replacement_lead_means_months=(0.0,))
        with self.assertRaises(ValueError):
            termination_transition_sensitivity(
                assumed_staff_attrition_percent_month=(100.0,))
        with self.assertRaises(ValueError):
            termination_transition_sensitivity(
                assumed_contract_terms_years=(0.0,))

    def test_escrow_sealed_box_is_not_a_rebuild(self):
        block = escrow_deposit_sensitivity()["escrow_deposit"]
        missing = block["expected_missing_releases"]
        self.assertAlmostEqual(
            missing["interval_months_6"]
            ["releases_per_month_2"], 6.0, places=6)
        self.assertAlmostEqual(
            missing["interval_months_12"]
            ["releases_per_month_2"], 12.0, places=6)
        self.assertAlmostEqual(
            block["worst_missing_releases"]
            ["interval_months_12"], 24.0, places=6)
        complete = block["deposit_complete_percent"]
        self.assertAlmostEqual(
            complete["items_50"]["present_99"],
            60.501, places=3)
        self.assertAlmostEqual(
            complete["items_100"]["present_99"],
            36.603, places=3)
        self.assertAlmostEqual(
            block["expected_missing_items"]
            ["items_100"]["present_99"], 1.0, places=6)
        usable = block["usable_after_verification_percent"]
        self.assertAlmostEqual(
            usable["defective_30"]["detection_0"],
            70.0, places=6)
        self.assertAlmostEqual(
            usable["defective_30"]["detection_90"],
            97.0, places=6)
        good = block["at_least_one_good_percent"]
        self.assertAlmostEqual(
            good["defective_30"]["versions_3"],
            97.3, places=6)
        self.assertAlmostEqual(
            good["defective_50"]["versions_1"],
            50.0, places=6)
        effective = block["effective_coverage_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 58.686, places=3)
        self.assertAlmostEqual(
            effective["scope_80"], 46.948, places=3)
        self.assertLess(effective["scope_100"], 100.0)
        release = block["release_within_deadline_percent"]
        self.assertAlmostEqual(
            release["latency_mean_3"]["deadline_months_1"],
            28.347, places=3)
        self.assertAlmostEqual(
            release["latency_mean_3"]["deadline_months_6"],
            86.466, places=3)
        cost = block["annual_cost_percent_of_contract"]
        self.assertAlmostEqual(
            cost["cost_per_deposit_0.1"]
            ["interval_months_3"], 0.4, places=6)
        with self.assertRaises(ValueError):
            escrow_deposit_sensitivity(
                assumed_deposit_intervals_months=(0.0,))
        with self.assertRaises(ValueError):
            escrow_deposit_sensitivity(
                assumed_item_present_percent=(0.0,))
        with self.assertRaises(ValueError):
            escrow_deposit_sensitivity(
                assumed_versions_kept=(0.0,))

    def test_step_in_right_is_not_a_team(self):
        block = step_in_rights_sensitivity()["step_in_rights"]
        exposure = block["exposure_before_step_in_days"]
        self.assertAlmostEqual(
            exposure["detection_days_7"]["cure_days_30"],
            37.0, places=6)
        self.assertAlmostEqual(
            exposure["detection_days_30"]["cure_days_60"],
            90.0, places=6)
        cure = block["cure_within_period_percent"]
        self.assertAlmostEqual(
            cure["cure_mean_30"]["cure_days_30"],
            63.212, places=3)
        self.assertAlmostEqual(
            block["expected_cure_excess_days"]
            ["cure_mean_30"]["cure_days_15"],
            18.196, places=3)
        ready = block["all_ready_percent"]
        self.assertAlmostEqual(
            ready["items_10"]["ready_95"], 59.874, places=3)
        self.assertAlmostEqual(
            ready["items_20"]["ready_95"], 35.849, places=3)
        self.assertAlmostEqual(
            block["expected_missing_items"]
            ["items_10"]["ready_95"], 0.5, places=6)
        mobilized = block["mobilized_within_deadline_percent"]
        self.assertAlmostEqual(
            mobilized["mobilization_mean_7"]
            ["deadline_days_2"], 24.852, places=3)
        self.assertAlmostEqual(
            mobilized["mobilization_mean_7"]
            ["deadline_days_14"], 86.466, places=3)
        effective = block["effective_coverage_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 37.847, places=3)
        self.assertAlmostEqual(
            effective["scope_80"], 30.278, places=3)
        self.assertLess(effective["scope_100"], 100.0)
        average = block["average_readiness_percent"]
        self.assertAlmostEqual(
            average["half_life_months_6"]
            ["exercise_months_6"], 72.135, places=3)
        self.assertAlmostEqual(
            block["end_of_interval_readiness_percent"]
            ["half_life_months_6"]["exercise_months_12"],
            25.0, places=6)
        breakeven = block[
            "standby_breakeven_event_percent_year"]
        self.assertAlmostEqual(
            breakeven["standby_cost_1"]["loss_avoided_25"],
            4.0, places=6)
        recovery = block["recovery_within_cap_percent"]
        self.assertAlmostEqual(
            recovery["recovery_mean_60"]["cap_days_90"],
            77.687, places=3)
        with self.assertRaises(ValueError):
            step_in_rights_sensitivity(
                assumed_cure_means_days=(0.0,))
        with self.assertRaises(ValueError):
            step_in_rights_sensitivity(
                assumed_item_ready_percent=(0.0,))
        with self.assertRaises(ValueError):
            step_in_rights_sensitivity(
                assumed_exercise_intervals_months=(0.0,))


    def test_liability_cap_is_not_a_loss_cap(self):
        block = liability_cap_sensitivity()["liability_cap"]
        coverage = block["coverage_percent"]["cap_10"]
        self.assertAlmostEqual(coverage["loss_10"], 100.0, places=6)
        self.assertAlmostEqual(coverage["loss_25"], 40.0, places=6)
        self.assertAlmostEqual(coverage["loss_50"], 20.0, places=6)
        self.assertAlmostEqual(coverage["loss_100"], 10.0, places=6)
        uncovered = block["uncovered_percent_of_contract"]["cap_10"]
        self.assertAlmostEqual(uncovered["loss_100"], 90.0, places=6)
        per_claim = block["per_claim_aggregate_exposure_percent"]
        self.assertAlmostEqual(
            per_claim["cap_10"]["claims_10"], 100.0, places=6)
        carveout = block["carveout_recovery_percent_of_contract"]
        self.assertAlmostEqual(
            carveout["carveout_0"]["loss_100"], 10.0, places=6)
        self.assertAlmostEqual(
            carveout["carveout_25"]["loss_100"], 35.0, places=6)
        self.assertAlmostEqual(
            carveout["carveout_50"]["loss_100"], 60.0, places=6)
        tower = block["insurance_tower_recovery_percent"]
        self.assertAlmostEqual(
            tower["deductible_15"]["limit_25"]["loss_25"],
            20.0, places=6)
        self.assertAlmostEqual(
            tower["deductible_15"]["limit_25"]["loss_100"],
            35.0, places=6)
        binds = block["cap_binds_percent"]["loss_mean_25"]
        self.assertAlmostEqual(binds["cap_10"], 67.032, places=3)
        self.assertAlmostEqual(
            block["expected_recovery_percent"]
            ["loss_mean_25"]["cap_10"], 8.242, places=3)
        self.assertAlmostEqual(
            block["expected_uncovered_percent"]
            ["loss_mean_25"]["cap_10"], 16.758, places=3)
        self.assertAlmostEqual(
            block["cap_years_of_fees"]["annual_fees_20"]["cap_25"],
            1.25, places=6)
        self.assertAlmostEqual(
            block["cap_years_of_margin"]["margin_10"]["cap_50"],
            5.0, places=6)
        survival = block["claim_within_survival_percent"]
        self.assertAlmostEqual(
            survival["latency_mean_2"]["survival_years_2"],
            63.212, places=3)
        self.assertAlmostEqual(
            survival["latency_mean_2"]["survival_years_0.5"],
            22.120, places=3)
        effective = block["effective_coverage_percent"]
        self.assertAlmostEqual(
            effective["collectability_95"]["loss_50"],
            12.010, places=3)
        with self.assertRaises(ValueError):
            liability_cap_sensitivity(assumed_caps_percent=(-1.0,))
        with self.assertRaises(ValueError):
            liability_cap_sensitivity(assumed_losses_percent=(0.0,))
        with self.assertRaises(ValueError):
            liability_cap_sensitivity(
                assumed_carveout_shares_percent=(101.0,))

    def test_force_majeure_excused_outage_is_still_outage(self):
        block = force_majeure_sensitivity()["force_majeure"]
        counted = block["counted_downtime_days"]["duration_30"]
        self.assertAlmostEqual(
            counted["excused_share_0"], 30.0, places=6)
        self.assertAlmostEqual(
            counted["excused_share_50"], 15.0, places=6)
        self.assertAlmostEqual(
            counted["excused_share_100"], 0.0, places=6)
        avail = block["measured_availability_percent"]
        self.assertAlmostEqual(
            avail["duration_30"]["excused_share_0"],
            91.781, places=3)
        self.assertAlmostEqual(
            avail["duration_30"]["excused_share_100"],
            100.0, places=6)
        notice = block["notice_within_deadline_percent"]
        self.assertAlmostEqual(
            notice["notice_mean_7"]["deadline_days_5"],
            51.046, places=3)
        self.assertAlmostEqual(
            notice["notice_mean_7"]["deadline_days_2"],
            24.852, places=3)
        expected = block["expected_excused_days_if_late_forfeits"]
        self.assertAlmostEqual(
            expected["duration_30"]["deadline_days_5"],
            15.314, places=3)
        residual = block["residual_loss_percent"]["loss_50"]
        self.assertAlmostEqual(
            residual["mitigation_50"], 25.0, places=6)
        self.assertAlmostEqual(
            residual["mitigation_75"], 12.5, places=6)
        exceeds = block["duration_exceeds_threshold_percent"]
        self.assertAlmostEqual(
            exceeds["duration_mean_30"]["threshold_days_90"],
            4.979, places=3)
        excess = block["expected_excess_beyond_threshold_days"]
        self.assertAlmostEqual(
            excess["duration_mean_30"]["threshold_days_30"],
            11.036, places=3)
        paid = block["paid_for_no_service_percent_of_contract"]
        self.assertAlmostEqual(
            paid["duration_90"]["payment_share_100"],
            4.932, places=3)
        equiv = block["equivalent_full_outage_days"]
        self.assertAlmostEqual(
            equiv["duration_90"]["retained_capacity_50"],
            45.0, places=6)
        self.assertAlmostEqual(
            block["at_least_one_event_percent"]["rate_1"],
            63.212, places=3)
        cumulative = block["cumulative_event_days"]
        self.assertAlmostEqual(
            cumulative["each_days_20"]["events_6"],
            120.0, places=6)
        effective = block["effective_relief_percent"]
        self.assertAlmostEqual(
            effective["scope_80"]["excused_share_100"],
            40.837, places=3)
        with self.assertRaises(ValueError):
            force_majeure_sensitivity(
                assumed_durations_days=(0.0,))
        with self.assertRaises(ValueError):
            force_majeure_sensitivity(
                assumed_excused_shares_percent=(101.0,))
        with self.assertRaises(ValueError):
            force_majeure_sensitivity(
                assumed_notice_means_days=(0.0,))

    def test_insurance_nominal_cover_is_not_recovery(self):
        block = insurance_coverage_sensitivity()[
            "insurance_coverage"]
        rec = block["recovery_percent"]["deductible_5"][
            "limit_50"]
        self.assertAlmostEqual(rec["loss_5"], 0.0, places=6)
        self.assertAlmostEqual(rec["loss_10"], 5.0, places=6)
        self.assertAlmostEqual(rec["loss_50"], 45.0, places=6)
        self.assertAlmostEqual(rec["loss_100"], 50.0, places=6)
        share = block["coverage_share_of_loss_percent"]
        self.assertAlmostEqual(share["loss_50"], 90.0, places=6)
        self.assertAlmostEqual(share["loss_100"], 50.0, places=6)
        coins = block["coinsurance_recovery_percent"]
        self.assertAlmostEqual(
            coins["insurer_share_80"], 36.0, places=6)
        excl = block["exclusion_recovery_percent"]
        self.assertAlmostEqual(excl["exclusion_25"], 32.5, places=6)
        self.assertAlmostEqual(excl["exclusion_50"], 20.0, places=6)
        sub = block["sublimit_recovery_percent"]
        self.assertAlmostEqual(sub["sublimit_10"], 10.0, places=6)
        paid = block["aggregate_paid_total_percent"][
            "aggregate_limit_50"]["claim_size_20"]
        self.assertAlmostEqual(paid["claims_2"], 40.0, places=6)
        self.assertAlmostEqual(paid["claims_3"], 50.0, places=6)
        remaining = block["aggregate_remaining_percent"][
            "aggregate_limit_50"]["claim_size_20"]
        self.assertAlmostEqual(
            remaining["claims_3"], 0.0, places=6)
        capture = block["claims_made_capture_percent"]
        self.assertAlmostEqual(
            capture["policy_years_1"], 39.347, places=3)
        self.assertAlmostEqual(
            block["expected_recovery_given_claim_percent"],
            17.698, places=3)
        annual = block["expected_annual_recovery_percent"]
        self.assertAlmostEqual(
            annual["claim_probability_0.1"], 1.770, places=3)
        breakeven = block["breakeven_claim_probability_percent"]
        self.assertAlmostEqual(
            breakeven["premium_2"], 11.301, places=3)
        collected = block["collected_recovery_percent"]
        self.assertAlmostEqual(
            collected["nonpayment_25"], 33.75, places=6)
        covered = block["covered_outage_days"]["outage_days_30"]
        self.assertAlmostEqual(covered["waiting_days_14"], 16.0, places=6)
        self.assertAlmostEqual(covered["waiting_days_30"], 0.0, places=6)
        effective = block["effective_coverage_percent"]
        self.assertAlmostEqual(
            effective["scope_80"], 26.913, places=3)
        with self.assertRaises(ValueError):
            insurance_coverage_sensitivity(
                assumed_losses_percent=(0.0,))
        with self.assertRaises(ValueError):
            insurance_coverage_sensitivity(
                assumed_coinsurance_shares_percent=(101.0,))
        with self.assertRaises(ValueError):
            insurance_coverage_sensitivity(
                assumed_claim_probabilities=(1.5,))

    def test_dispute_right_is_not_remedy_in_time(self):
        block = dispute_resolution_sensitivity()[
            "dispute_resolution"]
        pv = block["present_value_percent"]["claim_25"]
        self.assertAlmostEqual(
            pv["delay_years_0.5"], 23.837, places=3)
        self.assertAlmostEqual(
            pv["delay_years_5"], 15.523, places=3)
        self.assertAlmostEqual(
            pv["delay_years_10"], 9.639, places=3)
        share = block["present_value_share_percent"]
        self.assertAlmostEqual(
            share["delay_years_5"], 62.092, places=3)
        rates = block[
            "discount_rate_share_at_5_years_percent"]
        self.assertAlmostEqual(
            rates["discount_rate_20"], 40.188, places=3)
        offset = block["interest_offset_share_percent"]
        self.assertAlmostEqual(
            offset["delay_years_10"], 62.801, places=3)
        within = block["resolution_within_term_percent"]
        self.assertAlmostEqual(
            within["remaining_years_1"], 28.347, places=3)
        self.assertAlmostEqual(
            within["remaining_years_5"], 81.112, places=3)
        net = block["net_after_dispute_cost_percent"]
        self.assertAlmostEqual(net["claim_5"], 2.5, places=6)
        self.assertAlmostEqual(net["claim_50"], 43.0, places=6)
        net_share = block["net_share_of_claim_percent"]
        self.assertAlmostEqual(
            net_share["claim_5"], 50.0, places=6)
        self.assertAlmostEqual(
            block["breakeven_claim_percent"], 2.222, places=3)
        past = block["past_all_tiers_percent"]
        self.assertAlmostEqual(
            past["settle_probability_0.5"], 12.5, places=6)
        self.assertAlmostEqual(
            block["expected_tier_days_at_settle_0.5"],
            82.5, places=6)
        interim = block["interim_relief_capture_percent"]
        self.assertAlmostEqual(
            interim["deadline_days_7"], 20.811, places=3)
        limitation = block["limitation_capture_percent"]
        self.assertAlmostEqual(
            limitation["limitation_years_3"], 77.687,
            places=3)
        settle = block["settlement_now_percent"]
        self.assertAlmostEqual(
            settle["settlement_share_50"], 12.5, places=6)
        litigate = block["expected_litigation_percent"]
        self.assertAlmostEqual(
            litigate["win_probability_0.6"], 4.814, places=3)
        withheld = block["withheld_during_dispute_percent"]
        self.assertAlmostEqual(
            withheld["delay_years_5"], 100.0, places=6)
        effective = block["effective_remedy_percent"]
        self.assertAlmostEqual(
            effective["scope_80"], 28.314, places=3)
        with self.assertRaises(ValueError):
            dispute_resolution_sensitivity(
                assumed_claims_percent=(0.0,))
        with self.assertRaises(ValueError):
            dispute_resolution_sensitivity(
                assumed_win_probabilities=(1.5,))
        with self.assertRaises(ValueError):
            dispute_resolution_sensitivity(
                assumed_discount_rates_percent=(-1.0,))

    def test_signed_contract_is_not_delivering_chain(self):
        block = subcontracting_chain_sensitivity()[
            "subcontracting_chain"]
        bottom = block["value_reaching_bottom_percent"]
        self.assertAlmostEqual(
            bottom["margin_10"]["tiers_3"], 72.9, places=6)
        self.assertAlmostEqual(
            bottom["margin_20"]["tiers_3"], 51.2, places=6)
        overhead = block["margin_overhead_percent"]
        self.assertAlmostEqual(
            overhead["margin_10"]["tiers_5"], 40.951,
            places=3)
        failure = block["any_subcontractor_failure_percent"]
        self.assertAlmostEqual(
            failure["failure_probability_0.05"]
            ["subcontractors_10"], 40.126, places=3)
        self.assertAlmostEqual(
            failure["failure_probability_0.05"]
            ["subcontractors_20"], 64.151, places=3)
        flow = block["flow_down_reach_percent"]
        self.assertAlmostEqual(
            flow["flow_down_0.8"]["tiers_3"], 51.2, places=6)
        delay = block["payment_delay_days"]
        self.assertAlmostEqual(
            delay["lag_days_30"]["tiers_4"], 120.0, places=6)
        financing = block["payment_financing_cost_percent"]
        self.assertAlmostEqual(
            financing["lag_days_30"]["tiers_4"], 8.243,
            places=3)
        expected = block["concentration_expected_loss_percent"]
        self.assertAlmostEqual(
            expected["share_50"], 2.5, places=6)
        worst = block["concentration_worst_case_percent"]
        self.assertAlmostEqual(
            worst["share_50"], 50.0, places=6)
        minimum = block["minimum_subcontractors_for_cap"]
        self.assertEqual(minimum["cap_25"], 4)
        self.assertEqual(minimum["cap_10"], 10)
        replacement = block[
            "replacement_within_deadline_percent"]
        self.assertAlmostEqual(
            replacement["deadline_days_30"], 39.347, places=3)
        undisclosed = block["undisclosed_at_least_one_percent"]
        self.assertAlmostEqual(
            undisclosed["undisclosed_probability_0.1"]
            ["tiers_4"], 34.39, places=3)
        gap = block["liability_gap_percent"]
        self.assertAlmostEqual(gap["sub_cap_5"], 45.0, places=6)
        effective = block["effective_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 58.32, places=3)
        with self.assertRaises(ValueError):
            subcontracting_chain_sensitivity(
                assumed_margins_percent=(100.0,))
        with self.assertRaises(ValueError):
            subcontracting_chain_sensitivity(
                assumed_failure_probabilities=(1.5,))
        with self.assertRaises(ValueError):
            subcontracting_chain_sensitivity(
                assumed_caps_percent=(0.0,))

    def test_warranty_period_is_not_defect_free_life(self):
        block = warranty_defect_period_sensitivity()[
            "warranty_defect_period"]
        caught = block["latent_defects_caught_percent"]
        self.assertAlmostEqual(
            caught["period_months_12"], 39.347, places=3)
        self.assertAlmostEqual(
            caught["period_months_24"], 63.212, places=3)
        self.assertAlmostEqual(
            caught["period_months_60"], 91.7915, places=3)
        wear = block["wearout_failed_percent"]
        self.assertAlmostEqual(
            wear["months_24"], 14.786, places=3)
        self.assertAlmostEqual(
            wear["months_60"], 63.212, places=3)
        remaining = block[
            "period_remaining_after_start_lag_percent"]
        self.assertAlmostEqual(
            remaining["lag_months_6"], 75.0, places=6)
        after = block["caught_after_start_lag_percent"]
        self.assertAlmostEqual(
            after["lag_months_6"], 52.763, places=3)
        repair = block["repair_within_deadline_percent"]
        self.assertAlmostEqual(
            repair["deadline_days_7"], 39.347, places=3)
        self.assertAlmostEqual(
            repair["deadline_days_30"], 88.268, places=3)
        expected = block["expected_repairs_per_defect"]
        self.assertAlmostEqual(
            expected["recurrence_0.2"], 1.25, places=6)
        third = block["third_repair_percent"]
        self.assertAlmostEqual(
            third["recurrence_0.2"], 4.0, places=6)
        fleet = block["fleet_expected_claims_100_units"]
        self.assertAlmostEqual(
            fleet["defect_probability_0.05"], 5.0, places=6)
        any_claim = block[
            "fleet_at_least_one_claim_percent"]
        self.assertAlmostEqual(
            any_claim["defect_probability_0.05"], 99.408,
            places=3)
        sd = block["fleet_claims_standard_deviation"]
        self.assertAlmostEqual(
            sd["defect_probability_0.05"], 2.179, places=3)
        cap = block["claims_exceed_cap_percent"]
        self.assertAlmostEqual(cap["cap_2"], 57.681, places=3)
        self.assertAlmostEqual(cap["cap_5"], 8.392, places=3)
        downtime = block["warranty_downtime_days_per_year"]
        self.assertAlmostEqual(
            downtime["failures_per_year_0.5"], 7.0, places=6)
        avail = block[
            "availability_during_warranty_percent"]
        self.assertAlmostEqual(
            avail["failures_per_year_2"], 92.329, places=3)
        extension = block["extension_increment_percent"]
        self.assertAlmostEqual(
            extension["months_24_to_36"], 14.475, places=3)
        effective = block["effective_cover_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 43.237, places=3)
        with self.assertRaises(ValueError):
            warranty_defect_period_sensitivity(
                assumed_periods_months=(0.0,))
        with self.assertRaises(ValueError):
            warranty_defect_period_sensitivity(
                assumed_recurrence_probabilities=(1.0,))
        with self.assertRaises(ValueError):
            warranty_defect_period_sensitivity(
                assumed_start_lags_months=(24.0,))

    def test_passed_test_is_not_proven_reliability(self):
        block = acceptance_testing_sensitivity()[
            "acceptance_testing"]
        upper = block[
            "zero_failure_defect_rate_upper95_percent"]
        self.assertAlmostEqual(
            upper["trials_30"], 9.503, places=3)
        self.assertAlmostEqual(
            upper["trials_100"], 2.951, places=3)
        self.assertAlmostEqual(
            upper["trials_1000"], 0.299, places=3)
        detect = block["detection_at_least_one_percent"]
        self.assertAlmostEqual(
            detect["defect_probability_0.01"]["trials_100"],
            63.397, places=3)
        self.assertAlmostEqual(
            detect["defect_probability_0.05"]["trials_30"],
            78.536, places=3)
        needed = block["trials_for_95_percent_detection"]
        self.assertEqual(
            needed["defect_probability_0.01"], 299)
        self.assertEqual(
            needed["defect_probability_0.05"], 59)
        soak = block["soak_zero_failure_mtbf_lower95_hours"]
        self.assertAlmostEqual(
            soak["unit_hours_2160"], 721.0, places=1)
        passed = block["soak_2160h_pass_percent"]
        self.assertAlmostEqual(
            passed["true_mtbf_hours_5000"], 64.921, places=3)
        accept = block["accept_at_most_1_in_50_percent"]
        self.assertAlmostEqual(
            accept["defect_probability_0.01"], 91.056,
            places=3)
        self.assertAlmostEqual(
            accept["defect_probability_0.05"], 27.943,
            places=3)
        retest = block["pass_within_attempts_percent"]
        self.assertAlmostEqual(
            retest["pass_probability_0.5"]["attempts_3"],
            87.5, places=6)
        self.assertAlmostEqual(
            retest["pass_probability_0.8"]["attempts_2"],
            96.0, places=6)
        punch = block["punch_item_closed_percent"]
        self.assertAlmostEqual(
            punch["deadline_days_90"], 95.021, places=3)
        accel = block["accelerated_equivalent_hours_720h"]
        self.assertAlmostEqual(
            accel["factor_10"], 7200.0, places=6)
        half = block[
            "accelerated_if_true_factor_half_hours"]
        self.assertAlmostEqual(
            half["factor_10"], 3600.0, places=6)
        effective = block["effective_assurance_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 50.4, places=6)
        with self.assertRaises(ValueError):
            acceptance_testing_sensitivity(
                assumed_sample_sizes=(0,))
        with self.assertRaises(ValueError):
            acceptance_testing_sensitivity(
                assumed_defect_probabilities=(0.0,))
        with self.assertRaises(ValueError):
            acceptance_testing_sensitivity(
                assumed_retest_pass_probabilities=(0.0,))
    def test_delivered_documents_are_not_operable_knowledge(self):
        block = handover_documentation_sensitivity()[
            "handover_documentation"]
        present = block["all_items_present_percent"]
        self.assertAlmostEqual(
            present["present_probability_0.99"]["items_50"],
            60.501, places=3)
        self.assertAlmostEqual(
            present["present_probability_0.99"]["items_100"],
            36.603, places=3)
        self.assertAlmostEqual(
            present["present_probability_0.95"]["items_100"],
            0.592, places=3)
        missing = block["expected_missing_items"]
        self.assertAlmostEqual(
            missing["present_probability_0.99"]["items_200"],
            2.0, places=6)
        usable = block[
            "usable_present_and_correct_percent"]
        self.assertAlmostEqual(
            usable["present_0.95_correct_0.90"], 85.5,
            places=6)
        wrong = block["present_but_wrong_percent"]
        self.assertAlmostEqual(
            wrong["present_0.95_correct_0.90"], 9.5,
            places=6)
        stale = block["stale_percent"]
        self.assertAlmostEqual(
            stale["change_rate_0.05"]["lag_months_6"],
            25.918, places=3)
        self.assertAlmostEqual(
            stale["change_rate_0.1"]["lag_months_12"],
            69.881, places=3)
        retrieval = block[
            "retrieval_within_minutes_percent"]
        self.assertAlmostEqual(
            retrieval["mean_minutes_15"]["within_10"],
            48.658, places=3)
        self.assertAlmostEqual(
            retrieval["mean_minutes_60"]["within_30"],
            39.347, places=3)
        copies = block["all_copies_lost_percent"]
        self.assertAlmostEqual(
            copies["loss_probability_0.1"]["copies_3"],
            0.1, places=6)
        common = block[
            "all_copies_lost_common_cause_5_percent"]
        self.assertAlmostEqual(
            common["copies_5"], 5.001, places=3)
        readable = block["format_readable_percent"]
        self.assertAlmostEqual(
            readable["annual_survival_0.98"]["years_10"],
            81.707, places=3)
        detection = block[
            "field_check_detection_percent"]
        self.assertAlmostEqual(
            detection["discrepancy_rate_0.05"][
                "checked_30"], 78.536, places=3)
        needed = block[
            "checked_for_95_percent_detection"]
        self.assertEqual(
            needed["discrepancy_rate_0.05"], 59)
        self.assertEqual(
            needed["discrepancy_rate_0.02"], 149)
        effective = block[
            "effective_operability_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 55.08, places=6)
        with self.assertRaises(ValueError):
            handover_documentation_sensitivity(
                assumed_item_counts=(0,))
        with self.assertRaises(ValueError):
            handover_documentation_sensitivity(
                assumed_present_probabilities=(0.0,))
        with self.assertRaises(ValueError):
            handover_documentation_sensitivity(
                assumed_retrieval_means_minutes=(0.0,))
    def test_calibrated_label_is_not_traceable_measurement(self):
        block = calibration_traceability_sensitivity()[
            "calibration_traceability"]
        rss = block["chain_rss_ns"]
        self.assertAlmostEqual(
            rss["link_uncertainty_10"]["links_3"],
            17.321, places=3)
        self.assertAlmostEqual(
            rss["link_uncertainty_10"]["links_10"],
            31.623, places=3)
        linear = block["chain_worst_case_linear_ns"]
        self.assertAlmostEqual(
            linear["link_uncertainty_10"]["links_5"],
            50.0, places=6)
        expanded = block["chain_expanded_k2_ns"]
        self.assertAlmostEqual(
            expanded["link_uncertainty_10"]["links_3"],
            34.641, places=3)
        dominant = block["dominant_link"]
        self.assertAlmostEqual(
            dominant["dominant_variance_share_percent"],
            69.231, places=3)
        self.assertAlmostEqual(
            dominant["halve_dominant_link_total_ns"],
            25.0, places=6)
        drift = block["end_of_interval_drift_ns"]
        self.assertAlmostEqual(
            drift["drift_rate_2"]["interval_months_24"],
            48.0, places=6)
        out = block[
            "interval_share_out_of_tolerance_percent"]
        self.assertAlmostEqual(
            out["drift_rate_2"]["interval_months_12"],
            16.667, places=3)
        self.assertAlmostEqual(
            out["drift_rate_2"]["interval_months_24"],
            58.333, places=3)
        caps = block["max_interval_months_for_20ns"]
        self.assertAlmostEqual(
            caps["drift_rate_5"], 4.0, places=6)
        recall = block["recall_scope_measurements"]
        self.assertEqual(
            recall["interval_days_365"]["suspect"], 365000)
        acceptance = block["acceptance_percent"]
        self.assertAlmostEqual(
            acceptance["true_value_110"][
                "accept_limit_100"], 15.866, places=3)
        self.assertAlmostEqual(
            acceptance["true_value_110"][
                "accept_limit_80"], 0.135, places=3)
        self.assertAlmostEqual(
            acceptance["true_value_90"][
                "accept_limit_80"], 15.866, places=3)
        width = block["guard_band_acceptance_width"]
        self.assertAlmostEqual(
            width["uncertainty_50"], 0.0, places=6)
        turnaround = block[
            "turnaround_unavailable_percent"]
        self.assertAlmostEqual(
            turnaround["turnaround_days_30"],
            7.595, places=3)
        fleet = block["fleet_at_least_one_out_percent"]
        self.assertAlmostEqual(
            fleet["out_probability_0.02"][
                "instruments_100"], 86.738, places=3)
        effective = block[
            "effective_traceability_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 61.2, places=6)
        with self.assertRaises(ValueError):
            calibration_traceability_sensitivity(
                assumed_link_uncertainties_ns=(0.0,))
        with self.assertRaises(ValueError):
            calibration_traceability_sensitivity(
                assumed_chain_lengths=(0,))
        with self.assertRaises(ValueError):
            calibration_traceability_sensitivity(
                assumed_out_of_tolerance_probabilities=(
                    1.5,))
    def test_passing_one_round_is_not_competent_lab(self):
        block = proficiency_testing_sensitivity()[
            "proficiency_testing"]
        flags = block["flag_percent_by_bias"]
        self.assertAlmostEqual(
            flags["bias_sigma_0"]["warning_abs_z_gt_2"],
            4.550, places=3)
        self.assertAlmostEqual(
            flags["bias_sigma_0"]["action_abs_z_gt_3"],
            0.270, places=3)
        self.assertAlmostEqual(
            flags["bias_sigma_1"]["warning_abs_z_gt_2"],
            16.001, places=3)
        self.assertAlmostEqual(
            flags["bias_sigma_2"]["action_abs_z_gt_3"],
            15.866, places=3)
        delay = block["detection_delay"]
        self.assertAlmostEqual(
            delay["bias_sigma_1"][
                "expected_rounds_to_warning"],
            6.250, places=3)
        self.assertAlmostEqual(
            delay["bias_sigma_0.5"][
                "detected_within_4_rounds_percent"],
            26.161, places=3)
        false_flag = block[
            "false_flag_at_least_once_percent"]
        self.assertAlmostEqual(
            false_flag["rounds_12"]["warning"],
            42.811, places=3)
        self.assertAlmostEqual(
            false_flag["rounds_20"]["action"],
            5.263, places=3)
        consensus = block["consensus_uncertainty"]
        self.assertAlmostEqual(
            consensus["participants_5"][
                "consensus_se_sigma"], 0.447, places=3)
        self.assertAlmostEqual(
            consensus["participants_5"][
                "warning_percent_unbiased"],
            6.789, places=3)
        contamination = block["contamination"]
        self.assertAlmostEqual(
            contamination["share_0.2"]["mean_shift_sigma"],
            1.0, places=6)
        self.assertAlmostEqual(
            contamination["share_0.2"]["outlier_z"],
            1.789, places=3)
        self.assertAlmostEqual(
            contamination["share_0.3"]["outlier_z"],
            1.4, places=6)
        common = block["common_bias_warning_percent"]
        self.assertAlmostEqual(
            common["consensus_value"], 4.550, places=3)
        self.assertAlmostEqual(
            common["independent_reference_value"],
            50.003, places=3)
        mismatch = block[
            "sigma_pt_mismatch_warning_percent"]
        self.assertAlmostEqual(
            mismatch["factor_0.5"]["warning"],
            31.731, places=3)
        self.assertAlmostEqual(
            mismatch["factor_2"]["warning"],
            0.006, places=3)
        en = block["en_failure_percent"]
        self.assertAlmostEqual(
            en["claimed_expanded_uncertainty_2"],
            4.550, places=3)
        self.assertAlmostEqual(
            en["claimed_expanded_uncertainty_0.5"],
            59.207, places=3)
        drift = block["artefact_drift_total_sd_sigma"]
        self.assertAlmostEqual(
            drift["drift_sigma_2"], 1.155, places=3)
        coverage = block["all_labs_covered_percent"]
        self.assertAlmostEqual(
            coverage["rounds_1"], 1.153, places=3)
        self.assertAlmostEqual(
            coverage["rounds_4"], 96.848, places=3)
        effective = block[
            "effective_proficiency_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 54.0, places=6)
        with self.assertRaises(ValueError):
            proficiency_testing_sensitivity(
                assumed_participant_counts=(0,))
        with self.assertRaises(ValueError):
            proficiency_testing_sensitivity(
                assumed_contamination_shares=(1.5,))
        with self.assertRaises(ValueError):
            proficiency_testing_sensitivity(
                assumed_biases_sigma=(-1.0,))

    def test_repeatability_is_not_reproducibility(self):
        block = measurement_system_sensitivity()[
            "measurement_system"]
        comp = block["operator_component"]
        self.assertAlmostEqual(
            comp["operator_sigma_1"]["total_sigma"],
            1.414, places=3)
        self.assertAlmostEqual(
            comp["operator_sigma_1"][
                "reproducibility_variance_percent"],
            50.0, places=6)
        self.assertAlmostEqual(
            comp["operator_sigma_2"][
                "repeatability_only_95_coverage_percent"],
            61.925, places=3)
        self.assertAlmostEqual(
            comp["operator_sigma_0.5"][
                "repeatability_only_95_coverage_percent"],
            92.041, places=3)
        avg = block["same_operator_averaging"]
        self.assertAlmostEqual(
            avg["repeats_100"]["mean_sigma"],
            1.005, places=3)
        self.assertAlmostEqual(
            avg["repeats_100"][
                "naive_repeatability_only_sigma"],
            0.1, places=6)
        crossed = block["crossed_operator_averaging"]
        self.assertAlmostEqual(
            crossed["operators_10"][
                "mean_sigma_4_repeats_each"],
            0.354, places=3)
        tol = block["tolerance_consumed_percent"]
        self.assertAlmostEqual(
            tol["tolerance_width_10"][
                "total_sigma_2.236"], 134.164, places=3)
        ndc = block["distinct_categories"]
        self.assertEqual(
            ndc["part_sigma_5"]["gauge_sigma_1.414"][
                "ndc_truncated"], 4)
        var = block["variance_estimate_uncertainty"]
        self.assertAlmostEqual(
            var["df_9"]["sigma_relative_se_percent"],
            23.570, places=3)
        power = block[
            "operator_difference_power_percent"]
        self.assertAlmostEqual(
            power["repeats_each_5"], 41.788, places=3)
        self.assertAlmostEqual(
            power["repeats_each_30"], 75.535, places=3)
        res = block["resolution"]
        self.assertAlmostEqual(
            res["step_2"]["rounding_variance_percent"],
            25.0, places=6)
        att = block["slope_attenuation"]
        self.assertAlmostEqual(
            att["gauge_variance_5"], 0.833, places=3)
        near = block["false_reject_near_limit_percent"]
        self.assertAlmostEqual(
            near["distance_sigma_0.5"], 30.854, places=3)
        effective = block[
            "effective_measurement_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            measurement_system_sensitivity(
                assumed_repeat_counts=(0,))
        with self.assertRaises(ValueError):
            measurement_system_sensitivity(
                assumed_tolerance_widths=(0.0,))
        with self.assertRaises(ValueError):
            measurement_system_sensitivity(
                assumed_operator_sigmas=(-1.0,))
    def test_in_control_is_not_in_tolerance(self):
        block = control_chart_sensitivity()[
            "control_chart"]
        limits = block["limit_width"]
        self.assertAlmostEqual(
            limits["limit_sigma_3"][
                "false_alarm_percent"], 0.270, places=3)
        self.assertAlmostEqual(
            limits["limit_sigma_3"][
                "arl_in_control_points"], 370.398, places=3)
        self.assertAlmostEqual(
            limits["limit_sigma_2"][
                "false_alarm_percent"], 4.550, places=3)
        shifts = block["shift_detection"]
        self.assertAlmostEqual(
            shifts["shift_sigma_0.5"][
                "detect_per_point_percent"], 0.644, places=3)
        self.assertAlmostEqual(
            shifts["shift_sigma_1"][
                "expected_points_to_detect"], 43.895,
            places=3)
        self.assertAlmostEqual(
            shifts["shift_sigma_1"][
                "detect_within_24_points_percent"],
            42.483, places=3)
        self.assertAlmostEqual(
            shifts["shift_sigma_3"][
                "detect_per_point_percent"], 50.0, places=6)
        subgroups = block[
            "subgroup_mean_detection_percent"]
        self.assertAlmostEqual(
            subgroups["subgroup_9"]["shift_sigma_1"],
            50.0, places=6)
        self.assertAlmostEqual(
            subgroups["subgroup_16"]["shift_sigma_1"],
            84.134, places=3)
        fleet = block["fleet_false_alarms_hourly"]
        self.assertAlmostEqual(
            fleet["stations_100"]["expected_per_day"],
            6.480, places=3)
        self.assertAlmostEqual(
            fleet["stations_10"][
                "at_least_one_per_day_percent"],
            47.734, places=3)
        charts = block[
            "charts_per_station_any_false_alarm_percent"]
        self.assertAlmostEqual(
            charts["charts_20"], 5.263, places=3)
        rules = block[
            "run_rule_per_window_false_percent"]
        self.assertAlmostEqual(
            rules["eight_one_side"], 0.781, places=3)
        self.assertAlmostEqual(
            rules["two_of_three_beyond_2sigma_one_side"],
            0.306, places=3)
        ratios = block["estimated_sigma_ratio"]
        self.assertAlmostEqual(
            ratios["ratio_0.8"]["false_alarm_percent"],
            1.640, places=3)
        self.assertAlmostEqual(
            ratios["ratio_1.2"][
                "arl_in_control_points"], 3142.508,
            places=3)
        baseline = block[
            "baseline_underestimates_sigma_by_over_10_percent"]
        self.assertAlmostEqual(
            baseline["baseline_20"], 26.880, places=3)
        self.assertAlmostEqual(
            baseline["baseline_300"], 0.723, places=3)
        correlated = block[
            "correlated_mean_false_alarm_percent"]
        self.assertAlmostEqual(
            correlated["autocorrelation_0.8"],
            31.731, places=3)
        ramps = block["ramp_drift"]
        self.assertAlmostEqual(
            ramps["ramp_sigma_per_point_0.05"][
                "expected_points_to_detect"], 30.452,
            places=3)
        self.assertAlmostEqual(
            ramps["ramp_sigma_per_point_0.25"][
                "shift_sigma_at_expected_detection"],
            2.328, places=3)
        capability = block["tolerance_capability"]
        self.assertAlmostEqual(
            capability["half_width_sigma_2"][
                "outside_tolerance_percent"], 4.550,
            places=3)
        self.assertAlmostEqual(
            capability["half_width_sigma_4"][
                "centred_capability"], 1.333, places=3)
        effective = block[
            "effective_monitoring_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 51.0, places=6)
        with self.assertRaises(ValueError):
            control_chart_sensitivity(
                assumed_limit_sigmas=(0.0,))
        with self.assertRaises(ValueError):
            control_chart_sensitivity(
                assumed_baseline_sizes=(1,))
        with self.assertRaises(ValueError):
            control_chart_sensitivity(
                assumed_autocorrelations=(1.0,))
    def test_memory_detects_small_shifts_slowly(self):
        block = ewma_cusum_sensitivity()["ewma_cusum"]
        by_lambda = block["ewma_by_lambda"]
        self.assertAlmostEqual(
            by_lambda["lambda_0.1"]["steady_sigma"],
            0.229, places=3)
        self.assertAlmostEqual(
            by_lambda["lambda_0.05"][
                "points_to_90_percent_of_step"],
            44.891, places=3)
        self.assertAlmostEqual(
            by_lambda["lambda_0.05"][
                "steady_exceedance_percent"][
                "shift_sigma_0.5"], 54.875, places=3)
        self.assertAlmostEqual(
            by_lambda["lambda_1"][
                "steady_exceedance_percent"][
                "shift_sigma_0.5"], 0.644, places=3)
        self.assertAlmostEqual(
            by_lambda["lambda_0.05"][
                "mean_crossing_points_at_3sigma_limit"][
                "shift_sigma_0.5"], 63.133, places=3)
        self.assertIsNone(
            by_lambda["lambda_0.1"][
                "mean_crossing_points_at_3sigma_limit"][
                "shift_sigma_0.5"])
        startup = block["startup_lambda_0.1"]
        self.assertAlmostEqual(
            startup["points_5"]["sigma_ratio_to_steady"],
            0.807, places=3)
        self.assertAlmostEqual(
            startup["points_20"][
                "false_exceedance_percent_steady_limits"],
            0.251, places=3)
        correlated = block["autocorrelated_lambda_0.1"]
        self.assertAlmostEqual(
            correlated["autocorrelation_0.8"][
                "false_exceedance_percent"], 22.612,
            places=3)
        echo = block[
            "echo_after_shift_ends_lambda_0.1_percent"]
        self.assertAlmostEqual(
            echo["points_later_10"], 34.868, places=3)
        cusum = block["cusum_noise_free_crossing_points"]
        self.assertAlmostEqual(
            cusum["k_0.25_h_4"]["shift_sigma_0.5"],
            16.0, places=6)
        self.assertIsNone(
            cusum["k_0.5_h_4"]["shift_sigma_0.5"])
        head = block[
            "cusum_head_start_half_h_crossing_points"]
        self.assertAlmostEqual(
            head["k_0.25_h_4"]["shift_sigma_1"],
            2.667, places=3)
        effective = block[
            "effective_small_shift_monitoring_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 54.0, places=6)
        with self.assertRaises(ValueError):
            ewma_cusum_sensitivity(assumed_lambdas=(0.0,))
        with self.assertRaises(ValueError):
            ewma_cusum_sensitivity(assumed_lambdas=(1.5,))
        with self.assertRaises(ValueError):
            ewma_cusum_sensitivity(
                assumed_autocorrelations=(1.0,))
    def test_accepted_lot_is_not_a_good_lot(self):
        block = acceptance_sampling_sensitivity()[
            "acceptance_sampling"]
        plans = block["acceptance_percent_by_plan"]
        self.assertAlmostEqual(
            plans["n_100_c_2"]["defect_percent_1"],
            92.063, places=3)
        self.assertAlmostEqual(
            plans["n_100_c_2"]["defect_percent_5"],
            11.826, places=3)
        self.assertAlmostEqual(
            plans["n_20_c_0"]["defect_percent_5"],
            35.849, places=3)
        self.assertAlmostEqual(
            plans["n_500_c_10"]["defect_percent_5"],
            0.046, places=3)
        # bigger n with higher c/n is more lenient
        self.assertGreater(
            plans["n_200_c_5"]["defect_percent_2"],
            plans["n_100_c_2"]["defect_percent_2"])
        zero = block[
            "zero_acceptance_n_for_pa_5_percent"]
        self.assertEqual(zero["defect_percent_1"], 299)
        self.assertEqual(zero["defect_percent_10"], 29)
        ati = block["rectifying_ati_lot_1000"]
        self.assertAlmostEqual(
            ati["n_100_c_2"]["defect_percent_5"],
            893.563, places=3)
        aoql = block["aoql_large_lot"]
        self.assertAlmostEqual(
            aoql["n_100_c_2"]["aoql_percent"],
            1.369, places=3)
        self.assertGreater(
            aoql["n_200_c_5"]["aoql_percent"],
            aoql["n_100_c_2"]["aoql_percent"])
        sens = block[
            "inspector_sensitivity_n_100_c_2_"
            "defect_5_percent"]
        self.assertAlmostEqual(
            sens["sensitivity_0.5"], 54.219, places=3)
        fp = block[
            "false_positive_n_100_c_2_"
            "defect_1_percent_sensitivity_0.9"]
        self.assertAlmostEqual(
            fp["false_positive_percent_2"],
            44.761, places=3)
        clustered = block[
            "clustered_defects_n_100_c_2_percent"]
        self.assertAlmostEqual(
            clustered["half_clean_half_10_percent"],
            50.097, places=3)
        self.assertAlmostEqual(
            clustered[
                "mixture_90_at_1_10_at_41_percent"],
            82.856, places=3)
        effective = block[
            "effective_lot_screening_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 61.2, places=6)
        with self.assertRaises(ValueError):
            acceptance_sampling_sensitivity(
                assumed_plans=((10, 11),))
        with self.assertRaises(ValueError):
            acceptance_sampling_sensitivity(
                assumed_defect_percents=(101.0,))
    def test_smaller_average_sample_is_not_same_plan(self):
        block = double_sampling_sensitivity()[
            "double_sampling"]
        rows = block["acceptance_percent_by_defect"]
        self.assertAlmostEqual(
            rows["defect_percent_1"][
                "double_50_0_3_50_2"], 92.899, places=3)
        self.assertAlmostEqual(
            rows["defect_percent_5"][
                "double_50_0_3_50_2"], 15.362, places=3)
        self.assertAlmostEqual(
            rows["defect_percent_5"]["single_100_2"],
            11.826, places=3)
        # more lenient than single at every stated point
        for row in rows.values():
            self.assertGreater(
                row["double_50_0_3_50_2"],
                row["single_100_2"])
        self.assertAlmostEqual(
            rows["defect_percent_2"][
                "average_sample_number"], 77.870, places=3)
        self.assertAlmostEqual(
            block["maximum_asn"]["asn"], 79.696, places=3)
        self.assertAlmostEqual(
            block["maximum_asn"]["at_defect_percent"],
            2.83, places=2)
        self.assertAlmostEqual(
            rows["defect_percent_5"]["curtailed_asn"],
            53.538, places=3)
        bias = block["second_sample_bias_percent"]
        self.assertAlmostEqual(
            bias["defect_percent_5"][
                "second_share_factor_0"], 54.053, places=3)
        self.assertAlmostEqual(
            bias["defect_percent_5"][
                "second_share_factor_0.5"], 28.087, places=3)
        again = block[
            "re_presented_lot_defect_5_percent"]
        self.assertAlmostEqual(
            again["attempts_5"], 56.565, places=3)
        self.assertAlmostEqual(
            again["attempts_10"], 81.134, places=3)
        effective = block[
            "effective_staged_screening_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 57.375, places=6)
        with self.assertRaises(ValueError):
            double_sampling_sensitivity(
                assumed_defect_percents=(101.0,))
    def test_sequential_sampling_nominal_is_not_delivered(self):
        block = sequential_sampling_sensitivity()[
            "sequential_sampling"]
        bounds = block["boundaries"]
        self.assertAlmostEqual(
            bounds["upper_llr"], 2.944439, places=6)
        self.assertEqual(
            bounds["good_units_to_accept_alone"], 72)
        rows = block["acceptance_percent_by_defect"]
        self.assertAlmostEqual(
            rows["defect_percent_1"][
                "rejection_percent"], 2.886, places=3)
        self.assertAlmostEqual(
            rows["defect_percent_5"][
                "acceptance_percent"], 4.990, places=3)
        self.assertAlmostEqual(
            rows["defect_percent_2"][
                "average_sample_number"], 155.58, places=2)
        self.assertAlmostEqual(
            block["maximum_asn"]["asn"], 158.80, places=2)
        fixed = block["smallest_fixed_plan"]
        self.assertEqual(fixed["n"], 181)
        self.assertEqual(fixed["acceptance_number"], 4)
        trunc = block["truncation_undecided_percent"]
        self.assertAlmostEqual(
            trunc["cap_100"]["defect_percent_2"],
            63.431, places=3)
        self.assertAlmostEqual(
            trunc["cap_200"]["defect_percent_2"],
            22.846, places=3)
        peek = block[
            "naive_peeking_false_reject_percent"]
        self.assertAlmostEqual(
            peek["up_to_100"], 26.876, places=3)
        self.assertAlmostEqual(
            peek["up_to_200"], 31.110, places=3)
        effective = block[
            "effective_sequential_screening_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 54.0, places=6)
        with self.assertRaises(ValueError):
            sequential_sampling_sensitivity(
                assumed_defect_percents=(101.0,))
    def test_variables_sampling_measuring_needs_sigma(self):
        block = variables_sampling_sensitivity()[
            "variables_sampling"]
        known = block["known_sigma_plan"]
        self.assertEqual(known["n"], 24)
        self.assertAlmostEqual(known["k"], 1.985601, places=6)
        self.assertAlmostEqual(
            known["consumer_risk_percent"], 4.753, places=3)
        unknown = block["unknown_sigma_plan"]
        self.assertEqual(unknown["n"], 70)
        self.assertAlmostEqual(
            unknown["consumer_risk_percent"], 4.986, places=3)
        ratios = block["sample_size_ratios"]
        self.assertAlmostEqual(
            ratios["attributes_over_known_sigma"], 7.542,
            places=3)
        self.assertAlmostEqual(
            ratios["unknown_over_known_sigma"], 2.917, places=3)
        miss = block["sigma_misspecification_known_plan"]
        self.assertAlmostEqual(
            miss["true_sigma_ratio_1.25"][
                "acceptance_percent_truly_5_percent"],
            60.879, places=3)
        self.assertAlmostEqual(
            miss["true_sigma_ratio_1.5"][
                "true_defect_percent_at_nominal_distance"],
            6.046, places=3)
        shapes = block["defect_percent_same_q_by_shape"]
        self.assertAlmostEqual(shapes["normal"], 1.0, places=6)
        self.assertAlmostEqual(shapes["laplace"], 1.863, places=3)
        self.assertEqual(shapes["uniform"], 0.0)
        gauge = block["measurement_error_unknown_plan"]
        self.assertAlmostEqual(
            gauge["gauge_ratio_0.5"][
                "acceptance_percent_at_1_percent"],
            68.368, places=3)
        self.assertAlmostEqual(
            gauge["gauge_ratio_1"][
                "acceptance_percent_at_1_percent"],
            4.992, places=3)
        wander = block["sample_sigma_wander"]
        self.assertAlmostEqual(
            wander["n_24"]["percent_below_0_8_sigma"],
            9.561, places=3)
        effective = block[
            "effective_variables_screening_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 47.25, places=6)
        with self.assertRaises(ValueError):
            variables_sampling_sensitivity(
                assumed_defect_percents=(101.0,))
    def test_skip_lot_saving_depends_on_quality(self):
        block = skip_lot_inspection_sensitivity()[
            "skip_lot_inspection"]
        steady = block["steady_state_by_defect"]
        self.assertAlmostEqual(
            steady["defect_percent_0.5"][
                "inspected_share_percent"], 27.756, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_1"][
                "inspected_share_percent"], 43.251, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_1"][
                "qualification_run_percent"], 43.736, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_2"][
                "outgoing_defect_percent"], 1.390, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_5"][
                "lot_acceptance_percent"], 11.826, places=3)
        shift = block["shift_from_skip_phase"][
            "defect_percent_2"]
        self.assertAlmostEqual(
            shift["fraction_0.25"][
                "mean_lots_to_rejection"], 12.372, places=3)
        self.assertAlmostEqual(
            shift["fraction_1"][
                "percent_surviving_10_lots"], 2.013, places=3)
        self.assertAlmostEqual(
            block["shift_from_skip_phase"][
                "defect_percent_5"]["fraction_0.1"][
                "percent_surviving_10_lots"], 39.730, places=3)
        clustered = block["clustered_stream"]
        self.assertAlmostEqual(
            clustered["bad_lot_pass_percent_skip_phase"],
            75.049, places=3)
        self.assertAlmostEqual(
            clustered[
                "outgoing_defect_percent_full_inspection"],
            0.002, places=3)
        effective = block[
            "effective_skip_lot_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            skip_lot_inspection_sensitivity(
                assumed_defect_percents=(101.0,))

    def test_continuous_sampling_fraction_is_not_average(self):
        block = continuous_sampling_sensitivity()[
            "continuous_sampling"]
        steady = block["steady_state_by_defect"]
        self.assertAlmostEqual(
            steady["defect_percent_1"][
                "average_fraction_inspected_percent"],
            15.516, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_1"][
                "outgoing_defect_percent"], 0.845, places=3)
        self.assertAlmostEqual(
            steady["defect_percent_5"][
                "average_fraction_inspected_percent"],
            59.084, places=3)
        self.assertAlmostEqual(
            block["aoql"]["outgoing_defect_percent"],
            2.157, places=3)
        self.assertAlmostEqual(
            block["clearance_variants_at_1_percent"][
                "clearance_200"][
                "average_fraction_inspected_percent"],
            45.335, places=3)
        self.assertAlmostEqual(
            block["fraction_variants_at_1_percent"][
                "fraction_0.02"]["outgoing_defect_percent"],
            0.967, places=3)
        self.assertAlmostEqual(
            block["expected_defects_passed_before_sampled"][
                "fraction_0.1"], 9.0, places=6)
        shift = block["shift_from_sampling_phase"][
            "defect_percent_5"]["fraction_0.1"]
        self.assertAlmostEqual(
            shift["mean_units_to_sampled_defect"],
            200.0, places=6)
        self.assertAlmostEqual(
            shift["percent_surviving_100_units"],
            60.577, places=3)
        self.assertAlmostEqual(
            block["burst_escape_percent"]["burst_20"][
                "fraction_0.1"], 12.158, places=3)
        self.assertAlmostEqual(
            block["sensitivity_variants_at_1_percent"][
                "sensitivity_0.5"][
                "average_fraction_inspected_percent"],
            12.492, places=3)
        effective = block[
            "effective_continuous_sampling_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            continuous_sampling_sensitivity(
                assumed_defect_percents=(101.0,))

    def test_chain_sampling_history_is_not_sample_size(self):
        block = chain_sampling_sensitivity()[
            "chain_sampling"]
        acc = block["acceptance_by_defect"]
        self.assertAlmostEqual(
            acc["defect_percent_1"]["acceptance_percent"],
            99.230, places=3)
        self.assertAlmostEqual(
            acc["defect_percent_5"]["acceptance_percent"],
            86.812, places=3)
        self.assertAlmostEqual(
            acc["defect_percent_5"][
                "c1_acceptance_percent"], 97.741, places=3)
        self.assertAlmostEqual(
            acc["defect_percent_10"][
                "clean_history_acceptance_percent"],
            91.854, places=3)
        self.assertAlmostEqual(
            block["aoql"]["outgoing_defect_percent"],
            7.169, places=3)
        self.assertAlmostEqual(
            block["chain_variants"]["defect_percent_5"][
                "chain_10"]["acceptance_percent"],
            78.945, places=3)
        self.assertAlmostEqual(
            block["sample_variants_at_5_percent"][
                "sample_20"]["acceptance_percent"],
            37.587, places=3)
        self.assertAlmostEqual(
            block["sensitivity_variants_at_1_percent"][
                "sensitivity_0.5"]["acceptance_percent"],
            99.798, places=3)
        effective = block[
            "effective_chain_sampling_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            chain_sampling_sensitivity(
                assumed_defect_percents=(101.0,))
    def test_switching_rules_earned_severity_lags_quality(self):
        block = switching_rules_sensitivity()[
            "switching_rules"]
        by = block["by_defect"]
        self.assertAlmostEqual(
            by["defect_percent_1"][
                "overall_acceptance_percent"],
            98.356, places=3)
        self.assertAlmostEqual(
            by["defect_percent_1"]["average_sample_size"],
            24.640, places=3)
        self.assertAlmostEqual(
            by["defect_percent_2"][
                "long_run_share_percent_by_mode"]["reduced"],
            47.564, places=3)
        self.assertAlmostEqual(
            by["defect_percent_5"][
                "overall_acceptance_percent"],
            36.171, places=3)
        self.assertAlmostEqual(
            by["defect_percent_5"][
                "acceptance_percent_by_mode"]["reduced"],
            73.584, places=3)
        self.assertAlmostEqual(
            block["triggers"]["defect_percent_5"][
                "still_reduced_after_5_lots_percent"],
            21.573, places=3)
        self.assertAlmostEqual(
            block["triggers"]["defect_percent_2"][
                "discontinuation_within_10_tightened_percent"],
            49.949, places=3)
        self.assertAlmostEqual(
            block["clustered_at_mean_5_percent"][
                "tightened_half_clean_half_10_percent"],
            51.689, places=3)
        effective = block[
            "effective_switching_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            switching_rules_sensitivity(
                assumed_defect_percents=(101.0,))

    def test_finite_lot_binomial_premise_is_not_the_lot(self):
        block = finite_lot_sampling_sensitivity()[
            "finite_lot_sampling"]
        by = block["by_defect"]
        self.assertAlmostEqual(
            by["defect_percent_2"][
                "binomial_acceptance_percent"],
            92.157, places=3)
        self.assertAlmostEqual(
            by["defect_percent_2"][
                "exact_acceptance_percent_by_lot_size"][
                "lot_100"]["acceptance_percent"],
            100.0, places=3)
        self.assertAlmostEqual(
            by["defect_percent_10"][
                "exact_acceptance_percent_by_lot_size"][
                "lot_100"]["acceptance_percent"],
            4.582, places=3)
        self.assertAlmostEqual(
            by["defect_percent_10"][
                "exact_acceptance_percent_by_lot_size"][
                "lot_1000"]["acceptance_percent"],
            10.564, places=3)
        self.assertAlmostEqual(
            block["finite_population_correction"][
                "lot_100"], 0.711, places=3)
        self.assertAlmostEqual(
            block["granularity_lot_100"][
                "defective_units_3"], 87.879, places=3)
        self.assertAlmostEqual(
            block["rectification_by_lot_size"]["lot_500"][
                "defect_percent_5"][
                "average_total_inspection_units"],
            259.559, places=3)
        self.assertAlmostEqual(
            block["rectification_by_lot_size"]["lot_100"][
                "aoql"]["aoql_percent"], 1.383, places=3)
        self.assertAlmostEqual(
            block["sensitivity_variants"][
                "census_lot_100_defects_5"][
                "sensitivity_0.5"], 50.0, places=3)
        effective = block[
            "effective_finite_lot_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            finite_lot_sampling_sensitivity(
                assumed_defect_percents=(101.0,))

    def test_stratified_strata_are_not_weights(self):
        block = stratified_sampling_sensitivity()[
            "stratified_sampling"]
        designs = block["designs"]
        self.assertAlmostEqual(
            block["assumed_strata"][
                "overall_defect_percent"], 2.85, places=6)
        self.assertAlmostEqual(
            designs["proportional"][
                "variance_percent_of_simple_random"],
            93.742, places=3)
        self.assertAlmostEqual(
            designs["neyman"][
                "variance_percent_of_simple_random"],
            75.352, places=3)
        self.assertAlmostEqual(
            designs["equal_weighted"][
                "standard_error_percentage_points"],
            1.511, places=3)
        self.assertAlmostEqual(
            block["unweighted_equal_allocation_"
                  "estimate_percent"], 7.0, places=6)
        self.assertAlmostEqual(
            block["heterogeneity_variants"]["homogeneous"][
                "proportional_variance_percent_of_"
                "simple_random"], 100.0, places=3)
        self.assertAlmostEqual(
            block["heterogeneity_variants"][
                "extreme_1_1_1_80"][
                "proportional_variance_percent_of_"
                "simple_random"], 36.993, places=3)
        self.assertAlmostEqual(
            block["cost_variants"][
                "neyman_variance_at_proportional_budget_"
                "percent_of_proportional"], 101.512, places=3)
        self.assertAlmostEqual(
            block["weight_failure_variants"][
                "smallest_stratum_dropped_estimate_percent"],
            1.947, places=3)
        self.assertAlmostEqual(
            block["smallest_stratum_variants"]["sample_5"][
                "zero_defects_probability_percent"],
            32.768, places=3)
        self.assertAlmostEqual(
            block["misclassification_variants"][
                "shuffled_0.5"], 98.435, places=3)
        effective = block[
            "effective_stratified_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            stratified_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_cluster_units_are_not_observations(self):
        block = cluster_sampling_sensitivity()[
            "cluster_sampling"]
        self.assertAlmostEqual(
            block["assumed_design"][
                "simple_random_standard_error_"
                "percentage_points"], 1.541, places=3)
        designs = block["designs"]
        self.assertAlmostEqual(
            designs["cluster_size_10"]["by_rho"]["rho_0.1"][
                "design_effect"], 1.9, places=6)
        self.assertAlmostEqual(
            designs["cluster_size_20"]["by_rho"]["rho_0.2"][
                "effective_sample_units"], 41.667, places=3)
        self.assertAlmostEqual(
            designs["cluster_size_50"]["by_rho"]["rho_0.2"][
                "standard_error_percentage_points"],
            5.065, places=3)
        self.assertAlmostEqual(
            designs["cluster_size_20"]["by_rho"]["rho_1"][
                "effective_sample_units"], 10.0, places=6)
        exceeds = block[
            "estimate_above_8_percent_probability_percent"]
        self.assertAlmostEqual(
            exceeds["simple_random"], 2.579, places=3)
        self.assertAlmostEqual(
            exceeds["m20_rho_0.2"], 18.713, places=3)
        self.assertAlmostEqual(
            block["raw_units_for_1_point_standard_error"][
                "m50_rho_0.2"], 5130.0, places=6)
        self.assertAlmostEqual(
            block["budget_variants_rho_0.1"][
                "cluster_size_13"][
                "effective_sample_units"], 179.1, places=1)
        self.assertAlmostEqual(
            block["optimal_cluster_size_by_rho"]["rho_0.1"],
            13.416, places=3)
        two_point = block["two_point_cluster_variants"]
        self.assertAlmostEqual(
            two_point["zero_defects_probability_percent"][
                "clusters_10_of_20"], 0.098, places=3)
        self.assertAlmostEqual(
            two_point[
                "estimate_at_or_below_2_percent_"
                "probability_percent"]["clusters_10_of_20"],
            5.469, places=3)
        self.assertAlmostEqual(
            block["unequal_cluster_size_variants"][
                "unweighted_cluster_mean_percent"],
            11.0, places=6)
        self.assertAlmostEqual(
            block["variance_estimate_relative_sd_percent"][
                "clusters_4"], 81.6, places=1)
        self.assertAlmostEqual(
            block["dropped_cluster_variants"][
                "good_cluster_dropped_percent"],
            5.444, places=3)
        effective = block[
            "effective_cluster_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            cluster_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_systematic_interval_is_a_hypothesis(self):
        block = systematic_sampling_sensitivity()[
            "systematic_sampling"]
        periods = block["period_variants"]
        period10 = periods["period_10_one_defective"]
        self.assertAlmostEqual(
            period10["true_percent"], 10.0, places=6)
        self.assertEqual(
            period10["estimates_by_start_percent"],
            [100.0] + [0.0] * 9)
        self.assertAlmostEqual(
            period10[
                "sd_over_starts_percentage_points"],
            30.0, places=6)
        self.assertAlmostEqual(
            period10["variance_ratio_vs_simple_random"],
            100.0, places=6)
        self.assertAlmostEqual(
            periods["period_5_one_defective"][
                "sd_over_starts_percentage_points"],
            40.0, places=6)
        self.assertAlmostEqual(
            periods["period_20_two_adjacent"][
                "sd_over_starts_percentage_points"],
            20.0, places=6)
        self.assertAlmostEqual(
            periods["period_9_one_defective"][
                "sd_over_starts_percentage_points"],
            0.4, places=6)
        self.assertAlmostEqual(
            periods[
                "first_half_clean_second_half_defective"][
                "sd_over_starts_percentage_points"],
            0.0, places=6)
        limit = block["period_10_against_8_percent_limit"]
        self.assertAlmostEqual(
            limit["systematic_pass_percent_of_starts"],
            90.0, places=6)
        self.assertAlmostEqual(
            limit[
                "simple_random_pass_probability_percent"],
            32.087, places=3)
        trend = block["trend_variant"]
        self.assertAlmostEqual(
            trend["sd_over_starts"], 0.002872, places=6)
        self.assertAlmostEqual(
            block["replicated_start_variants_period_10"][
                "subsamples_5"][
                "zero_estimate_probability_percent"],
            59.049, places=3)
        self.assertAlmostEqual(
            block["jittered_block_variant_period_10"][
                "at_most_5_percent_probability_percent"],
            5.758, places=3)
        self.assertEqual(
            block["nondivisible_list_variant"][
                "sample_sizes_by_start"],
            [103] * 5 + [102] * 5)
        effective = block[
            "effective_systematic_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            systematic_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_quota_margins_are_not_probabilities(self):
        block = quota_sampling_sensitivity()[
            "quota_sampling"]
        self.assertAlmostEqual(
            block["assumed_design"]["true_percent"],
            5.6, places=6)
        fills = block["margin_only_fills_percent"]
        self.assertAlmostEqual(
            fills["equal_cells_25_each"], 11.0, places=6)
        self.assertAlmostEqual(
            fills["diagonal_only"], 2.0, places=6)
        self.assertAlmostEqual(
            fills["off_diagonal_only"], 20.0, places=6)
        self.assertAlmostEqual(
            fills["raking_equal_cells_to_margins"],
            11.0, places=6)
        stratified = block[
            "stratified_random_within_cells"]
        self.assertAlmostEqual(
            stratified[
                "standard_error_percentage_points"],
            2.184, places=3)
        self.assertAlmostEqual(
            stratified[
                "bias_in_stratified_standard_errors"],
            2.473, places=3)
        self.assertAlmostEqual(
            block["within_cell_convenience_percent"][
                "rate_factor_0.5"], 2.8, places=6)
        availability = block[
            "availability_selection_percent"]
        self.assertAlmostEqual(
            availability["relative_availability_0.25"],
            2.703, places=3)
        self.assertAlmostEqual(
            availability["relative_availability_4"],
            30.769, places=3)
        shrink = block["bias_does_not_shrink_with_n"]
        self.assertAlmostEqual(
            shrink["observed_percent"], 2.174, places=3)
        self.assertAlmostEqual(
            shrink[
                "truth_in_nominal_standard_errors_n_400"],
            10.733, places=3)
        easy = block["easy_part_fill_percent"]
        self.assertAlmostEqual(
            easy["fill_fraction_0.8"], 0.0, places=6)
        self.assertAlmostEqual(
            easy["fill_fraction_0.9"], 5.556, places=3)
        self.assertAlmostEqual(
            block["substitution_percent"][
                "hard_quota_substituted_0.5"],
            6.0, places=6)
        bound = block["zero_inclusion_bound"]
        self.assertEqual(bound["bound_percent"], [2.0, 22.0])
        self.assertAlmostEqual(
            block["inspector_discretion"][
                "variance_ratio"], 7.111, places=3)
        effective = block[
            "effective_quota_control_percent"]
        self.assertAlmostEqual(
            effective["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            quota_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_pps_size_is_a_prediction(self):
        block = pps_sampling_sensitivity()["pps_sampling"]
        design = block["assumed_design"]
        self.assertAlmostEqual(design["true_percent"], 6.0, places=6)
        self.assertAlmostEqual(
            design["unweighted_cluster_mean_percent"],
            16.5, places=6)
        se = block["standard_errors_percentage_points"]
        self.assertAlmostEqual(
            se["pps_hansen_hurwitz"], 1.565, places=3)
        self.assertAlmostEqual(
            se["equal_probability_expansion"], 0.447, places=3)
        self.assertAlmostEqual(
            se["pps_to_equal_probability_ratio"], 3.5, places=6)
        self.assertAlmostEqual(
            se["pps_constant_rate_6_percent"], 0.0, places=6)
        self.assertAlmostEqual(
            se["equal_probability_constant_rate"],
            2.012, places=3)
        second = block["second_stage"]
        self.assertAlmostEqual(
            second["unit_inclusion_percent_fixed_take"],
            2.0, places=6)
        self.assertAlmostEqual(
            second["unweighted_reading_fixed_fraction_percent"],
            2.769, places=3)
        stale = block["stale_size_measure"]
        self.assertAlmostEqual(
            stale["unweighted_cluster_mean_reading_percent"],
            8.333, places=3)
        self.assertAlmostEqual(
            stale["correctly_weighted_se_percentage_points"],
            0.949, places=3)
        dup = block["duplicates_with_replacement"]
        self.assertAlmostEqual(
            dup["expected_distinct_clusters"], 15.066, places=3)
        self.assertAlmostEqual(
            dup["no_small_cluster_percent"], 1.153, places=3)
        self.assertEqual(
            block["certainty_cluster"]["n_times_share"], 8.0)
        self.assertEqual(
            block["zero_recorded_size_bound"]["bound_percent"],
            [2.7, 12.7])
        self.assertAlmostEqual(
            block["weight_variation"][
                "kish_design_effect_expected_composition"],
            3.25, places=6)
        self.assertAlmostEqual(
            block["effective_pps_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            pps_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_two_phase_screen_is_a_stratifier(self):
        block = two_phase_sampling_sensitivity()[
            "two_phase_sampling"]
        design = block["assumed_design"]
        self.assertAlmostEqual(
            design["proxy_positive_share_percent"],
            13.5, places=6)
        self.assertAlmostEqual(
            design["defect_rate_proxy_positive_percent"],
            29.630, places=3)
        self.assertAlmostEqual(
            design["defect_rate_proxy_negative_percent"],
            1.156, places=3)
        se = block["standard_errors_percentage_points"]
        self.assertAlmostEqual(
            se["two_phase_optimal_allocation"],
            0.786, places=3)
        self.assertAlmostEqual(
            se["gold_standard_only"], 0.890, places=3)
        self.assertAlmostEqual(
            se["useless_proxy_50_50"], 1.090, places=3)
        self.assertAlmostEqual(
            se["phase2_proportional_allocation"],
            0.975, places=3)
        self.assertAlmostEqual(
            se["optimal_allocation_positive_share_percent"],
            40.0, places=3)
        short = block["shortcut_readings_percent"]
        self.assertAlmostEqual(
            short["verify_positives_only_sensitivity_80"],
            4.0, places=6)
        self.assertAlmostEqual(
            short["pooled_verified_unweighted"],
            12.545, places=3)
        self.assertAlmostEqual(
            short["differential_nonresponse_weighted"],
            3.118, places=3)
        self.assertAlmostEqual(
            short["drifted_sensitivity_50_old_calibration"],
            4.573, places=3)
        self.assertAlmostEqual(
            block["effective_two_phase_control_percent"][
                "scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            two_phase_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_capture_recapture_overlap_is_assumption(self):
        block = capture_recapture_sensitivity()[
            "capture_recapture"]
        design = block["assumed_design"]
        self.assertAlmostEqual(design["union_seen"], 580.0, places=6)
        self.assertAlmostEqual(
            design["seen_by_neither"], 420.0, places=6)
        est = block["estimators"]
        self.assertAlmostEqual(
            est["lincoln_petersen"], 1000.0, places=6)
        self.assertAlmostEqual(est["chapman"], 996.529, places=3)
        self.assertAlmostEqual(
            est["chapman_standard_error"], 58.359, places=3)
        small = block["small_overlap"]
        self.assertAlmostEqual(
            small["zero_overlap_percent"], 7.198, places=3)
        self.assertAlmostEqual(
            small["at_most_two_percent"], 53.750, places=3)
        self.assertAlmostEqual(
            small["chapman_by_overlap"]["overlap_0"],
            2600.0, places=6)
        dep = block["dependence_odds_ratio"]
        self.assertAlmostEqual(
            dep["odds_ratio_2"]["estimate"], 772.311, places=3)
        self.assertAlmostEqual(
            dep["odds_ratio_0.5"]["estimate"], 1386.546, places=3)
        het = block["heterogeneity"]
        self.assertAlmostEqual(
            het["pooled_estimate"], 640.0, places=6)
        self.assertAlmostEqual(
            het["hard_standard_error"], 144.571, places=3)
        self.assertAlmostEqual(
            block["lower_bound_without_independence"],
            580.0, places=6)
        self.assertAlmostEqual(
            block["effective_capture_recapture_control_percent"][
                "scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            capture_recapture_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_snowball_rds_network_is_assumption(self):
        block = snowball_rds_sensitivity()["snowball_rds"]
        self.assertAlmostEqual(
            block["naive_pool_share_a_percent"],
            33.333, places=3)
        self.assertAlmostEqual(
            block["stationary_share_a_percent"],
            33.333, places=3)
        self.assertAlmostEqual(
            block["inverse_degree_estimate_percent"],
            20.0, places=6)
        self.assertAlmostEqual(
            block["equilibrium_rds1_estimate_percent"],
            20.0, places=6)
        mis = block["degree_misreport_percent"]
        self.assertAlmostEqual(
            mis["a_reports_half"], 33.333, places=3)
        self.assertAlmostEqual(
            mis["a_reports_double"], 11.111, places=3)
        seeds = block["seed_dependence_all_a_seeds_percent"]
        self.assertAlmostEqual(seeds["wave_5"], 44.538, places=3)
        self.assertAlmostEqual(seeds["wave_10"], 35.217, places=3)
        bottle = block["bottleneck_cross_2_percent"]
        self.assertAlmostEqual(
            bottle["all_a_seeds_wave_10_percent"],
            83.242, places=3)
        chain = block["chain_survival"]
        self.assertAlmostEqual(
            chain["expected_participants_5_seeds_by_wave_8"],
            374.434, places=3)
        self.assertAlmostEqual(
            chain["expected_participants_ever_30_percent"],
            50.0, places=6)
        self.assertAlmostEqual(
            block["differential_redemption_stationary_percent"],
            62.069, places=3)
        self.assertAlmostEqual(
            block["duplicates_10_percent_all_a_percent"],
            35.484, places=3)
        prec = block["precision"]
        self.assertAlmostEqual(
            prec["design_effect"], 5.667, places=3)
        self.assertAlmostEqual(
            prec["effective_n_of_400"], 70.588, places=3)
        self.assertAlmostEqual(
            prec["standard_error_adjusted_points"],
            4.761, places=3)
        self.assertAlmostEqual(
            block["effective_snowball_control_percent"][
                "scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            snowball_rds_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_adaptive_cluster_sampling_cluster_is_assumption(self):
        block = adaptive_cluster_sampling_sensitivity()[
            "adaptive_cluster_sampling"]
        touch = block["touch_probability_percent"]
        self.assertAlmostEqual(touch["network_10"], 65.307, places=3)
        self.assertAlmostEqual(touch["network_50"], 99.552, places=3)
        self.assertAlmostEqual(
            block["expected_final_sample_units"], 127.654, places=3)
        self.assertAlmostEqual(
            block["expected_final_sample_with_edge_units"],
            173.369, places=3)
        naive = block["naive_final_sample_reading"]
        self.assertAlmostEqual(naive["total_estimate"], 255.799, places=3)
        self.assertAlmostEqual(
            block["simple_random_sampling"][
                "standard_error_of_total"], 20.686, places=3)
        ht = block["horvitz_thompson_5_networks_of_10"]
        self.assertAlmostEqual(
            ht["standard_error_of_total"], 16.101, places=3)
        self.assertGreater(
            ht["variance_times_expected_cost_with_edge"],
            block["variance_times_cost_simple_random"])
        clus = block["clustering_sensitivity"]
        self.assertAlmostEqual(
            clus["10_networks_of_5"]["standard_error_of_total"],
            18.614, places=3)
        self.assertAlmostEqual(
            clus["1_network_of_50"]["standard_error_of_total"],
            3.353, places=3)
        self.assertAlmostEqual(
            block["probability_all_5_networks_trigger_percent"],
            11.501, places=3)
        self.assertAlmostEqual(
            block["effective_adaptive_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            adaptive_cluster_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_ranked_set_sampling_ranking_is_assumption(self):
        block = ranked_set_sampling_sensitivity()[
            "ranked_set_sampling"]
        self.assertAlmostEqual(
            block["balanced_m3_r10"]["standard_error"],
            0.037268, places=6)
        self.assertAlmostEqual(
            block["simple_random_sampling_30"][
                "standard_error"],
            0.052705, places=6)
        sizes = block["set_size_sensitivity_at_30_measured"]
        self.assertAlmostEqual(
            sizes["m_5"]["standard_error"], 0.030429, places=6)
        self.assertAlmostEqual(
            sizes["m_10"]["relative_precision"], 5.5, places=6)
        self.assertEqual(sizes["m_10"]["screened_units"], 300)
        rho = block["imperfect_ranking"]
        self.assertAlmostEqual(
            rho["rho_0.8"]["variance_factor_vs_srs"],
            0.68, places=6)
        self.assertAlmostEqual(
            rho["rho_0"]["standard_error"], 0.052705, places=6)
        cost = block["screening_cost"]
        self.assertLess(
            cost["s_0.5"]["srs_standard_error_same_budget"],
            block["balanced_m3_r10"]["standard_error"])
        self.assertAlmostEqual(
            block["breakeven_screening_cost_share_m3"],
            1.0 / 3.0, places=6)
        unb = block["unbalanced_rank_readings"]
        self.assertAlmostEqual(unb["rank_1_only"], 0.25, places=6)
        self.assertGreater(
            unb["median_only_standard_error"],
            block["balanced_m3_r10"]["standard_error"])
        self.assertAlmostEqual(
            unb["extremes_only_exponential_bias_percent"],
            8.333333, places=6)
        self.assertAlmostEqual(
            block["all_tied_set_probability_percent"],
            11.111111, places=6)
        self.assertEqual(
            block["target_standard_error_0_02"][
                "ranked_set_cycles_whole"],
            35)
        self.assertAlmostEqual(
            block["effective_ranked_set_control_percent"][
                "scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            ranked_set_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_latin_hypercube_margin_is_assumption(self):
        block = latin_hypercube_sampling_sensitivity()[
            "latin_hypercube_sampling"]
        add = block["additive_f_x"]
        self.assertAlmostEqual(
            add["lhs_standard_error"], 0.009129, places=6)
        self.assertAlmostEqual(
            add["srs_standard_error"], 0.091287, places=6)
        self.assertAlmostEqual(
            add["relative_precision"], 100.0, places=6)
        sizes = block["size_sensitivity_additive"]
        self.assertAlmostEqual(
            sizes["n_50"]["lhs_standard_error"],
            0.000816, places=6)
        self.assertAlmostEqual(
            block["nonmonotone_f"]["variance_factor_vs_srs"],
            0.0496, places=6)
        inter = block["pure_interaction_f"]
        self.assertGreater(
            inter["lhs_standard_error"],
            inter["srs_standard_error"])
        self.assertAlmostEqual(
            inter["variance_factor_vs_srs"], 1.1089, places=6)
        self.assertAlmostEqual(
            block["joint_cell_coverage"]
            ["inputs_5_occupied_percent"], 0.01, places=6)
        self.assertAlmostEqual(
            block["srs_marginal_miss_probability_percent"]
            ["top_decile"], 34.867844, places=6)
        self.assertAlmostEqual(
            block["pairing"]
            ["sorted_pairing_interaction_reading"],
            0.083333, places=6)
        self.assertAlmostEqual(
            block["centered_midpoint"]
            ["nonmonotone_bias_percent"], -1.0, places=6)
        self.assertAlmostEqual(
            block["replication_price"]["variance_ratio"],
            25.0, places=6)
        self.assertEqual(
            block["target_standard_error_0_01"]
            ["lhs_scenarios_whole"], 10)
        self.assertAlmostEqual(
            block["effective_latin_hypercube_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            latin_hypercube_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_antithetic_reflection_is_assumption(self):
        block = antithetic_variates_sensitivity()[
            "antithetic_variates"]
        lin = block["linear_f_x"]
        self.assertAlmostEqual(
            lin["antithetic_standard_error"], 0.0, places=6)
        self.assertAlmostEqual(
            lin["srs_standard_error"], 0.064550, places=6)
        mono = block["monotone_f_x_squared"]
        self.assertAlmostEqual(
            mono["antithetic_standard_error"],
            0.023570, places=6)
        self.assertAlmostEqual(
            mono["variance_factor_vs_srs"], 0.125, places=6)
        self.assertAlmostEqual(
            mono["pair_correlation"], -0.875, places=6)
        sym = block["symmetric_f"]
        self.assertGreater(
            sym["antithetic_standard_error"],
            sym["srs_standard_error"])
        self.assertAlmostEqual(
            sym["variance_factor_vs_srs"], 2.0, places=6)
        self.assertEqual(sym["independent_values"], 10)
        self.assertAlmostEqual(
            block["naive_independence_error_bar"]
            ["actual_coverage_percent"], 83.423150, places=6)
        self.assertAlmostEqual(
            block["exponential_response"]
            ["variance_factor_vs_srs"], 0.355066, places=6)
        self.assertAlmostEqual(
            block["wrong_centre_reflection"]["bias_percent"],
            18.0, places=6)
        self.assertAlmostEqual(
            block["rare_event_indicator"]
            ["variance_factor_vs_srs"], 0.989899, places=6)
        self.assertEqual(
            block["target_standard_error_0_01_x_squared"]
            ["antithetic_evaluations_whole"], 112)
        self.assertAlmostEqual(
            block["effective_antithetic_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            antithetic_variates_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_control_variate_known_mean_is_assumption(self):
        block = control_variates_sensitivity()[
            "control_variates"]
        opt = block["optimal_beta"]
        self.assertAlmostEqual(opt["beta"], 1.0, places=6)
        self.assertAlmostEqual(
            opt["correlation"], 0.968246, places=6)
        self.assertAlmostEqual(
            opt["variance_factor_vs_srs"], 0.0625, places=6)
        self.assertAlmostEqual(
            opt["control_variate_standard_error"],
            0.016667, places=6)
        self.assertAlmostEqual(
            opt["srs_standard_error"], 0.066667, places=6)
        self.assertAlmostEqual(
            block["correlation_ladder"]["rho_0.5"]
            ["variance_factor_vs_srs"], 0.75, places=6)
        self.assertAlmostEqual(
            block["beta_misspecification"]["beta_2"]
            ["variance_factor_vs_srs"], 1.0, places=6)
        self.assertAlmostEqual(
            block["beta_misspecification"]["beta_-1"]
            ["variance_factor_vs_srs"], 3.8125, places=6)
        self.assertAlmostEqual(
            block["wrong_known_mean"]["delta_0.05"]
            ["actual_coverage_percent"], 14.916960, places=6)
        self.assertAlmostEqual(
            block["estimated_beta_pilot"]["pilot_5"]
            ["variance_inflation_factor"], 1.2, places=6)
        self.assertAlmostEqual(
            block["noisy_control"]
            ["noise_variance_ratio_1"]
            ["variance_factor_vs_srs"], 0.531250, places=6)
        self.assertAlmostEqual(
            block["cost_tradeoff"]
            ["breakeven_cost_multiplier"], 16.0, places=6)
        self.assertEqual(
            block["target_standard_error_0_01"]
            ["control_variate_evaluations_whole"], 56)
        self.assertAlmostEqual(
            block["effective_control_variate_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            control_variates_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_importance_sampling_proposal_is_assumption(self):
        block = importance_sampling_sensitivity()[
            "importance_sampling"]
        centred = block["centred_proposal_mu_3"]
        self.assertAlmostEqual(
            block["assumed_design"]["true_p"],
            0.001349898, places=9)
        self.assertAlmostEqual(
            block["simple_random_sampling"]
            ["relative_standard_error_percent"],
            27.199204, places=6)
        self.assertAlmostEqual(
            centred["variance_factor_vs_srs"],
            0.004579, places=6)
        self.assertAlmostEqual(
            centred["effective_sample_size"],
            2279.375723, places=6)
        self.assertAlmostEqual(
            block["proposal_centre_ladder"]["mu_6"]
            ["variance_factor_vs_srs"], 0.359578, places=6)
        self.assertAlmostEqual(
            centred["unweighted_hit_rate_overstatement_factor"],
            370.398347, places=6)
        self.assertEqual(
            block["proposal_width"]["sigma_0.5"]["variance"],
            "infinite")
        self.assertAlmostEqual(
            block["proposal_width"]["sigma_0.75"]
            ["variance_factor_vs_srs"], 0.003186, places=6)
        self.assertAlmostEqual(
            block["support_cap"]["cap_4"]
            ["bias_percent_of_p"], 2.346195, places=6)
        self.assertAlmostEqual(
            block["support_cap"]["cap_4"]
            ["actual_coverage_percent"], 75.277898, places=6)
        self.assertAlmostEqual(
            block["defensive_mixture"]["weight_cap"],
            10.0, places=6)
        self.assertEqual(
            block["target_relative_standard_error"]
            ["relative_0.05"]
            ["importance_evaluations_whole"], 1355)
        self.assertAlmostEqual(
            block["effective_importance_sampling_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            importance_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_rejection_sampling_envelope_is_assumption(self):
        block = rejection_sampling_sensitivity()[
            "rejection_sampling"]
        correct = block["correct_envelope"]
        self.assertAlmostEqual(
            correct["acceptance_probability"], 0.5, places=6)
        self.assertAlmostEqual(
            correct["mean_standard_error_1000_accepted"],
            0.007454, places=6)
        self.assertAlmostEqual(
            block["steepness_ladder"]["k_9"]
            ["acceptance_probability"], 0.1, places=6)
        self.assertAlmostEqual(
            block["envelope_ladder"]["m_1.5"]
            ["acceptance_probability"], 0.625, places=6)
        self.assertAlmostEqual(
            block["envelope_ladder"]["m_1.5"]
            ["mean_bias_percent"], -2.5, places=6)
        self.assertAlmostEqual(
            block["envelope_ladder"]["m_1"]
            ["tail_bias_percent"], -29.824561, places=6)
        self.assertAlmostEqual(
            block["envelope_ladder"]["m_10"]
            ["mean_bias_percent"], 0.0, places=6)
        self.assertAlmostEqual(
            block["pilot_maximum_envelope"]["pilot_9"]
            ["mean_bias_percent"], -0.454545, places=6)
        self.assertAlmostEqual(
            block["truncated_support"]["sampled_mean"],
            0.6, places=6)
        self.assertEqual(
            block["target_standard_error"]["se_0.01"]
            ["accepted_whole"], 556)
        self.assertAlmostEqual(
            block["effective_rejection_sampling_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            rejection_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_quasi_monte_carlo_discrepancy_is_assumption(self):
        block = quasi_monte_carlo_sensitivity()[
            "quasi_monte_carlo"]
        smooth = block["smooth_x_squared"]
        self.assertAlmostEqual(
            smooth["n_10"]["approximation"], 0.3325,
            places=9)
        self.assertAlmostEqual(
            smooth["n_100"]["error"], -0.000008333,
            places=9)
        self.assertAlmostEqual(
            smooth["n_100"]["monte_carlo_standard_error"],
            0.029814, places=6)
        self.assertEqual(
            block["target_absolute_error_0_001"]
            ["qmc_n_whole"], 10)
        self.assertEqual(
            block["target_absolute_error_0_001"]
            ["monte_carlo_n_whole_for_se"], 88889)
        self.assertAlmostEqual(
            block["step_function"]["n_10"]["bias_percent"],
            18.343195, places=6)
        self.assertAlmostEqual(
            block["step_function"]["n_1000"]["error"],
            -0.0005, places=9)
        self.assertAlmostEqual(
            block["periodic_aliasing_n_10"]["k_10"]
            ["approximation"], 0.0, places=9)
        self.assertAlmostEqual(
            block["periodic_aliasing_n_10"]["k_20"]
            ["bias_percent"], 100.0, places=6)
        self.assertAlmostEqual(
            block["periodic_aliasing_n_10"]["k_10"]
            ["naive_iid_standard_error"], 0.0, places=9)
        self.assertAlmostEqual(
            block["singular_inverse_sqrt"]["n_100"]
            ["bias_percent"], -3.024389, places=6)
        self.assertEqual(
            block["grid_points_10_per_dimension"]["d_5"],
            100000)
        self.assertAlmostEqual(
            block["koksma_hlawka_factor_n_1000"]["d_5"],
            15.728406, places=6)
        self.assertAlmostEqual(
            block["naive_iid_error_bar_smooth_n_100"]
            ["overstatement_factor"], 3595.508, places=3)
        self.assertAlmostEqual(
            block["effective_quasi_monte_carlo_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            quasi_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_markov_chain_monte_carlo_mixing_is_assumption(self):
        block = markov_chain_monte_carlo_sensitivity()[
            "markov_chain_monte_carlo"]
        ac = block["autocorrelation"]
        self.assertAlmostEqual(
            ac["rho_0.99"]["integrated_autocorrelation_time"],
            199.0, places=6)
        self.assertAlmostEqual(
            ac["rho_0.99"]["effective_sample_size"],
            50.251256, places=6)
        self.assertAlmostEqual(
            ac["rho_0.99"]["monte_carlo_standard_error"],
            0.141067, places=6)
        self.assertAlmostEqual(
            ac["rho_0.99"]["naive_nominal_95_coverage_percent"],
            11.0503, places=3)
        self.assertEqual(
            block["target_mcse_0_01_rho_0_99"]["draws_needed"],
            1990000)
        self.assertAlmostEqual(
            block["burn_in_rho_0_99_start_offset_5sd"]
            ["discarded_100"]["remaining_offset_sd"],
            1.830162, places=6)
        self.assertLess(
            block["thinning_rho_0_99"]["every_100"]
            ["effective_sample_size"],
            block["thinning_rho_0_99"]["every_1"]
            ["effective_sample_size"])
        self.assertAlmostEqual(
            block["multimodal_never_switch"]["q_0.0001_n_10000"]
            ["never_switch_percent"], 36.786, places=3)
        self.assertAlmostEqual(
            block["stuck_chain"]["r_hat_opposite_modes"],
            4.3589, places=3)
        self.assertAlmostEqual(
            block["random_walk_metropolis_acceptance_percent"]
            ["proposal_sd_1"], 70.4833, places=3)
        self.assertAlmostEqual(
            block["effective_markov_chain_monte_carlo"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            markov_chain_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_sequential_monte_carlo_degeneracy_is_assumption(self):
        block = sequential_monte_carlo_sensitivity()[
            "sequential_monte_carlo"]
        top = block["top_weight_effective_sample_size"]
        self.assertAlmostEqual(top["top_weight_0.01"], 925.0, places=6)
        self.assertAlmostEqual(top["top_weight_0.5"], 3.996, places=3)
        self.assertAlmostEqual(
            block["lognormal_weight_spread"]["sigma_2"]
            ["approx_effective_sample_size"], 18.315639, places=6)
        self.assertLess(
            block["lognormal_weight_spread"]["sigma_3"]
            ["approx_effective_sample_size"], 1.0)
        self.assertAlmostEqual(
            block["degeneracy_over_steps"]["steps_20"],
            6.737947, places=6)
        self.assertAlmostEqual(
            block["bootstrap_proposal_effective_sample_size"]
            ["ratio_3"], 435.889894, places=6)
        self.assertLess(
            block["innovation_offset_ratio_3"]["offset_3"],
            block["innovation_offset_ratio_3"]["offset_0"] / 10.0)
        self.assertAlmostEqual(
            block["multinomial_resampling_equal_weights"]
            ["expected_distinct"], 632.304575, places=6)
        self.assertLess(
            block["distinct_ancestors_recurrence"]
            ["resamplings_20"],
            block["distinct_ancestors_recurrence"]
            ["resamplings_1"])
        self.assertGreater(
            block["tempering_total_log_variance_4"]
            ["bridging_steps_16"],
            block["tempering_total_log_variance_4"]
            ["bridging_steps_1"])
        self.assertAlmostEqual(
            block["effective_sequential_monte_carlo"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            sequential_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_multilevel_monte_carlo_coupling_is_assumption(self):
        block = multilevel_monte_carlo_sensitivity()[
            "multilevel_monte_carlo"]
        coupling = block["coupling_difference_variance"]
        self.assertAlmostEqual(coupling["rho_0"], 2.0, places=6)
        self.assertAlmostEqual(coupling["rho_0.99"], 0.02, places=6)
        self.assertAlmostEqual(
            block["coupling_shortfall_factor_rho_0.99_vs_0.999"],
            10.0, places=6)
        self.assertAlmostEqual(
            block["total_cost_by_beta"]["beta_2"], 720000.0,
            places=6)
        self.assertGreater(
            block["total_cost_by_beta"]["beta_0"],
            block["finest_level_alone_cost"])
        self.assertAlmostEqual(
            block["saving_factor_beta_2"], 28.444444, places=6)
        self.assertAlmostEqual(
            block["optimal_samples"]["beta_2"]["level_0"],
            120000.0, places=6)
        self.assertAlmostEqual(
            block["optimal_samples"]["beta_2"]["level_5"],
            117.1875, places=6)
        self.assertAlmostEqual(
            block["bias_by_alpha"]["alpha_1"]["bias_at_level_5"],
            0.03125, places=6)
        self.assertEqual(
            block["bias_by_alpha"]["alpha_1"]
            ["finest_level_for_bias_target"], 8)
        self.assertGreater(
            block["delivered_rmse_alpha_1_level_5"], 0.03)
        self.assertAlmostEqual(
            block["effective_multilevel_monte_carlo"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            multilevel_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_conditional_monte_carlo_form_is_assumption(self):
        block = conditional_monte_carlo_sensitivity()[
            "conditional_monte_carlo"]
        self.assertAlmostEqual(
            block["conditional_variance"], 0.083333, places=6)
        self.assertAlmostEqual(
            block["variance_factor"], 0.333333, places=6)
        self.assertAlmostEqual(
            block["standard_error"]["plain"], 0.005, places=6)
        self.assertAlmostEqual(
            block["standard_error"]["conditional"], 0.002887,
            places=6)
        self.assertAlmostEqual(
            block["draws_for_se_0.001"]["conditional"],
            83333.333333, places=6)
        self.assertAlmostEqual(
            block["equal_budget_variance_factor_by_eval_cost"]
            ["cost_3"], 1.0, places=6)
        self.assertAlmostEqual(
            block["inner_monte_carlo"]["m_10"]
            ["equal_budget_factor_vs_plain"], 4.0, places=6)
        self.assertLess(
            block["constant_bias"]["bias_0.01"]
            ["nominal_95_coverage_percent"], 10.0)
        self.assertAlmostEqual(
            block["slope_error_threshold_1"]["k_1"]["bias"], 0.0,
            places=6)
        self.assertGreater(
            block["slope_error_threshold_1"]["k_0.5"]["bias"], 0.08)
        self.assertAlmostEqual(
            block["effective_conditional_monte_carlo"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            conditional_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_subset_simulation_levels_are_assumption(self):
        block = subset_simulation_sensitivity()[
            "subset_simulation"]
        self.assertAlmostEqual(
            block["plain_monte_carlo"]
            ["probability_zero_percent"],
            99.004983, places=6)
        self.assertAlmostEqual(
            block["subset_ideal_independent_levels"]
            ["relative_se_percent"], 7.348469, places=6)
        self.assertAlmostEqual(
            block["subset_ideal_independent_levels"]
            ["sample_saving_factor"], 3086.416667, places=6)
        self.assertAlmostEqual(
            block["level_share_choice"]["q_0.01"]
            ["relative_se_percent_approx"],
            17.233688, places=6)
        self.assertAlmostEqual(
            block["within_level_design_effect"]["effect_25"],
            36.742346, places=6)
        self.assertAlmostEqual(
            block["level_correlation_relative_se_percent"]
            ["rho_1"], 18.0, places=6)
        self.assertAlmostEqual(
            block["fixed_threshold_error"]["true_q_0.09"]
            ["bias_percent"], -46.8559, places=6)
        self.assertAlmostEqual(
            block["missed_mode"]["share_0.9"]
            ["nominal_95_coverage_percent"],
            72.502227, places=6)
        self.assertLess(
            block["missed_mode"]["share_0.5"]
            ["nominal_95_coverage_percent"], 0.001)
        self.assertAlmostEqual(
            block["effective_subset_simulation"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            subset_simulation_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_cross_entropy_elite_is_assumption(self):
        block = cross_entropy_sensitivity()["cross_entropy"]
        self.assertAlmostEqual(
            block["assumed_design"]["probability"],
            0.0000316712, places=10)
        self.assertAlmostEqual(
            block["plain_monte_carlo"]
            ["relative_variance_per_draw"],
            31573.385535, places=6)
        self.assertAlmostEqual(
            block["relative_variance_by_mu"]["mu_4"],
            4.511109, places=6)
        self.assertGreater(
            block["relative_variance_by_mu"]["mu_6"],
            block["relative_variance_by_mu"]["mu_4"])
        self.assertEqual(
            block["adaptation_paths"]["alpha_1"],
            [0.0, 1.754983, 3.509967, 4.643762])
        self.assertEqual(
            block["adaptation_overhead"]
            ["overhead_percent_vs_10000_final"], 40.0)
        self.assertAlmostEqual(
            block["proposal_sigma_at_ce_mean"]["sigma_0.75"],
            3.167603, places=6)
        self.assertEqual(
            block["sigma_cliff"]
            ["relative_variance_at_elite_sd"], "infinite")
        self.assertLess(
            block["sigma_cliff"]["ce_elite_sd"],
            block["sigma_cliff"]["infinite_variance_below"])
        self.assertAlmostEqual(
            block["elite_mean_standard_error"]["draws_1000"],
            0.041126, places=6)
        self.assertAlmostEqual(
            block["dimension_vector_rmse_100_elites"]["d_100"],
            0.41126, places=6)
        self.assertAlmostEqual(
            block["effective_cross_entropy"
                  "_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            cross_entropy_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_nested_sampling_live_points_are_assumption(self):
        block = nested_sampling_sensitivity()["nested_sampling"]
        self.assertAlmostEqual(
            block["assumed_design"]["log_z"], -6.907755, places=6)
        self.assertAlmostEqual(
            block["assumed_design"]["information_h_nats"],
            5.907755, places=6)
        self.assertAlmostEqual(
            block["by_live_points"]["n_100"]["log_z_sd"],
            0.243059, places=6)
        self.assertAlmostEqual(
            block["by_live_points"]["n_100"]
            ["iterations_to_bulk"], 690.776, places=3)
        self.assertAlmostEqual(
            block["live_points_for_log_z_sd_0.1"],
            590.776, places=3)
        self.assertAlmostEqual(
            block["posterior_ess_deterministic_weights"]["n_100"],
            400.0, places=3)
        self.assertAlmostEqual(
            block["mode_missed_percent"]["share_0.001"]["n_100"],
            90.479215, places=6)
        self.assertAlmostEqual(
            block["missed_mode_evidence_share_n_100"]["share_0.5"]
            ["nominal_95_coverage_percent"], 18.625786, places=6)
        self.assertAlmostEqual(
            block["prior_widening"]["x10"]["log_z_shift"],
            -2.302585, places=6)
        self.assertAlmostEqual(
            block["replacement_design_effect_log_z_sd_n_100"]
            ["effect_25"], 1.215294, places=6)
        self.assertAlmostEqual(
            block["stopping_remaining_evidence_percent"]["x_0.001"],
            63.212056, places=6)
        self.assertAlmostEqual(
            block["effective_nested_sampling_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            nested_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_abc_tolerance_is_assumption(self):
        block = approximate_bayesian_computation_sensitivity(
        )["approximate_bayesian_computation"]
        self.assertAlmostEqual(
            block["assumed_design"]["true_posterior_sd"],
            0.707107, places=6)
        self.assertAlmostEqual(
            block["by_tolerance"]["epsilon_0.5"]
            ["acceptance_percent"], 27.632639, places=6)
        self.assertAlmostEqual(
            block["by_tolerance"]["epsilon_0.5"]["posterior_sd"],
            0.721449, places=6)
        self.assertAlmostEqual(
            block["by_tolerance"]["epsilon_2"]
            ["sd_inflation_percent"], 22.776553, places=6)
        self.assertAlmostEqual(
            block["by_tolerance"]["epsilon_0.01"]
            ["mean_mc_standard_error"], 0.02977, places=6)
        self.assertAlmostEqual(
            block["observed_offset_epsilon_0.5"]["observed_2"]
            ["abc_mean"], 0.959671, places=6)
        self.assertAlmostEqual(
            block["summary_dimension_epsilon_0.5"]["d_5"]
            ["draws_for_1000_accepts"], 620709.199, places=3)
        self.assertAlmostEqual(
            block["summary_scaling_x10_epsilon_0.5"]
            ["ratio_vs_unscaled"], 0.102066, places=6)
        self.assertAlmostEqual(
            block["simulator_shift_epsilon_0.5"]["shift_1"]
            ["abc_mean"], -0.479594, places=6)
        self.assertAlmostEqual(
            block["prior_sd_epsilon_0.5"]["prior_sd_10"]
            ["posterior_sd"], 1.03526, places=6)
        self.assertAlmostEqual(
            block["insufficient_summary"]["variance_ratio"],
            2.0, places=6)
        self.assertAlmostEqual(
            block["effective_abc_control_percent"]["scope_100"],
            42.0, places=6)
        with self.assertRaises(ValueError):
            approximate_bayesian_computation_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_synthetic_likelihood_gaussian_is_assumption(self):
        block = synthetic_likelihood_sensitivity(
        )["synthetic_likelihood"]
        self.assertAlmostEqual(
            block["assumed_design"]["true_posterior_sd"],
            0.707107, places=6)
        self.assertAlmostEqual(
            block["by_simulations_per_evaluation"]["m_10"]
            ["posterior_sd"], 0.723747, places=6)
        self.assertAlmostEqual(
            block["by_simulations_per_evaluation"]["m_1"]
            ["sd_inflation_percent"], 15.470054, places=6)
        self.assertAlmostEqual(
            block["by_simulations_per_evaluation"]["m_100"]
            ["variance_estimate_relative_sd_percent"],
            14.213381, places=6)
        self.assertAlmostEqual(
            block["inverse_covariance_inflation"]["d_10_m_20"],
            2.375, places=6)
        self.assertAlmostEqual(
            block["ignored_correlation"]["d_10_rho_0.5"]
            ["nominal_95_coverage_percent"], 67.883876, places=6)
        self.assertAlmostEqual(
            block["ignored_correlation"]["d_20_rho_0.9"]
            ["nominal_95_coverage_percent"], 46.509752, places=6)
        self.assertAlmostEqual(
            block["wrong_summary_variance"]["variance_4"]
            ["nominal_95_coverage_percent"], 87.874228, places=6)
        self.assertAlmostEqual(
            block["mixture_summary"]["observed_3"]
            ["true_posterior_mean"], 1.317313, places=6)
        self.assertAlmostEqual(
            block["mixture_summary"]["observed_5"]
            ["variance_matched_gaussian_mean"], 0.420168, places=6)
        self.assertEqual(
            block["simulation_bill"]["evaluations_10000_m_100"],
            1000000)
        self.assertAlmostEqual(
            block["effective_synthetic_likelihood_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            synthetic_likelihood_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_variational_inference_factorisation_is_assumption(self):
        block = variational_inference_sensitivity(
        )["variational_inference"]
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.9"]["mean_field_sd"],
            0.43589, places=6)
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.9"]
            ["nominal_95_coverage_percent"], 60.708569, places=6)
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.99"]["kl_gap_nats"],
            1.958518, places=6)
        self.assertAlmostEqual(
            block["equicorrelated_dimension"]["d_50_rho_0.9"]
            ["mean_field_sd"], 0.319431, places=6)
        self.assertAlmostEqual(
            block["equicorrelated_dimension"]["d_10_rho_0.5"]
            ["nominal_95_coverage_percent"], 85.39358, places=6)
        self.assertAlmostEqual(
            block["sum_and_difference"]["rho_0.9"]
            ["sum_nominal_95_coverage_percent"], 46.461476,
            places=6)
        self.assertAlmostEqual(
            block["sum_and_difference"]["rho_0.9"]
            ["difference_nominal_95_coverage_percent"],
            99.310085, places=6)
        self.assertAlmostEqual(
            block["mode_locked_mixture"]["modes_at_3"]
            ["factor_interval_true_mass_percent"], 14.91696,
            places=6)
        self.assertAlmostEqual(
            block["skew_after_log_transform"]
            ["nominal_95_coverage_percent"], 90.462493, places=6)
        self.assertEqual(
            block["family_parameters"]["d_100"]
            ["full_rank_gaussian"], 5150)
        self.assertAlmostEqual(
            block["effective_variational_inference_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            variational_inference_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_laplace_approximation_curvature_is_assumption(self):
        block = laplace_approximation_sensitivity(
        )["laplace_approximation"]
        self.assertAlmostEqual(
            block["by_gamma_shape"]["a_2"]["sd_ratio"],
            0.707107, places=6)
        self.assertAlmostEqual(
            block["by_gamma_shape"]["a_2"]
            ["nominal_95_coverage_percent"], 79.479709, places=6)
        self.assertAlmostEqual(
            block["by_gamma_shape"]["a_2"]
            ["log_scale_nominal_95_coverage_percent"],
            90.671361, places=6)
        self.assertAlmostEqual(
            block["by_gamma_shape"]["a_10"]
            ["nominal_95_coverage_percent"], 92.469519, places=6)
        self.assertAlmostEqual(
            block["by_gamma_shape"]["a_2"]["evidence_ratio_d_50"],
            0.017369, places=6)
        self.assertAlmostEqual(
            block["student_t_tails"]["nu_3"]
            ["nominal_95_coverage_percent"], 81.181465, places=6)
        self.assertAlmostEqual(
            block["half_normal_boundary"]["true_mean"],
            0.797885, places=6)
        self.assertAlmostEqual(
            block["minor_mode_mixture"]
            ["interval_true_mass_percent"], 85.713647, places=6)
        self.assertAlmostEqual(
            block["effective_laplace_approximation_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            laplace_approximation_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_hamiltonian_monte_carlo_step_and_trajectory(self):
        block = hamiltonian_monte_carlo_sensitivity(
        )["hamiltonian_monte_carlo"]
        self.assertAlmostEqual(
            block["by_step_size"]["epsilon_0.1"]
            ["acceptance_percent"], 99.874877, places=6)
        self.assertAlmostEqual(
            block["by_step_size"]["epsilon_1.5"]
            ["acceptance_percent"], 53.109599, places=6)
        self.assertAlmostEqual(
            block["by_step_size"]["epsilon_1.9"]
            ["energy_error"], 1.629012, places=6)
        self.assertAlmostEqual(
            block["trajectory_correlation"]["T_0.5"],
            0.877583, places=6)
        self.assertAlmostEqual(
            block["trajectory_correlation"]["T_2pi"],
            1.0, places=6)
        self.assertAlmostEqual(
            block["funnel_curvature"]["v_-6"]
            ["stability_limit_epsilon"], 0.099574, places=6)
        self.assertAlmostEqual(
            block["unstable_region"]["epsilon_0.25"]
            ["unstable_mass_percent"], 8.282852, places=6)
        self.assertAlmostEqual(
            block["unstable_region"]["epsilon_0.25"]
            ["truncated_variance_ratio"], 1.090302, places=6)
        self.assertAlmostEqual(
            block["dimension_step_factor"]["d_10000"],
            0.1, places=6)
        self.assertAlmostEqual(
            block["effective_hamiltonian_monte_carlo_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            hamiltonian_monte_carlo_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_gibbs_sampling_conditional_structure(self):
        block = gibbs_sampling_sensitivity()["gibbs_sampling"]
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.9"]
            ["lag_one_autocorrelation"], 0.81, places=6)
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.99"]
            ["ess_of_10000_sweeps"], 100.499975, places=6)
        self.assertAlmostEqual(
            block["by_correlation"]["rho_0.999"]
            ["bias_after_100_sweeps_from_5_sd"], 4.093244, places=6)
        self.assertAlmostEqual(
            block["deterministic_limit"]["rho_1_conditional_sd"],
            0.0, places=6)
        self.assertAlmostEqual(
            block["blocking_at_rho_0.99"]["factor"], 99.502513, places=6)
        self.assertAlmostEqual(
            block["thinning_at_rho_0.99"]["keep_every_100"]
            ["ess_per_sweep"], 0.007637, places=6)
        self.assertAlmostEqual(
            block["separated_modes"]["sep_3"]
            ["expected_wait_sweeps"], 740.796695, places=6)
        self.assertAlmostEqual(
            block["incompatible_conditionals"]["stationary_var_x"],
            2.269592, places=6)
        self.assertAlmostEqual(
            block["incompatible_conditionals"]
            ["stationary_correlation"], 0.747925, places=6)
        self.assertAlmostEqual(
            block["effective_gibbs_sampling_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            gibbs_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_slice_sampling_width(self):
        block = slice_sampling_sensitivity()["slice_sampling"]
        self.assertAlmostEqual(
            block["expected_slice_full_width_at_x_0"],
            2.506628, places=6)
        self.assertAlmostEqual(
            block["by_width"]["w_0.1"]
            ["expected_stepping_out_expansions"], 24.566283, places=6)
        self.assertAlmostEqual(
            block["by_width"]["w_1"]
            ["slice_wider_than_width_chance"], 0.882497, places=6)
        self.assertAlmostEqual(
            block["by_width"]["w_0.1"]
            ["fixed_width_ess_of_10000"], 2.083767, places=6)
        self.assertAlmostEqual(
            block["stepping_out_limit_at_width_1"]["limit_2"]
            ["slice_exceeds_chance"], 0.324652, places=6)
        self.assertAlmostEqual(
            block["cauchy_tail"]["x_100"]
            ["median_slice_full_width"], 282.849783, places=6)
        self.assertEqual(
            block["cauchy_tail"]["x_100"]
            ["median_expansions_at_width_1"], 282)
        self.assertAlmostEqual(
            block["funnel_scale_at_width_1"]["v_-6"]
            ["width_in_conditional_sd"], 20.085537, places=6)
        self.assertAlmostEqual(
            block["evaluations_per_sweep_by_dimension"]["d_100"],
            500.662827, places=6)
        self.assertAlmostEqual(
            block["separated_modes"]["gap_6"]
            ["crossing_chance_percent"], 12.5, places=6)
        self.assertAlmostEqual(
            block["effective_slice_sampling_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            slice_sampling_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_metropolis_hastings_proposal_scale(self):
        block = metropolis_hastings_sensitivity(
        )["metropolis_hastings"]
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_0.1"]
            ["acceptance_chance"], 0.968195, places=6)
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_0.1"]
            ["expected_squared_jumping_distance"],
            0.009364, places=6)
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_2"]
            ["acceptance_chance"], 0.5, places=6)
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_2.38"]
            ["expected_squared_jumping_distance"],
            0.744032, places=6)
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_0.1"]
            ["ess_of_10000"], 23.466034, places=6)
        self.assertAlmostEqual(
            block["by_proposal_scale"]["s_10"]
            ["expected_rejection_run"], 6.957607, places=6)
        self.assertAlmostEqual(
            block["optimal_scaling_by_dimension"]["d_100"],
            0.238, places=6)
        self.assertAlmostEqual(
            block["independent_proposal"]["tau_0.5"]
            ["acceptance_chance"], 0.590336, places=6)
        self.assertAlmostEqual(
            block["hastings_correction_two_state"]
            ["stationary_share_without_correction"],
            0.1, places=6)
        self.assertAlmostEqual(
            block["hastings_correction_two_state"]
            ["stationary_share_with_correction"], 0.5, places=6)
        self.assertAlmostEqual(
            block["funnel_scale_at_proposal_1"]["v_-6"]
            ["acceptance_chance"], 0.063183, places=6)
        self.assertAlmostEqual(
            block["effective_metropolis_hastings_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            metropolis_hastings_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_parallel_tempering_temperature_ladder(self):
        block = parallel_tempering_sensitivity(
        )["parallel_tempering"]
        self.assertAlmostEqual(
            block["barrier_crossing_by_beta"]["beta_1"]
            ["crossing_chance_per_attempt"], 0.000045, places=6)
        self.assertAlmostEqual(
            block["barrier_crossing_by_beta"]["beta_1"]
            ["expected_wait_attempts"], 22026.465795, places=6)
        self.assertAlmostEqual(
            block["barrier_crossing_by_beta"]["beta_0.1"]
            ["crossing_chance_per_attempt"], 0.367879, places=6)
        self.assertAlmostEqual(
            block["barrier_crossing_by_beta"]["beta_0.01"]
            ["higher_mode_weight_gap_2"], 0.495, places=6)
        self.assertAlmostEqual(
            block["swap_acceptance_at_energy_gap_10"]
            ["delta_beta_0.1"], 0.367879, places=6)
        self.assertAlmostEqual(
            block["swap_acceptance_at_energy_gap_10"]
            ["delta_beta_0.9"], 0.000123, places=6)
        self.assertAlmostEqual(
            block["always_swap_cold_mode_weight"],
            0.284684, places=6)
        self.assertAlmostEqual(
            block["dimension_closes_ladder"]["d_100"]
            ["swap_acceptance_at_mean_gap"], 0.573753, places=6)
        self.assertAlmostEqual(
            block["dimension_closes_ladder"]["d_1000"]
            ["swap_acceptance_at_mean_gap"], 0.003866, places=6)
        self.assertAlmostEqual(
            block["dimension_closes_ladder"]["d_10000"]
            ["intervals_to_beta_0.01"], 325.634707, places=6)
        self.assertAlmostEqual(
            block["ladder_intervals_to_beta_0.01_by_ratio"]
            ["ratio_0.9"], 43.708691, places=6)
        self.assertAlmostEqual(
            block["round_trip_by_replicas"]["n_44"]
            ["round_trips_in_10000_sweeps"], 5.165289, places=6)
        self.assertAlmostEqual(
            block["effective_parallel_tempering_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            parallel_tempering_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_simulated_annealing_cooling_schedule(self):
        block = simulated_annealing_sensitivity(
        )["simulated_annealing"]
        self.assertAlmostEqual(
            block["by_temperature"]["t_10"]
            ["uphill_acceptance_delta_e_1"], 0.904837, places=6)
        self.assertAlmostEqual(
            block["by_temperature"]["t_1"]
            ["barrier_crossing_chance"], 0.000045, places=6)
        self.assertAlmostEqual(
            block["by_temperature"]["t_1"]
            ["higher_mode_equilibrium_weight"], 0.119203, places=6)
        self.assertAlmostEqual(
            block["by_temperature"]["t_0.5"]
            ["higher_mode_equilibrium_weight"], 0.017986, places=6)
        self.assertAlmostEqual(
            block["geometric_schedule_10_to_0.01"]["ratio_0.99"]
            ["steps_to_cool"], 687.315865, places=6)
        self.assertAlmostEqual(
            block["geometric_schedule_10_to_0.01"]["ratio_0.9"]
            ["expected_barrier_crossings"], 2.269392, places=6)
        self.assertAlmostEqual(
            block["geometric_schedule_10_to_0.01"]["ratio_0.5"]
            ["chance_never_crossing_poisson"], 0.593412, places=6)
        self.assertAlmostEqual(
            block["logarithmic_schedule_steps_to_t_0.1"]["c_1"],
            22025.465795, places=6)
        self.assertAlmostEqual(
            block["restarts_for_95_percent_success"]["p_0.1"],
            28.433159, places=6)
        self.assertAlmostEqual(
            block["effective_simulated_annealing_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            simulated_annealing_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_genetic_algorithm_population(self):
        block = genetic_algorithm_sensitivity(
        )["genetic_algorithm"]
        self.assertAlmostEqual(
            block["fitness_proportional_by_population"]["n_100"]
            ["best_share"], 0.019802, places=6)
        self.assertAlmostEqual(
            block["fitness_proportional_by_population"]["n_100"]
            ["chance_best_lost_no_elitism"], 0.135326, places=6)
        self.assertAlmostEqual(
            block["tournament_population_100"]["k_5"]
            ["chance_best_enters"], 0.04901, places=6)
        self.assertAlmostEqual(
            block["tournament_population_100"]["k_5"]
            ["chance_top_decile_enters"], 0.40951, places=6)
        self.assertAlmostEqual(
            block["mutation_length_100"]["mu_0.01"]
            ["chance_no_flip"], 0.366032, places=6)
        self.assertAlmostEqual(
            block["crossover_survival_length_100_pc_0.7"]
            ["defining_length_50"], 0.646465, places=6)
        self.assertAlmostEqual(
            block["schema_survival_pc_0.7_mu_0.01_order_2"]
            ["defining_length_50"], 0.6336, places=6)
        self.assertAlmostEqual(
            block["neutral_heterozygosity_retained"]["n_10"]
            ["generations_50"], 0.076945, places=6)
        self.assertAlmostEqual(
            block["takeover_generations"]["ratio_2"]["n_100"],
            6.643856, places=6)
        self.assertAlmostEqual(
            block["effective_genetic_algorithm_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            genetic_algorithm_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_differential_evolution_difference(self):
        block = differential_evolution_sensitivity(
        )["differential_evolution"]
        self.assertAlmostEqual(
            block["step_by_scale_factor_population_sd_1"]["f_0.8"]
            ["difference_sd"], 1.131371, places=6)
        self.assertAlmostEqual(
            block["collapsed_population_step_f_0.8"]["sd_0.01"],
            0.011314, places=6)
        self.assertAlmostEqual(
            block["crossover_inheritance"]["cr_0.1"]
            ["dimension_10"]["chance_only_forced_changes"],
            0.38742, places=6)
        self.assertAlmostEqual(
            block["crossover_inheritance"]["cr_0.9"]
            ["dimension_100"]["expected_mutant_coordinates"],
            90.1, places=6)
        self.assertEqual(
            block["donor_triples"]["population_10"]
            ["ordered_distinct_triples"], 504)
        self.assertAlmostEqual(
            block["greedy_acceptance_noisy_fitness"]
            ["true_gain_in_noise_sd_-1"], 0.23975, places=6)
        self.assertAlmostEqual(
            block["chance_mutant_leaves_box"]["f_0.8"]
            ["dimension_10"], 0.871223, places=6)
        self.assertAlmostEqual(
            block["spread_retained_50_generations"]
            ["multiplier_0.9"], 0.005154, places=6)
        self.assertAlmostEqual(
            block["effective_differential_evolution_control_percent"]
            ["scope_100"], 42.0, places=6)
        with self.assertRaises(ValueError):
            differential_evolution_sensitivity(
                assumed_scope_shares_percent=(101.0,))

    def test_delayed_orders_scale_with_capacity_loss(self):
        low = delayed_orders_scenario(productivity_loss_fraction=0.10)
        high = delayed_orders_scenario(productivity_loss_fraction=0.50)
        self.assertAlmostEqual(high, low * 5)


if __name__ == "__main__":
    unittest.main()
