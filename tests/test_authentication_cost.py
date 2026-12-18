"""Hostile-cost regressions for delayed-disclosure authentication.

Radio input is untrusted, so what an attacker can make the receiver
*spend* is a security property beside what it can make the receiver
believe. Measured before these fixes (shared CPU, so hash counts are
the durable number and times only indicative): the same garbage
disclosure 199,997 intervals from the nearest trusted key cost
199,997 hashes every repetition; garbage for an old interval cost the
gap back to the anchor for a verdict that could change nothing;
settling 3,000 jammed intervals re-hashed from the disclosed key per
interval, about 4.5 million hashes, so the disclosure ending a
jamming run was itself the denial of service; 2,000 duplicates at one
clock rescanned a 3,000-interval buffer each; an interval of
10 ** 5000 crashed the rejection message inside integer-to-string
conversion; and every trusted configuration magnitude was uncapped.

Work is counted in SHA-256 calls, not wall clock, so nothing here is
fragile under load. Every attack is followed by the test that
matters: the genuine packet still authenticates afterwards. No fix
is a rate limit -- a distinct garbage key still costs the gap
hashing, because telling it from the genuine key is that hashing;
that stays a declared limit for radio-layer rate limiting, short
chains and signed checkpoints.
"""

import dataclasses
import unittest

from simulations import farol_authentication as fa
from simulations.farol_authentication import (
    MAX_CANDIDATES, MAX_CHAIN_LENGTH, MAX_DISCLOSURE_DELAY,
    MAX_DISCLOSURE_GRACE_INTERVALS, MAX_PAYLOAD_BYTES,
    MAX_REJECTED_DISCLOSURES, HashChain, Packet, Receiver, Transmitter,
    pulse_slot, verify_chain_key)

SEED = b"cost-test-only-public-material-012345"


class HashCounter:
    def __enter__(self):
        self.calls = 0
        self._original = fa._HASH

        def counting(data=b""):
            self.calls += 1
            return self._original(data)

        fa._HASH = counting
        return self

    def __exit__(self, *exc):
        fa._HASH = self._original


def stripped(packet):
    return dataclasses.replace(packet, disclosed_interval=None,
                               disclosed_key=None)


def rig(length=5000, **receiver_kwargs):
    chain = HashChain(SEED, length=length)
    tx = Transmitter("station-A", chain, delay=3)
    rx = Receiver("station-A", chain.commitment, delay=3,
                  chain_length=length, **receiver_kwargs)
    return chain, tx, rx


