"""Tests for delayed-disclosure authentication and programme cost.

Adversarial by design: the authentication tests try the attacks the
plan used to leave open (coherent local spoof, packet forged after
disclosure, replay, wrong chain, tampered payload) and pin the
honest limit that nothing is authenticated before disclosure. The
cost tests pin that the programme is several times the transmitter
headline and that the high case crosses a billion pounds, so the
old headline can never quietly come back.
"""

import hashlib
import hmac
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

import farol_authentication  # noqa: E402
from farol_authentication import (  # noqa: E402
    HashChain,
    Packet,
    Receiver,
    Transmitter,
    detection_latency_seconds,
    pulse_slot,
    spoof_guess_probability,
    verify_chain_key,
)
from farol_programme_cost import (EXCLUDED, POPULATION_2025,
                                  PRICED_SCENARIOS, programme_cost, table)  # noqa: E402

SEED = b"test-only-public-material-0123456789"


def rig(delay=3, slots=16):
    chain = HashChain(SEED, length=64)
    tx = Transmitter("station-A", chain, delay=delay, slots=slots)
    rx = Receiver("station-A", chain.commitment, delay=delay,
                  chain_length=chain.length, slots=slots)
    return chain, tx, rx


class AuthenticationTests(unittest.TestCase):
    def test_nothing_is_authenticated_before_disclosure(self):
        _, tx, rx = rig()
        status = rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        self.assertIn("provisional", status)
        self.assertEqual(rx.provisional_intervals, [1])

    def test_genuine_packet_authenticates_after_disclosure(self):
        chain, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        verdicts = rx.disclose(1, chain.key(1), received_interval=4)
        self.assertIn("authenticated (delayed", verdicts[1])

    def test_coherent_spoof_with_guessed_slot_is_exposed(self):
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        forged = Packet("station-A", 2, b"data",
                        (genuine.observed_slot + 1) % 16, genuine.mac)
        rx.receive(forged, received_interval=2)
        self.assertIn("pulse marker",
                      rx.disclose(2, chain.key(2), received_interval=5)[2])

    def test_tampered_payload_fails_the_mac(self):
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        forged = Packet("station-A", 2, b"evil", genuine.observed_slot,
                        genuine.mac)
        rx.receive(forged, received_interval=2)
        self.assertIn("MAC",
                      rx.disclose(2, chain.key(2), received_interval=5)[2])

    def test_packet_arriving_after_disclosure_proves_nothing(self):
        _, tx, rx = rig(delay=3)
        status = rx.receive(tx.broadcast(1, b"data"), received_interval=4)
        self.assertIn("after key disclosure", status)
        self.assertEqual(rx.provisional_intervals, [])

    def test_forgery_with_a_disclosed_key_is_never_authenticated(self):
        # Hidden-client attack that worked on the first version: key 5
        # is disclosed, the attacker derives key 4 by hashing, forges
        # interval 4 (never seen) with the public algorithm, and a
        # receiver buffered it on its clock alone and then
        # "authenticated" it on re-disclosure.
        chain, _, rx = rig(delay=3)
        rx.disclose(5, chain.key(5), received_interval=8)
        key4 = hashlib.sha256(chain.key(5)).digest()
        slot = pulse_slot(key4, "station-A", 4, 16)
        mac = hmac.new(
            key4, f"farol-interval|station-A|4|{slot}|".encode() + b"forged",
            hashlib.sha256).digest()[:16]
        forged = Packet("station-A", 4, b"forged", slot, mac)
        self.assertIn("already disclosed",
                      rx.receive(forged, received_interval=8))
        self.assertEqual(rx.provisional_intervals, [])
        self.assertEqual(rx.disclose(5, chain.key(5), received_interval=8), {})

    def test_lagging_receiver_clock_shortens_the_window(self):
        # Tolerance 1, delay 3: at receiver clock 3 the transmitter may
        # already be at 4, when key 1 is public, so interval 1 must be
        # refused even though 3 < 1 + 3. Clock 2 is still provably safe.
        chain, tx, _ = rig(delay=3)
        lagging = Receiver("station-A", chain.commitment, delay=3,
                           chain_length=chain.length, sync_tolerance=1)
        self.assertIn("lagging receiver clock",
                      lagging.receive(tx.broadcast(1, b"x"),
                                      received_interval=3))
        safe = Receiver("station-A", chain.commitment, delay=3,
                        chain_length=chain.length, sync_tolerance=1)
        self.assertIn("provisional",
                      safe.receive(tx.broadcast(1, b"x"),
                                   received_interval=2))

    def test_replay_and_wrong_station_and_early_are_rejected(self):
        _, tx, rx = rig()
        packet = tx.broadcast(2, b"data")
        rx.receive(packet, received_interval=2)
        self.assertIn("replay", rx.receive(packet, received_interval=2))
        other = Packet("station-B", 3, b"x", 0, b"\x00" * 16)
        self.assertIn("wrong station", rx.receive(other, received_interval=3))
        self.assertIn("early",
                      rx.receive(tx.broadcast(20, b"x"), received_interval=3))

    def test_one_forgery_first_does_not_block_the_genuine_packet(self):
        # Denial of service that worked when an interval kept only its
        # first arrival: a forged packet landed first, the genuine
        # one was refused as a "duplicate interval", and disclosure
        # exposed the forgery but the interval was lost anyway.
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        forged = Packet("station-A", 2, b"evil",
                        (genuine.observed_slot + 1) % 16, b"\x00" * 16)
        self.assertIn("provisional", rx.receive(forged, received_interval=2))
        status = rx.receive(genuine, received_interval=2)
        self.assertIn("provisional", status)
        self.assertIn("conflicting candidate", status)
        # An exact repeat is still a replay, not another candidate.
        self.assertIn("replay", rx.receive(genuine, received_interval=2))
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("authenticated (delayed", verdict)
        self.assertIn("discarded at disclosure", verdict)

    def test_candidate_flood_still_denies_the_interval_honestly(self):
        # The limit that remains, pinned rather than hidden: the
        # candidate cap is finite, so an attacker who fills it before
        # the genuine packet arrives denies the interval. MACs expose
        # denial of service at disclosure; they do not prevent it.
        chain, tx, _ = rig()
        rx = Receiver("station-A", chain.commitment, delay=3,
                      chain_length=chain.length, max_candidates=3)
        for n in range(3):
            forged = Packet("station-A", 2, f"forged-{n}".encode(), 0,
                            b"\x00" * 16)
            self.assertIn("provisional",
                          rx.receive(forged, received_interval=2))
        self.assertIn("candidate limit",
                      rx.receive(tx.broadcast(2, b"data"),
                                 received_interval=2))
        self.assertIn("no candidate authenticated",
                      rx.disclose(2, chain.key(2), received_interval=5)[2])
        with self.assertRaises(ValueError):
            Receiver("s", b"\x00" * 32, delay=3, chain_length=64,
                         max_candidates=0)

    def test_two_genuine_payloads_one_interval_is_equivocation(self):
        # Only the key owner can MAC two payloads for one interval, so
        # two authenticating candidates mean the transmitter
        # equivocated or the key leaked before disclosure. The
        # interval is rejected, never settled by picking one silently.
        chain, tx, rx = rig()
        rx.receive(tx.broadcast(2, b"data-a"), received_interval=2)
        self.assertIn("conflicting candidate",
                      rx.receive(tx.broadcast(2, b"data-b"),
                                 received_interval=2))
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("rejected: equivocation", verdict)
        self.assertNotIn("authenticated (delayed", verdict)

    def test_malformed_radio_input_cannot_crash_or_block_disclosure(self):
        # Attack that worked before: an interval-0 packet was buffered
        # as provisional and disclosure crashed on it, leaving the
        # genuine interval behind it unjudged. Float intervals, text
        # payloads, short MACs and boolean slots were buffered too.
        # Everything off the radio is untrusted: rejected, not raised.
        chain, tx, rx = rig()
        garbage = [
            Packet("station-A", 0, b"x", 0, b"\x00" * 16),
            Packet("station-A", 1.5, b"x", 0, b"\x00" * 16),
            Packet("station-A", True, b"x", 0, b"\x00" * 16),
            Packet("station-A", 2, "evil", 0, b"\x00" * 16),
            Packet("station-A", 2, b"x", 0, b"\x00"),
            Packet("station-A", 2, b"x", True, b"\x00" * 16),
            Packet("station-A", 2, b"x" * 1025, 0, b"\x00" * 16),
            Packet("station-A", 10 ** 9, b"x", 0, b"\x00" * 16),
            "not a packet",
        ]
        for packet in garbage:
            self.assertIn("malformed packet",
                          rx.receive(packet, received_interval=2))
        self.assertIn("malformed packet",
                      rx.receive(tx.broadcast(1, b"data"),
                                 received_interval="now"))
        self.assertEqual(rx.provisional_intervals, [])
        rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        verdicts = rx.disclose(1, chain.key(1), received_interval=4)
        self.assertIn("authenticated (delayed", verdicts[1])

    def test_absurd_or_early_disclosure_is_refused_before_hashing(self):
        # Attack that worked before: naming a huge disclosure interval
        # billed the receiver one hash per interval before refusal
        # (200,000 intervals took about 0.6 s on the review
        # machine, so a billion is roughly an hour there). Outside
        # the committed chain, or ahead of
        # the disclosure schedule for the receiver clock, the claim is
        # now refused without the chain check ever running.
        chain, _, rx = rig()
        original = farol_authentication.verify_chain_key

        def forbidden(*args, **kwargs):
            raise AssertionError("hashing ran for a refused disclosure")

        farol_authentication.verify_chain_key = forbidden
        try:
            self.assertIn("outside the committed chain",
                          rx.disclose(10 ** 9, b"\x00" * 32,
                                      received_interval=10 ** 9)[10 ** 9])
            self.assertIn("before its schedule",
                          rx.disclose(60, b"\x00" * 32,
                                      received_interval=4)[60])
            self.assertIn("malformed disclosure",
                          rx.disclose("60", b"\x00" * 32,
                                      received_interval=4)[0])
            self.assertIn("malformed key",
                          rx.disclose(1, "not bytes",
                                      received_interval=4)[1])
        finally:
            farol_authentication.verify_chain_key = original
        self.assertEqual(rx.provisional_intervals, [])

    def test_disclosure_schedule_boundary_uses_the_clock_tolerance(self):
        # Delay 3, tolerance 1: key 1 is disclosed when the transmitter
        # reaches 4, so a receiver clock of 3 may already mean 4 and
        # must accept, while a clock of 2 can mean at most 3 and must
        # refuse the claim as ahead of schedule.
        chain, tx, rx = rig(delay=3)
        rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        self.assertIn("before its schedule",
                      rx.disclose(1, chain.key(1), received_interval=2)[1])
        self.assertEqual(rx.provisional_intervals, [1])
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=3)[1])

    def test_key_from_another_chain_is_rejected(self):
        _, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        foreign = HashChain(b"another-test-seed-0123456789ab", length=64)
        self.assertIn("not on the committed chain",
                      rx.disclose(1, foreign.key(1), received_interval=4)[1])
        self.assertEqual(rx.provisional_intervals, [1])

    def test_disclosure_is_loss_tolerant(self):
        # Missing disclosures 1 and 2: key 3 alone settles all three.
        chain, tx, rx = rig()
        for i in (1, 2, 3):
            rx.receive(tx.broadcast(i, b"data"), received_interval=i)
        verdicts = rx.disclose(3, chain.key(3), received_interval=6)
        self.assertEqual(sorted(verdicts), [1, 2, 3])
        self.assertTrue(all("authenticated" in v for v in verdicts.values()))

    def test_chain_commitment_and_slot_properties(self):
        chain, _, _ = rig()
        self.assertTrue(verify_chain_key(chain.commitment, 10, chain.key(10)))
        self.assertFalse(verify_chain_key(chain.commitment, 10, chain.key(11)))
        slots = {pulse_slot(chain.key(i), "station-A", i, 16)
                 for i in range(1, 40)}
        self.assertGreater(len(slots), 8)  # not a constant marker
        with self.assertRaises(ValueError):
            chain.key(65)

    def test_invalid_parameters_are_clean_errors(self):
        with self.assertRaises(ValueError):
            HashChain(b"short", length=10)
        with self.assertRaises(ValueError):
            Receiver("s", b"\x00" * 32, delay=2, chain_length=64,
                     sync_tolerance=2)
        with self.assertRaises(ValueError):
            spoof_guess_probability(1, 4, 1)
        with self.assertRaises(ValueError):
            detection_latency_seconds(3, 0)

    def test_spoof_arithmetic_and_latency(self):
        self.assertAlmostEqual(spoof_guess_probability(16, 4, 1),
                               16 ** -4)
        self.assertLess(spoof_guess_probability(16, 4, 10),
                        spoof_guess_probability(16, 4, 1))
        self.assertEqual(detection_latency_seconds(3, 10.0), 30.0)


