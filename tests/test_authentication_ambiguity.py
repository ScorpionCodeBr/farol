"""Regression tests for the second hidden-client authentication review.

The headline defect multiplied the spoofer's marker-slot guesses by
the candidate cap: one relayed genuine payload and MAC, submitted in
eight slot variants, authenticated in the true slot, so a claimed
1 in 65,536 over four stations was really 1 in 16. The rest were
quietly as bad: no verdict said which payload had authenticated, a
stale receiver clock reopened a closed window to a packet forged
with a public key, receiver state grew without limit, the last
intervals of every chain never authenticated, and a caller-supplied
``known={0: ...}`` re-anchored the chain onto a foreign commitment.
Each test pins one of those, including the limits that remain honest:
an added slot variant denies an interval, and a split view shown to
two receivers is invisible to both.
"""

import dataclasses
import hashlib
import hmac
import math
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

SEED = b"test-only-public-material-0123456789"


def rig(delay=3, slots=16, length=64, **receiver_kwargs):
    chain = HashChain(SEED, length=length)
    tx = Transmitter("station-A", chain, delay=delay, slots=slots)
    rx = Receiver("station-A", chain.commitment, delay=delay,
                  chain_length=chain.length, slots=slots, **receiver_kwargs)
    return chain, tx, rx


def variant(packet, slot):
    """The same payload and MAC, observed in another marker slot."""
    return Packet(packet.station, packet.interval, packet.payload, slot,
                  packet.mac)


class AmbiguousWaveformTests(unittest.TestCase):
    def test_eight_relayed_slot_variants_never_authenticate(self):
        # The attack that worked: relay the genuine payload and MAC in
        # as many slots as the candidate cap allows and the true slot
        # is among them half the time at 16 slots, not one time in 16.
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        others = [s for s in range(16) if s != genuine.observed_slot][:7]
        for slot in [genuine.observed_slot, *others]:
            self.assertIn("provisional",
                          rx.receive(variant(genuine, slot), 2))
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("rejected: ambiguous waveform", verdict)
        self.assertIn("8 marker slots", verdict)
        self.assertEqual(rx.authenticated_payloads, {})

    def test_covering_every_slot_is_still_not_a_guess_that_wins(self):
        # Eight slots and a cap of eight made the old attack certain.
        chain, tx, rx = rig(slots=8)
        genuine = tx.broadcast(2, b"data")
        for slot in range(8):
            rx.receive(variant(genuine, slot), 2)
        self.assertIn("ambiguous waveform",
                      rx.disclose(2, chain.key(2), received_interval=5)[2])
        self.assertEqual(rx.authenticated_payloads, {})

    def test_exactly_one_single_guess_wins_and_no_pair_does(self):
        # The arithmetic the plan states, checked against the receiver
        # instead of asserted: of the 16 single slot guesses for a
        # relayed MAC exactly one authenticates, and adding any second
        # variant to that winning guess loses the interval, so the
        # candidate cap buys a spoofer no extra guesses.
        winning = []
        for slot in range(16):
            chain, tx, rx = rig()
            genuine = tx.broadcast(2, b"data")
            rx.receive(variant(genuine, slot), 2)
            verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
            if verdict.startswith("authenticated"):
                winning.append(slot)
        self.assertEqual(len(winning), 1)
        self.assertEqual(spoof_guess_probability(16, 4, 1), 16 ** -4)
        for extra in range(16):
            if extra == winning[0]:
                continue
            chain, tx, rx = rig()
            genuine = tx.broadcast(2, b"data")
            rx.receive(variant(genuine, winning[0]), 2)
            rx.receive(variant(genuine, extra), 2)
            verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
            self.assertIn("ambiguous waveform", verdict, extra)

    def test_an_added_variant_denies_the_interval_honestly(self):
        # The declared trade-off, pinned rather than hidden: whoever
        # can hear the genuine packet can deny its interval with one
        # slot variant. Denial of service is exposed, not prevented;
        # believing a guessed waveform would be the worse failure.
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        rx.receive(genuine, 2)
        rx.receive(variant(genuine, (genuine.observed_slot + 1) % 16), 2)
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("deny the interval", verdict)
        self.assertEqual(rx.drain_authenticated_payloads(), {})

    def test_different_payload_or_mac_creates_no_ambiguity(self):
        # Only the same payload and MAC across slots is ambiguous. A
        # different MAC, a different payload carrying the genuine MAC,
        # and unauthenticatable garbage repeated across slots must not
        # take the genuine interval down with them.
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        slot = genuine.observed_slot
        rx.receive(Packet("station-A", 2, b"data", (slot + 1) % 16,
                          b"\x00" * 16), 2)
        rx.receive(Packet("station-A", 2, b"evil", (slot + 2) % 16,
                          genuine.mac), 2)
        rx.receive(Packet("station-A", 2, b"junk", (slot + 3) % 16,
                          b"\x11" * 16), 2)
        rx.receive(Packet("station-A", 2, b"junk", (slot + 4) % 16,
                          b"\x11" * 16), 2)
        rx.receive(genuine, 2)
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("authenticated (delayed", verdict)
        self.assertEqual(rx.authenticated_payloads, {2: b"data"})

    def test_ambiguity_never_picks_the_other_equivocated_payload(self):
        # Two genuine payloads plus a variant of one: rejecting only
        # the ambiguous candidate would silently settle on the other
        # and mask the equivocation.
        chain, tx, rx = rig()
        first = tx.broadcast(2, b"data-a")
        rx.receive(first, 2)
        rx.receive(tx.broadcast(2, b"data-b"), 2)
        rx.receive(variant(first, (first.observed_slot + 1) % 16), 2)
        verdict = rx.disclose(2, chain.key(2), received_interval=5)[2]
        self.assertIn("rejected: ambiguous waveform", verdict)
        self.assertEqual(rx.authenticated_payloads, {})