class GarbageDisclosureCostTests(unittest.TestCase):
    def test_the_same_garbage_is_hashed_once_and_genuine_still_wins(self):
        chain, tx, rx = rig()
        rx.receive(stripped(tx.broadcast(4997, b"genuine")), 4997)
        with HashCounter() as first:
            verdict = rx.disclose(4997, b"\x00" * 32, received_interval=5000)
        self.assertIn("not on the committed chain", verdict[4997])
        self.assertGreaterEqual(first.calls, 4997)  # the real gap cost
        with HashCounter() as repeats:
            for _ in range(50):
                verdict = rx.disclose(4997, b"\x00" * 32,
                                      received_interval=5000)
        self.assertIn("not on the committed chain", verdict[4997])
        self.assertEqual(repeats.calls, 0)
        # The cache holds only keys judged off-chain, so it can never
        # be the reason the genuine disclosure fails.
        verdict = rx.disclose(4997, chain.key(4997), received_interval=5000)
        self.assertIn("authenticated (delayed", verdict[4997])
        self.assertEqual(rx.authenticated_payloads, {4997: b"genuine"})

    def test_a_full_cache_of_distinct_garbage_cannot_block_the_genuine(self):
        chain, tx, rx = rig(length=512)
        rx.receive(stripped(tx.broadcast(100, b"genuine")), 100)
        for i in range(MAX_REJECTED_DISCLOSURES + 50):
            rx.disclose(100, (i + 1).to_bytes(32, "big"),
                        received_interval=103)
        self.assertLessEqual(len(rx._rejected_disclosures),
                             MAX_REJECTED_DISCLOSURES)
        verdict = rx.disclose(100, chain.key(100), received_interval=103)
        self.assertIn("authenticated (delayed", verdict[100])
        self.assertEqual(rx.authenticated_payloads, {100: b"genuine"})

    def test_distinct_garbage_still_costs_the_gap_declared_not_hidden(self):
        # No cache can tell a never-seen key from the genuine one
        # without hashing it back; pinning the cost keeps the limit
        # honest instead of letting a fix claim more than it does.
        chain, tx, rx = rig()
        rx.receive(stripped(tx.broadcast(4997, b"genuine")), 4997)
        with HashCounter() as counter:
            for i in range(3):
                rx.disclose(4997, (i + 1).to_bytes(32, "big"),
                            received_interval=5000)
        self.assertGreaterEqual(counter.calls, 3 * 4997)
        self.assertIn("authenticated (delayed",
                      rx.disclose(4997, chain.key(4997),
                                  received_interval=5000)[4997])

    def test_a_redundant_disclosure_costs_no_hashing_and_trusts_nothing(self):
        chain, tx, rx = rig()
        rx.receive(stripped(tx.broadcast(4000, b"later")), 4000)
        rx.disclose(3997, chain.key(3997), received_interval=4000)
        with HashCounter() as counter:
            # Garbage and genuine alike, for old intervals: nothing
            # they could settle is still open, so neither is hashed
            # and neither is trusted or stored.
            self.assertEqual(rx.disclose(2000, b"\x01" * 32,
                                         received_interval=4000), {})
            self.assertEqual(rx.disclose(3997, chain.key(3997),
                                         received_interval=4000), {})
        self.assertEqual(counter.calls, 0)
        self.assertEqual(rx._known_keys, {3997: chain.key(3997)})
        self.assertIn("authenticated (delayed",
                      rx.disclose(4000, chain.key(4000),
                                  received_interval=4003)[4000])


class SettlingAndBufferCostTests(unittest.TestCase):
    def test_settling_many_jammed_intervals_is_linear_and_exact(self):
        chain, tx, rx = rig(disclosure_grace_intervals=8192)
        for i in range(1, 601):
            rx.receive(stripped(tx.broadcast(i, f"data-{i}".encode())), i)
        # One forgery among the jammed intervals must still be exposed.
        rx.receive(Packet("station-A", 600, b"forged", 0, b"\x00" * 16), 600)
        with HashCounter() as counter:
            verdicts = rx.disclose(600, chain.key(600), received_interval=603)
        # Quadratic re-hashing cost about 180,000 chain hashes here;
        # one walk back plus a MAC and a marker per candidate is a
        # few thousand. The bound is loose, the verdicts are exact.
        self.assertLess(counter.calls, 600 * 12)
        self.assertEqual(len(verdicts), 600)
        self.assertTrue(all("authenticated (delayed" in v
                            for v in verdicts.values()))
        payloads = rx.drain_authenticated_payloads()
        self.assertEqual(payloads,
                         {i: f"data-{i}".encode() for i in range(1, 601)})

    def test_duplicates_at_one_clock_do_not_rescan_the_buffer(self):
        chain, tx, rx = rig(disclosure_grace_intervals=8192)
        for i in range(1, 301):
            rx.receive(stripped(tx.broadcast(i, b"d")), i)

        class CountingDict(dict):
            iterations = 0

            def __iter__(self):
                CountingDict.iterations += 1
                return super().__iter__()

        rx._buffer = CountingDict(rx._buffer)
        duplicate = stripped(tx.broadcast(300, b"d"))
        for _ in range(200):
            self.assertIn("duplicate", rx.receive(duplicate, 300))
        self.assertEqual(CountingDict.iterations, 0)
        # Expiry is skipped only while the clock stands still: moving
        # it past disclosure plus grace still expires everything.
        verdicts = rx.disclose(301, b"\x00" * 32, received_interval=9000)
        self.assertEqual(sum("expired undisclosed" in v
                             for v in verdicts.values()), 300)
        self.assertEqual(rx.provisional_intervals, [])

    def test_a_giant_payload_is_refused_before_any_hashing(self):
        _, _, rx = rig(length=64)
        with HashCounter() as counter:
            status = rx.receive(
                Packet("station-A", 1, b"x" * 10 ** 7, 0, b"\x00" * 16), 1)
        self.assertIn("exceeds the assumed", status)
        self.assertEqual(counter.calls, 0)


