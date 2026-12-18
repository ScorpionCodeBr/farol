"""Regression tests for the piggybacked key and the guess arithmetic.

Two defects, both found by review and reproduced before fixing.
First, ``Receiver.receive`` ignored the key every broadcast
piggybacks, so the natural use of the receiver -- receive packets --
authenticated nothing at all and watched the buffer expire; only a
caller that knew to extract the field and call ``disclose`` by hand
got the design the plan describes. The field is untrusted radio
input and the interval MAC does not cover it, so these tests pin
both halves: a genuine piggyback settles earlier intervals, and a
stripped, garbled, forged, early or self-referential one settles
nothing, denies nothing and crashes nothing.

Second, ``spoof_guess_probability`` was unbounded: huge slots or
counts raised ``OverflowError``, slot counts past the 64-bit slot
derivation claimed difficulty the waveform cannot have, and a
probability below the smallest float came back as a silent ``0.0``
-- "impossible", when it only meant "smaller than about 5e-324".
Adjacent crashes of the same kind are pinned here too.
"""

import hashlib
import hmac
import math
import sys
import unittest
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulations"))

import farol_authentication  # noqa: E402
from farol_authentication import (  # noqa: E402
    MAX_MARKER_SLOTS,
    HashChain,
    Packet,
    Receiver,
    Transmitter,
    detection_latency_seconds,
    pulse_slot,
    spoof_guess_log10_probability,
    spoof_guess_probability,
    verify_chain_key,
)

SEED = b"test-only-public-material-0123456789"


def rig(delay=3, slots=16, length=64, **receiver_kwargs):
    chain = HashChain(SEED, length=length)
    tx = Transmitter("station-A", chain, delay=delay, slots=slots)
    rx = Receiver("station-A", chain.commitment, delay=delay,
                  chain_length=chain.length, slots=slots, **receiver_kwargs)
    return chain, tx, rx


def stripped(packet):
    """The same packet with its piggybacked disclosure removed."""
    return replace(packet, disclosed_interval=None, disclosed_key=None)