class AuthenticatedPayloadTests(unittest.TestCase):
    def test_the_winning_payload_is_identified_and_drained_once(self):
        # Before this, disclosure returned only strings and dropped
        # the buffer, so a caller holding a genuine and a forged
        # payload was told "authenticated" and left to guess which.
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"genuine-corrections")
        rx.receive(Packet("station-A", 2, b"evil-corrections",
                          genuine.observed_slot, b"\x00" * 16), 2)
        rx.receive(genuine, 2)
        self.assertEqual(rx.authenticated_payloads, {})
        rx.disclose(2, chain.key(2), received_interval=5)
        self.assertEqual(rx.authenticated_payloads,
                         {2: b"genuine-corrections"})
        # The property is a copy; mutating it changes nothing inside.
        rx.authenticated_payloads[2] = b"tampered"
        self.assertEqual(rx.drain_authenticated_payloads(),
                         {2: b"genuine-corrections"})
        self.assertEqual(rx.drain_authenticated_payloads(), {})
        self.assertEqual(rx.authenticated_payloads, {})

    def test_failure_and_equivocation_put_nothing_in(self):
        chain, tx, rx = rig()
        genuine = tx.broadcast(2, b"data")
        rx.receive(Packet("station-A", 2, b"evil", genuine.observed_slot,
                          genuine.mac), 2)
        rx.disclose(2, chain.key(2), received_interval=5)
        rx.receive(tx.broadcast(6, b"data-a"), 6)
        rx.receive(tx.broadcast(6, b"data-b"), 6)
        verdict = rx.disclose(6, chain.key(6), received_interval=9)[6]
        self.assertIn("equivocation", verdict)
        self.assertEqual(rx.authenticated_payloads, {})