class AbsurdMagnitudeTests(unittest.TestCase):
    def test_absurd_radio_integers_are_refused_never_raised(self):
        chain, tx, rx = rig(length=64)
        huge = 10 ** 5000
        self.assertIn("outside the committed chain",
                      rx.receive(Packet("station-A", huge, b"x", 0,
                                        b"\x00" * 16), 1))
        self.assertIn("outside the committed chain",
                      rx.receive(Packet("station-A", -huge, b"x", 0,
                                        b"\x00" * 16), 1))
        # A genuine packet carrying an absurd piggyback: the packet
        # is buffered, the piggyback refused, the status line itself
        # no longer crashes formatting the claimed interval.
        packet = dataclasses.replace(tx.broadcast(4, b"data-4"),
                                     disclosed_interval=huge)
        status, verdicts = rx.receive_with_verdicts(packet, 4)
        self.assertIn("provisional", status)
        self.assertIn("outside the committed chain", verdicts[huge])
        self.assertIn("authenticated (delayed",
                      rx.disclose(4, chain.key(4), received_interval=7)[4])

    def test_absurd_trusted_magnitudes_are_refused_cleanly(self):
        chain, _, _ = rig(length=64)
        huge = 10 ** 5000
        for call in (
                lambda: pulse_slot(chain.key(1), "s", huge, 16),
                lambda: chain.key(huge),
                lambda: Receiver("s", b"\x00" * 32, delay=-huge,
                                 chain_length=64),
                lambda: verify_chain_key(chain.commitment, 10 ** 7,
                                         b"\x00" * 32),
                lambda: HashChain(SEED, length=10 ** 12),
        ):
            with self.assertRaises(ValueError):
                call()

    def test_every_configuration_magnitude_has_a_declared_cap(self):
        base = dict(delay=3, chain_length=64)
        over = (
            dict(delay=MAX_DISCLOSURE_DELAY + 1, chain_length=64),
            dict(delay=3, chain_length=MAX_CHAIN_LENGTH + 1),
            dict(**base, disclosure_grace_intervals=
                 MAX_DISCLOSURE_GRACE_INTERVALS + 1),
            dict(**base, max_candidates=MAX_CANDIDATES + 1),
            dict(**base, max_payload_bytes=MAX_PAYLOAD_BYTES + 1),
        )
        for kwargs in over:
            with self.assertRaises(ValueError, msg=str(kwargs)):
                Receiver("s", b"\x00" * 32, **kwargs)
        with self.assertRaises(ValueError):
            Receiver("s" * 10 ** 6, b"\x00" * 32, **base)
        # At the caps is still a receiver, not a refusal.
        Receiver("s", b"\x00" * 32, delay=MAX_DISCLOSURE_DELAY,
                 chain_length=MAX_CHAIN_LENGTH,
                 disclosure_grace_intervals=MAX_DISCLOSURE_GRACE_INTERVALS,
                 max_candidates=MAX_CANDIDATES,
                 max_payload_bytes=MAX_PAYLOAD_BYTES)

    def test_the_transmitter_refuses_what_every_receiver_refuses(self):
        chain, tx, rx = rig(length=64)
        with HashCounter() as counter:
            with self.assertRaises(ValueError):
                tx.broadcast(1, b"x" * 10 ** 7)
        self.assertEqual(counter.calls, 0)
        with self.assertRaises(ValueError):
            Transmitter("station-A", chain, delay=MAX_DISCLOSURE_DELAY + 1)
        # A payload at the limit still goes through end to end.
        rx.receive(stripped(tx.broadcast(1, b"x" * 1024)), 1)
        self.assertIn("authenticated (delayed",
                      rx.disclose(1, chain.key(1), received_interval=4)[1])


if __name__ == "__main__":
    unittest.main()