class PiggybackedDisclosureTests(unittest.TestCase):
    def test_receiving_alone_authenticates_earlier_intervals(self):
        # The defect: packets 4 and 5 carry keys 1 and 2, and a
        # receiver that only ever received kept all five intervals
        # provisional until they expired.
        _, tx, rx = rig()
        statuses = {}
        for i in range(1, 6):
            statuses[i] = rx.receive(tx.broadcast(i, f"data-{i}".encode()), i)
        self.assertIn("piggybacked disclosure produced verdicts "
                      "for intervals [1]", statuses[4])
        self.assertEqual(rx.provisional_intervals, [3, 4, 5])
        self.assertEqual(rx.drain_authenticated_payloads(),
                         {1: b"data-1", 2: b"data-2"})
        # This packet's own status is still never an authentication.
        self.assertIn("provisional", statuses[5])

    def test_verdicts_returned_and_a_spoof_exposed_by_the_piggyback(self):
        _, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        rx.receive(Packet("station-A", 2, b"data",
                          (genuine.observed_slot + 1) % 16, genuine.mac), 2)
        status, verdicts = rx.receive_with_verdicts(
            tx.broadcast(5, b"later"), 5)  # carries key 2
        self.assertIn("provisional", status)
        self.assertIn("pulse marker", verdicts[2])
        self.assertEqual(rx.authenticated_payloads, {})

    def test_piggyback_is_loss_tolerant(self):
        # Packets 4 and 5 never arrive; packet 6 carries key 3, which
        # derives keys 1 and 2, so all three buffered intervals settle.
        _, tx, rx = rig()
        for i in (1, 2, 3):
            rx.receive(tx.broadcast(i, f"data-{i}".encode()), i)
        _, verdicts = rx.receive_with_verdicts(tx.broadcast(6, b"data-6"), 6)
        self.assertEqual(sorted(verdicts), [1, 2, 3])
        self.assertTrue(all("authenticated" in v for v in verdicts.values()))
        self.assertEqual(rx.provisional_intervals, [6])

    def test_no_packet_is_authenticated_by_the_key_it_carries(self):
        # Its own key, and a later genuine key, are both ahead of the
        # disclosure schedule for a packet inside its window. That
        # schedule check is what makes using the field safe at all.
        for claimed in (4, 10, 64):
            chain, tx, rx = rig()
            packet = replace(tx.broadcast(4, b"data"),
                             disclosed_interval=claimed,
                             disclosed_key=chain.key(claimed))
            status, verdicts = rx.receive_with_verdicts(packet, 4)
            self.assertIn("provisional", status, claimed)
            self.assertIn("before its schedule", verdicts[claimed], claimed)
            self.assertEqual(rx.provisional_intervals, [4], claimed)
            self.assertEqual(rx.authenticated_payloads, {}, claimed)

    def test_a_forgery_macd_with_a_public_key_cannot_ride_its_own_key(self):
        # Key 1 is public by interval 4, so anyone can MAC a perfect
        # interval-1 forgery and piggyback key 1 on it. The window
        # refuses the packet before the piggyback is looked at, and
        # the genuine key then settles an empty buffer.
        chain, _, rx = rig()
        key1 = chain.key(1)
        slot = pulse_slot(key1, "station-A", 1, 16)
        mac = hmac.new(
            key1, f"farol-interval|station-A|1|{slot}|".encode() + b"forged",
            hashlib.sha256).digest()[:16]
        forged = Packet("station-A", 1, b"forged", slot, mac,
                        disclosed_interval=1, disclosed_key=key1)
        status, verdicts = rx.receive_with_verdicts(forged, 4)
        self.assertIn("arrived after key disclosure", status)
        self.assertEqual(verdicts, {})
        self.assertEqual(rx.provisional_intervals, [])
        self.assertEqual(rx.authenticated_payloads, {})

    def test_a_forged_piggyback_settles_nothing_and_denies_nothing(self):
        # The interval MAC does not cover the piggybacked field, so it
        # can be replaced in transit. Refusing the packet for that
        # would hand anyone a denial of the genuine interval; the
        # packet is buffered on its own merits, the foreign key is
        # refused against the commitment, and the real disclosure
        # still works afterwards.
        chain, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data-1"), 1)
        packet = replace(tx.broadcast(4, b"data-4"),
                         disclosed_key=b"\x00" * 32)
        status, verdicts = rx.receive_with_verdicts(packet, 4)
        self.assertIn("provisional", status)
        self.assertIn("not on the committed chain", verdicts[1])
        self.assertEqual(rx.provisional_intervals, [1, 4])
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=4)[1])

    def test_malformed_piggybacks_are_refused_never_raised(self):
        chain, tx, _ = rig()
        genuine = tx.broadcast(4, b"data-4")  # carries key 1
        variants = [
            replace(genuine, disclosed_key="evil"),
            replace(genuine, disclosed_key=b"short"),
            replace(genuine, disclosed_interval=True),
            replace(genuine, disclosed_interval=1.5),
            replace(genuine, disclosed_interval="1"),
            replace(genuine, disclosed_interval=-5),
            replace(genuine, disclosed_interval=0),
            replace(genuine, disclosed_interval=10 ** 18),
            replace(genuine, disclosed_interval=None),   # key only
            replace(genuine, disclosed_key=None),        # interval only
        ]
        for packet in variants:
            _, _, rx = rig()
            rx.receive(tx.broadcast(1, b"data-1"), 1)
            status, _ = rx.receive_with_verdicts(packet, 4)
            self.assertIn("provisional", status, packet)
            self.assertEqual(rx.provisional_intervals, [1, 4], packet)
            self.assertEqual(rx.authenticated_payloads, {}, packet)
        self.assertEqual(chain.length, 64)

    def test_an_absurd_piggyback_is_refused_before_any_hashing(self):
        _, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data-1"), 1)
        original = farol_authentication.verify_chain_key

        def forbidden(*args, **kwargs):
            raise AssertionError("hashing ran for a refused piggyback")

        farol_authentication.verify_chain_key = forbidden
        try:
            packet = replace(tx.broadcast(4, b"data-4"),
                             disclosed_interval=10 ** 18)
            _, verdicts = rx.receive_with_verdicts(packet, 4)
        finally:
            farol_authentication.verify_chain_key = original
        self.assertIn("outside the committed chain", verdicts[10 ** 18])
        self.assertEqual(rx.provisional_intervals, [1, 4])

    def test_garbage_and_wrong_station_mutate_nothing_piggyback_included(self):
        # A malformed packet carrying a genuine key and an absurd
        # clock must neither settle the buffered interval nor poison
        # the high-water mark; neither may another station's packet.
        chain, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data-1"), 1)
        garbage = Packet("station-A", 0, b"x", 0, b"\x00" * 16,
                         disclosed_interval=1, disclosed_key=chain.key(1))
        self.assertIn("malformed packet", rx.receive(garbage, 10 ** 9))
        foreign = Packet("station-B", 4, b"x", 0, b"\x00" * 16,
                         disclosed_interval=1, disclosed_key=chain.key(1))
        self.assertIn("wrong station", rx.receive(foreign, 10 ** 9))
        self.assertEqual(rx.provisional_intervals, [1])
        self.assertIn("provisional", rx.receive(tx.broadcast(2, b"data-2"), 2))
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=4)[1])

    def test_a_duplicate_can_still_carry_the_genuine_key(self):
        # Same payload, slot and MAC, so a replay as a packet -- but
        # the scheduled key it carries is verified against the
        # commitment, not believed, so using it is safe.
        _, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data-1"), 1)
        packet = tx.broadcast(4, b"data-4")
        rx.receive(stripped(packet), 4)
        status, verdicts = rx.receive_with_verdicts(packet, 4)
        self.assertIn("duplicate packet (replay)", status)
        self.assertIn("authenticated (delayed", verdicts[1])
        self.assertEqual(rx.authenticated_payloads, {1: b"data-1"})

    def test_expiry_caused_by_a_receive_is_reported_not_swallowed(self):
        # Interval 2, delay 3, grace 5, tolerance 1: clock 12 expires
        # it. Receiving used to drop it silently.
        _, tx, rx = rig(disclosure_grace_intervals=5)
        rx.receive(tx.broadcast(2, b"data-2"), 2)
        status, verdicts = rx.receive_with_verdicts(
            tx.broadcast(12, b"data-12"), 12)
        self.assertIn("expired undisclosed", verdicts[2])
        self.assertIn("intervals [2] expired undisclosed", status)
        self.assertEqual(rx.authenticated_payloads, {})

    def test_the_monotonic_clock_still_clamps_without_a_piggyback(self):
        # The clamp itself, isolated: a broadcast now also discloses,
        # so the packets that move the clock here have their piggyback
        # stripped, leaving the stale sample as the only thing tested.
        chain, tx, rx = rig()
        rx.receive(stripped(tx.broadcast(60, b"now")), 60)
        key50 = chain.key(50)
        slot = pulse_slot(key50, "station-A", 50, 16)
        mac = hmac.new(
            key50,
            f"farol-interval|station-A|50|{slot}|".encode() + b"forged",
            hashlib.sha256).digest()[:16]
        forged = Packet("station-A", 50, b"forged", slot, mac)
        self.assertIn("after key disclosure", rx.receive(forged, 50))
        self.assertEqual(rx.provisional_intervals, [60])

        chain, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data"), 1)
        rx.receive(stripped(tx.broadcast(10, b"later")), 10)
        # Time really is 10, so a stale sample of 2 must not make
        # key 1 look ahead of its schedule.
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=2)[1])


