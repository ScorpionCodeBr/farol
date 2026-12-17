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
from farol_programme_cost import POPULATION_2025, programme_cost  # noqa: E402

SEED = b"test-only-public-material-0123456789"


def rig(delay=3, slots=16):
    chain = HashChain(SEED, length=64)
    tx = Transmitter("station-A", chain, delay=delay, slots=slots)
    rx = Receiver("station-A", chain.commitment, delay=delay, slots=slots)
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
        verdicts = rx.disclose(1, chain.key(1))
        self.assertIn("authenticated (delayed", verdicts[1])

    def test_coherent_spoof_with_guessed_slot_is_exposed(self):
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        forged = Packet("station-A", 2, b"data",
                        (genuine.observed_slot + 1) % 16, genuine.mac)
        rx.receive(forged, received_interval=2)
        self.assertIn("pulse marker", rx.disclose(2, chain.key(2))[2])

    def test_tampered_payload_fails_the_mac(self):
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        forged = Packet("station-A", 2, b"evil", genuine.observed_slot,
                        genuine.mac)
        rx.receive(forged, received_interval=2)
        self.assertIn("MAC", rx.disclose(2, chain.key(2))[2])

    def test_packet_arriving_after_disclosure_proves_nothing(self):
        _, tx, rx = rig(delay=3)
        status = rx.receive(tx.broadcast(1, b"data"), received_interval=4)
        self.assertIn("after key disclosure", status)
        self.assertEqual(rx.provisional_intervals, [])

    def test_forgery_with_a_disclosed_key_is_never_authenticated(self):
        # Hidden-client attack that worked on the first version: key 5
        # is disclosed, the attacker derives key 4 by hashing, forges
        # interval 4 (never seen) with the public algorithm, and a
        # receiver whose clock still read 6 buffered it and then
        # "authenticated" it on re-disclosure.
        chain, _, rx = rig(delay=3)
        rx.disclose(5, chain.key(5))
        key4 = hashlib.sha256(chain.key(5)).digest()
        slot = pulse_slot(key4, "station-A", 4, 16)
        mac = hmac.new(
            key4, f"farol-interval|station-A|4|{slot}|".encode() + b"forged",
            hashlib.sha256).digest()[:16]
        forged = Packet("station-A", 4, b"forged", slot, mac)
        self.assertIn("already disclosed",
                      rx.receive(forged, received_interval=6))
        self.assertEqual(rx.provisional_intervals, [])
        self.assertEqual(rx.disclose(5, chain.key(5)), {})

    def test_lagging_receiver_clock_shortens_the_window(self):
        # Tolerance 1, delay 3: at receiver clock 3 the transmitter may
        # already be at 4, when key 1 is public, so interval 1 must be
        # refused even though 3 < 1 + 3. Clock 2 is still provably safe.
        chain, tx, _ = rig(delay=3)
        lagging = Receiver("station-A", chain.commitment, delay=3,
                           sync_tolerance=1)
        self.assertIn("lagging receiver clock",
                      lagging.receive(tx.broadcast(1, b"x"),
                                      received_interval=3))
        safe = Receiver("station-A", chain.commitment, delay=3,
                        sync_tolerance=1)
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
        verdict = rx.disclose(2, chain.key(2))[2]
        self.assertIn("authenticated (delayed", verdict)
        self.assertIn("discarded at disclosure", verdict)

    def test_candidate_flood_still_denies_the_interval_honestly(self):
        # The limit that remains, pinned rather than hidden: the
        # candidate cap is finite, so an attacker who fills it before
        # the genuine packet arrives denies the interval. MACs expose
        # denial of service at disclosure; they do not prevent it.
        chain, tx, _ = rig()
        rx = Receiver("station-A", chain.commitment, delay=3,
                      max_candidates=3)
        for n in range(3):
            forged = Packet("station-A", 2, f"forged-{n}".encode(), 0,
                            b"\x00" * 16)
            self.assertIn("provisional",
                          rx.receive(forged, received_interval=2))
        self.assertIn("candidate limit",
                      rx.receive(tx.broadcast(2, b"data"),
                                 received_interval=2))
        self.assertIn("no candidate authenticated",
                      rx.disclose(2, chain.key(2))[2])
        with self.assertRaises(ValueError):
            Receiver("s", b"\x00" * 32, delay=3, max_candidates=0)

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
        verdict = rx.disclose(2, chain.key(2))[2]
        self.assertIn("rejected: equivocation", verdict)
        self.assertNotIn("authenticated (delayed", verdict)

    def test_key_from_another_chain_is_rejected(self):
        _, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data"), received_interval=1)
        foreign = HashChain(b"another-test-seed-0123456789ab", length=64)
        self.assertIn("not on the committed chain",
                      rx.disclose(1, foreign.key(1))[1])
        self.assertEqual(rx.provisional_intervals, [1])

    def test_disclosure_is_loss_tolerant(self):
        # Missing disclosures 1 and 2: key 3 alone settles all three.
        chain, tx, rx = rig()
        for i in (1, 2, 3):
            rx.receive(tx.broadcast(i, b"data"), received_interval=i)
        verdicts = rx.disclose(3, chain.key(3))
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
            Receiver("s", b"\x00" * 32, delay=2, sync_tolerance=2)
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
        for stations, headline in ((12, 50.0), (25, 102.0), (44, 178.0)):
            result = programme_cost(stations)
            for case in ("low_assumptions", "high_assumptions"):
                items = result[case]["items_gbp_m"]
                self.assertEqual(items["transmitters_and_control"], headline)
                self.assertGreater(
                    result[case]["programme_to_transmitter_capital_ratio"], 2)
                self.assertGreater(result[case]["capital_gbp_m"], headline)

    def test_high_case_crosses_a_billion_over_twenty_years(self):
        high = programme_cost(25)["high_assumptions"]
        self.assertGreater(high["total_20_years_undiscounted_gbp_m"], 1000)
        self.assertGreater(
            programme_cost(44)["high_assumptions"]["capital_gbp_m"], 1000)

    def test_per_inhabitant_uses_the_sourced_population(self):
        self.assertEqual(POPULATION_2025, 213_421_037)
        low = programme_cost(25)["low_assumptions"]
        self.assertAlmostEqual(
            low["total_20_years_per_inhabitant_gbp"],
            round(low["total_20_years_undiscounted_gbp_m"] * 1e6
                  / POPULATION_2025, 2), places=2)
        self.assertLess(low["per_inhabitant_per_year_gbp"], 1)

    def test_excluded_items_are_priced_not_hidden(self):
        items = programme_cost(25)["high_assumptions"]["items_gbp_m"]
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