class MonotonicClockTests(unittest.TestCase):
    def test_a_stale_clock_cannot_reopen_a_closed_window(self):
        # The attack that worked: the receiver had seen interval 60,
        # then a stale clock sample of 50 let it buffer a packet for
        # interval 50 forged with key 50, public since interval 53,
        # and disclosure authenticated the forgery.
        chain, tx, rx = rig()
        # A broadcast now also discloses its piggybacked key; strip
        # it here to isolate the monotonic-clock guard itself.
        rx.receive(dataclasses.replace(
            tx.broadcast(60, b"now"),
            disclosed_interval=None, disclosed_key=None), 60)
        key50 = chain.key(50)
        slot = pulse_slot(key50, "station-A", 50, 16)
        mac = hmac.new(
            key50, f"farol-interval|station-A|50|{slot}|".encode() + b"forged",
            hashlib.sha256).digest()[:16]
        forged = Packet("station-A", 50, b"forged", slot, mac)
        self.assertIn("after key disclosure", rx.receive(forged, 50))
        self.assertEqual(rx.provisional_intervals, [60])
        self.assertEqual(rx.disclose(50, key50, received_interval=50), {})
        self.assertEqual(rx.authenticated_payloads, {})

    def test_a_stale_clock_is_clamped_in_disclose_too(self):
        # Clamped, not merely refused: time really is 10, so a stale
        # sample of 2 must not make key 1 look ahead of its schedule.
        chain, tx, rx = rig()
        rx.receive(tx.broadcast(1, b"data"), 1)
        # Strip the piggyback (key 7 would already authenticate 1)
        # to isolate the clamp in disclose().
        rx.receive(dataclasses.replace(
            tx.broadcast(10, b"later"),
            disclosed_interval=None, disclosed_key=None), 10)
        verdicts = rx.disclose(1, chain.key(1), received_interval=2)
        self.assertIn("authenticated (delayed", verdicts[1])

    def test_refused_garbage_does_not_poison_the_clock(self):
        # Malformed or outside-the-chain input mutates nothing, so an
        # absurd interval carrying an absurd clock cannot expire or
        # lock out every genuine interval behind it.
        chain, tx, rx = rig()
        self.assertIn("outside the committed chain",
                      rx.disclose(10 ** 9, b"\x00" * 32,
                                  received_interval=10 ** 9)[10 ** 9])
        self.assertIn("malformed packet",
                      rx.receive(Packet("station-A", 0, b"x", 0,
                                        b"\x00" * 16), 10 ** 9))
        self.assertIn("provisional", rx.receive(tx.broadcast(1, b"data"), 1))
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=4)[1])