class GuessArithmeticTests(unittest.TestCase):
    def test_huge_slots_and_counts_are_clean_refusals_not_overflows(self):
        for args in [(10 ** 400, 1, 1), (2 ** 64 + 16, 1, 1),
                     (MAX_MARKER_SLOTS + 1, 1, 1), (2, 10 ** 400, 1),
                     (2, 1, 10 ** 400), (16, 10 ** 10, 10 ** 10)]:
            with self.subTest(args=str(args)[:40]):
                with self.assertRaises(ValueError):
                    spoof_guess_probability(*args)
                with self.assertRaises(ValueError):
                    spoof_guess_log10_probability(*args)

    def test_underflow_is_refused_and_the_logarithm_stays_meaningful(self):
        # 2 ** -2000 used to come back as 0.0, and so did 16 slots
        # over a billion stations and a billion intervals: a security
        # number reading "impossible" for "smaller than a float".
        for args in [(2, 2000, 1), (16, 10 ** 9, 10 ** 9),
                     (MAX_MARKER_SLOTS, 100, 100)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError) as caught:
                    spoof_guess_probability(*args)
                self.assertIn("not zero", str(caught.exception))
        self.assertAlmostEqual(spoof_guess_log10_probability(2, 2000, 1),
                               -2000 * math.log10(2))
        self.assertLess(spoof_guess_log10_probability(16, 10 ** 9, 10 ** 9),
                        -10 ** 18)

    def test_the_stated_arithmetic_and_its_logarithm_agree(self):
        self.assertEqual(spoof_guess_probability(16, 4, 1), 16 ** -4)
        self.assertEqual(spoof_guess_probability(MAX_MARKER_SLOTS, 1, 1),
                         1 / MAX_MARKER_SLOTS)
        for args in [(16, 4, 1), (16, 4, 10), (2, 3, 7), (1000, 5, 5)]:
            self.assertAlmostEqual(
                10 ** spoof_guess_log10_probability(*args),
                spoof_guess_probability(*args),
                delta=spoof_guess_probability(*args) * 1e-12)

    def test_bool_float_nan_and_negative_counts_are_refused(self):
        for args in [(True, 1, 1), (16, True, 1), (16, 1, True),
                     (16.0, 1, 1), (math.nan, 1, 1), (16, math.inf, 1),
                     (16, -1, 1), (16, 1, 0), (1, 4, 1), (-16, 4, 1)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    spoof_guess_probability(*args)

    def test_the_slot_bound_is_the_same_everywhere(self):
        # A count the arithmetic refuses must not be a waveform the
        # transmitter or receiver quietly accepts: past 2 ** 64 the
        # extra slots are unreachable, so the claimed difficulty and
        # the derived slot would describe different signals.
        chain, _, _ = rig()
        for slots in (MAX_MARKER_SLOTS + 1, 2 ** 65, 10 ** 400):
            with self.subTest(slots=str(slots)[:24]):
                with self.assertRaises(ValueError):
                    pulse_slot(chain.key(1), "station-A", 1, slots)
                with self.assertRaises(ValueError):
                    Transmitter("station-A", chain, delay=3, slots=slots)
                with self.assertRaises(ValueError):
                    Receiver("station-A", chain.commitment, delay=3,
                             chain_length=64, slots=slots)
        slot = pulse_slot(chain.key(1), "station-A", 1, MAX_MARKER_SLOTS)
        self.assertTrue(0 <= slot < MAX_MARKER_SLOTS)


class AdjacentCrashTests(unittest.TestCase):
    def test_pulse_slot_refuses_a_key_that_is_not_a_chain_key(self):
        for key in ("key", None, b"x", b"\x00" * 31, b"\x00" * 33, 32):
            with self.subTest(key=repr(key)[:20]):
                with self.assertRaises(ValueError):
                    pulse_slot(key, "station-A", 1, 16)

    def test_detection_latency_never_overflows_or_returns_infinity(self):
        for args in [(10 ** 400, 10.0), (3, 10 ** 400), (3, 1e308),
                     (10 ** 308, 10.0), (3, "10"), (3, math.nan)]:
            with self.subTest(args=str(args)[:32]):
                with self.assertRaises(ValueError):
                    detection_latency_seconds(*args)
        self.assertEqual(detection_latency_seconds(3, 10.0), 30.0)

    def test_known_keys_and_chain_must_be_what_they_claim(self):
        chain, _, _ = rig()
        with self.assertRaises(ValueError):
            verify_chain_key(chain.commitment, 1, chain.key(1), known=[1])
        with self.assertRaises(ValueError):
            Transmitter("station-A", "not a chain", delay=3)

    def test_a_pipe_in_the_station_cannot_blur_the_mac_encoding(self):
        # Under one key, ("A", 1, slot 2, b"3|4|5") and ("A|1|2", 3,
        # slot 4, b"5") encoded to the identical MAC message. The
        # separator is refused in identifiers instead.
        chain, _, _ = rig()
        with self.assertRaises(ValueError):
            Transmitter("A|1|2", chain, delay=3)
        with self.assertRaises(ValueError):
            Receiver("A|1", chain.commitment, delay=3, chain_length=64)
        with self.assertRaises(ValueError):
            pulse_slot(chain.key(1), "A|1", 2, 16)


if __name__ == "__main__":
    unittest.main()