class ProgrammeCostTests(unittest.TestCase):
    def test_transmitter_headline_is_reproduced_then_left_behind(self):
        for stations, headline in ((20, 82.0), (31, 126.0), (54, 218.0)):
            result = programme_cost(stations)
            for case in ("low_assumptions", "high_assumptions"):
                items = result[case]["items_gbp_m"]
                self.assertEqual(items["transmitters_and_control"], headline)
                self.assertGreater(
                    result[case]["programme_to_transmitter_capital_ratio"], 2)
                self.assertGreater(result[case]["capital_gbp_m"], headline)

    def test_high_case_crosses_a_billion_over_twenty_years(self):
        # Every priced five-fold scenario, not just the pessimistic
        # one; the 54-station low case crosses over 20 years too, and
        # its high capital alone crosses.
        self.assertEqual(PRICED_SCENARIOS, (20, 31, 54))
        for n in PRICED_SCENARIOS:
            self.assertGreater(programme_cost(n)["high_assumptions"]
                               ["total_20_years_undiscounted_gbp_m"], 1000, n)
        self.assertGreater(programme_cost(54)["low_assumptions"]
                           ["total_20_years_undiscounted_gbp_m"], 1000)
        self.assertGreater(
            programme_cost(54)["high_assumptions"]["capital_gbp_m"], 1000)

    def test_scope_is_not_the_whole_programme(self):
        result = table()
        self.assertIn("not the whole programme", result["emulation"])
        self.assertIn("2020", result["price_year"])
        joined = " ".join(EXCLUDED)
        for needle in ("Layer 3", "interference monitoring", "mesh",
                       "certification", "refresh", "decommissioning",
                       "PPP return", "consumer phone",
                       "national per-site mobile rollout"):
            self.assertIn(needle, joined, needle)

    def test_priced_scope_eac_for_middle_scenario(self):
        # The figure comparable with degradation (still a floor), not
        # the transmitter-only EAC of GBP 18.94m/year.
        low = programme_cost(31)["low_assumptions"]
        high = programme_cost(31)["high_assumptions"]
        self.assertAlmostEqual(low["npv_gbp_m_at_6_percent"], 503.85, places=2)
        self.assertAlmostEqual(high["npv_gbp_m_at_6_percent"], 1180.76, places=2)
        self.assertAlmostEqual(
            low["equivalent_annual_cost_gbp_m_per_year_at_6_percent"],
            43.93, places=2)
        self.assertAlmostEqual(
            high["equivalent_annual_cost_gbp_m_per_year_at_6_percent"],
            102.94, places=2)
        self.assertGreater(
            low["equivalent_annual_cost_gbp_m_per_year_at_6_percent"], 18.94)

    def test_per_inhabitant_uses_the_sourced_population(self):
        self.assertEqual(POPULATION_2025, 213_421_037)
        low = programme_cost(31)["low_assumptions"]
        self.assertAlmostEqual(
            low["total_20_years_per_inhabitant_gbp"],
            round(low["total_20_years_undiscounted_gbp_m"] * 1e6
                  / POPULATION_2025, 2), places=2)
        self.assertLess(low["per_inhabitant_per_year_gbp"], 1)

    def test_excluded_items_are_priced_not_hidden(self):
        items = programme_cost(31)["high_assumptions"]["items_gbp_m"]
        for name in ("site_works_land_tower_power_security",
                     "asf_survey_differential_monitoring",
                     "national_time_and_control_hardening",
                     "mobile_offline_integration_and_pilots",
                     "critical_fleet_receivers", "contingency"):
            self.assertGreater(items[name], 0, name)

    def test_invalid_station_counts(self):
        for bad in (0, -1, 2.5, True):
            with self.assertRaises(ValueError):
                programme_cost(bad)


if __name__ == "__main__":
    unittest.main()