class BoundedStateTests(unittest.TestCase):
    def test_only_the_latest_disclosed_key_is_kept(self):
        # A thousand honest disclosures used to keep a thousand keys,
        # although every earlier key derives from the latest.
        chain, tx, rx = rig(length=256)
        for i in range(1, 129):
            rx.receive(tx.broadcast(i, b"data"), i)
            if i > 3:
                rx.disclose(i - 3, chain.key(i - 3), received_interval=i)
            rx.drain_authenticated_payloads()
        self.assertEqual(rx._known_keys, {125: chain.key(125)})
        # The one kept key still verifies earlier keys, and only them.
        self.assertTrue(verify_chain_key(chain.commitment, 10,
                                         chain.key(10), rx._known_keys))
        foreign = HashChain(b"another-test-seed-0123456789ab", length=256)
        self.assertFalse(verify_chain_key(chain.commitment, 10,
                                          foreign.key(10), rx._known_keys))
        # Re-disclosing an earlier genuine key settles nothing new and
        # does not replace the latest key.
        self.assertEqual(rx.disclose(10, chain.key(10),
                                     received_interval=128), {})
        self.assertEqual(rx._known_keys, {125: chain.key(125)})

    def test_jammed_disclosures_cannot_grow_the_buffer_without_limit(self):
        # Grace 5, delay 3, tolerance 1: at clock i only intervals
        # from i - 9 on can still be undisclosed, however long the
        # jamming lasts and however full each candidate cap is.
        _, _, rx = rig(length=512, disclosure_grace_intervals=5)
        for i in range(1, 301):
            for n in range(8):
                rx.receive(Packet("station-A", i, bytes([n]), 0,
                                  b"\x00" * 16), i)
        self.assertEqual(rx.provisional_intervals, list(range(291, 301)))
        self.assertLessEqual(sum(len(c) for c in rx._buffer.values()), 80)

    def test_expiry_boundary_and_no_late_authentication(self):
        # Interval 2, delay 3, grace 5, tolerance 1: the last clock
        # that can still settle it is 11. At 12 it is expired, and the
        # genuine key arriving then authenticates nothing.
        chain, tx, rx = rig(disclosure_grace_intervals=5)
        rx.receive(tx.broadcast(2, b"data"), 2)
        self.assertIn("authenticated (delayed",
                      rx.disclose(2, chain.key(2), received_interval=11)[2])

        chain, tx, rx = rig(disclosure_grace_intervals=5)
        rx.receive(tx.broadcast(2, b"data"), 2)
        verdicts = rx.disclose(2, chain.key(2), received_interval=12)
        self.assertIn("expired undisclosed", verdicts[2])
        self.assertIn("never authenticates late", verdicts[2])
        self.assertEqual(rx.provisional_intervals, [])
        self.assertEqual(rx.authenticated_payloads, {})

    def test_loss_tolerant_disclosure_still_works_inside_the_grace(self):
        # Missing disclosures 1 and 2, key 3 alone, at the last clock
        # interval 1 survives to: expiry must not eat the loss
        # tolerance the grace exists for.
        chain, tx, rx = rig(disclosure_grace_intervals=5)
        for i in (1, 2, 3):
            rx.receive(tx.broadcast(i, b"data"), i)
        verdicts = rx.disclose(3, chain.key(3), received_interval=10)
        self.assertEqual(sorted(verdicts), [1, 2, 3])
        self.assertTrue(all("authenticated" in v for v in verdicts.values()))
        self.assertEqual(sorted(rx.drain_authenticated_payloads()), [1, 2, 3])


class ChainTailTests(unittest.TestCase):
    def broadcast_whole_chain(self, length=10, delay=3):
        chain, tx, rx = rig(delay=delay, length=length)
        for i in range(1, length + 1):
            packet = tx.broadcast(i, f"data-{i}".encode())
            rx.receive(packet, i)
            if packet.disclosed_key is not None:
                rx.disclose(packet.disclosed_interval, packet.disclosed_key,
                            received_interval=i)
        return chain, tx, rx

    def test_the_tail_discloses_on_schedule_and_the_chain_settles(self):
        # Piggybacking alone left intervals 8, 9 and 10 provisional
        # forever: no later packet carries their keys.
        _, tx, rx = self.broadcast_whole_chain()
        self.assertEqual(rx.provisional_intervals, [8, 9, 10])
        self.assertEqual([i for i, _ in tx.tail_disclosures()], [8, 9, 10])
        for interval, key in tx.tail_disclosures():
            verdicts = rx.disclose(interval, key,
                                   received_interval=interval + 3)
            self.assertIn("authenticated (delayed", verdicts[interval])
        self.assertEqual(rx.provisional_intervals, [])
        self.assertEqual(rx.drain_authenticated_payloads(),
                         {i: f"data-{i}".encode() for i in range(1, 11)})

    def test_a_tail_key_is_refused_before_its_schedule(self):
        # Key 8 is due at 11; tolerance 1 means a clock of 10 may
        # already mean 11 and is accepted, a clock of 9 cannot.
        chain, tx, rx = rig(length=10)
        rx.receive(tx.broadcast(8, b"data"), 8)
        interval, key = tx.tail_disclosures()[0]
        self.assertIn("before its schedule",
                      rx.disclose(interval, key, received_interval=9)[8])
        self.assertEqual(rx.provisional_intervals, [8])
        self.assertIn("authenticated (delayed",
                      rx.disclose(interval, key, received_interval=10)[8])
        self.assertEqual(chain.length, 10)

    def test_the_final_key_alone_settles_the_buffered_tail(self):
        _, tx, rx = self.broadcast_whole_chain()
        interval, key = tx.final_disclosure()
        self.assertEqual(interval, 10)
        verdicts = rx.disclose(interval, key, received_interval=13)
        self.assertEqual(sorted(verdicts), [8, 9, 10])
        self.assertTrue(all("authenticated" in v for v in verdicts.values()))
        self.assertEqual(rx.provisional_intervals, [])

    def test_a_chain_shorter_than_the_delay_is_all_tail(self):
        chain = HashChain(SEED, length=3)
        tx = Transmitter("station-A", chain, delay=5)
        self.assertEqual([i for i, _ in tx.tail_disclosures()], [1, 2, 3])
        self.assertEqual(tx.final_disclosure(), (3, chain.key(3)))


class SplitViewAndHelperTests(unittest.TestCase):
    def test_split_view_equivocation_is_invisible_to_one_receiver(self):
        # The honest limit, pinned: each receiver sees one perfectly
        # authenticating candidate. Only comparison between receivers
        # or monitors -- which this module does not emulate -- can
        # expose a transmitter that says two things to two places.
        chain, tx, first = rig()
        second = Receiver("station-A", chain.commitment, delay=3,
                          chain_length=chain.length)
        first.receive(tx.broadcast(2, b"data-a"), 2)
        second.receive(tx.broadcast(2, b"data-b"), 2)
        self.assertIn("authenticated (delayed",
                      first.disclose(2, chain.key(2), 5)[2])
        self.assertIn("authenticated (delayed",
                      second.disclose(2, chain.key(2), 5)[2])
        self.assertEqual(first.drain_authenticated_payloads(), {2: b"data-a"})
        self.assertEqual(second.drain_authenticated_payloads(), {2: b"data-b"})

    def test_known_interval_zero_cannot_replace_the_commitment(self):
        chain, _, _ = rig()
        foreign = HashChain(b"another-test-seed-0123456789ab", length=64)
        self.assertFalse(verify_chain_key(
            chain.commitment, 5, foreign.key(5),
            known={0: foreign.commitment}))
        self.assertTrue(verify_chain_key(
            chain.commitment, 5, chain.key(5),
            known={0: foreign.commitment}))
        # A known later key is an anchor, not a decoration.
        self.assertTrue(verify_chain_key(chain.commitment, 10, chain.key(10),
                                         known={50: chain.key(50)}))
        self.assertFalse(verify_chain_key(
            chain.commitment, 10, foreign.key(10),
            known={50: chain.key(50)}))
        with self.assertRaises(ValueError):
            verify_chain_key(chain.commitment, 5, chain.key(5),
                             known={3: b"short"})

    def test_detection_latency_rejects_nan_infinity_and_bool(self):
        for bad in (math.nan, math.inf, -math.inf, True, "10", 0, -1.0):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    detection_latency_seconds(3, bad)
        self.assertEqual(detection_latency_seconds(3, 10), 30)
        self.assertEqual(detection_latency_seconds(3, 10.0), 30.0)

    def test_transmitter_type_guards(self):
        chain, tx, _ = rig()
        with self.assertRaises(ValueError):
            Transmitter(123, chain, delay=3)
        with self.assertRaises(ValueError):
            tx.broadcast(1, 5)  # bytes(5) is not a chosen payload
        self.assertEqual(tx.broadcast(1, bytearray(b"data")).payload, b"data")
        with self.assertRaises(ValueError):
            pulse_slot(chain.key(1), 123, 1, 16)


if __name__ == "__main__":
    unittest.main()
