"""Delayed-disclosure authentication for the Farol eLoran layer (emulation).

What this is, and what it is not
--------------------------------
Signed assistance data authenticate *files*. They do not authenticate
the radio pulses a receiver is ranging on right now: a local
transmitter can replay or synthesize a coherent-looking pulse group,
and a slow data channel cannot close fast integrity by itself. This
module emulates, in plain code, the design the plan now proposes for
that gap, so its guarantees and its limits can be tested instead of
asserted:

1. **TESLA-style delayed disclosure** (one-way hash chain, MAC per
   interval, key disclosed a fixed number of intervals later). TESLA
   has been test-implemented on Loran, and the literature proposes it
   precisely because Loran has no spreading code to encrypt
   (see ``docs/SOURCES.md``). A receiver that recorded a packet
   *before* its key was disclosed can verify afterwards that only
   the chain owner could have produced it.
2. **An unpredictable pulse marker**: the pulse-position slot of a
   dedicated authentication marker is derived from the still-secret
   interval key. A spoofer shifting pulses coherently cannot predict
   the slot; guessing it succeeds with probability ``1/slots`` per
   station and interval, and the recorded slot is checked when the
   key arrives. This binds the *waveform*, not only the data.
3. **Physical cross-checks stay necessary** (not emulated here):
   published analysis shows pulse-position-modulated data symbols,
   multiple tracking points and magnetic-field antennas expose
   tonal spoofing, bounding the induced range error to roughly
   250 m or less in the studied case.

Honest limits, pinned by the tests:

- Authentication is **delayed, not instant**. A position computed
  before disclosure is provisional and must be labelled as such;
  safety-of-life uses that cannot wait the disclosure delay still
  need physical cross-checks and cross-layer comparison. Fast
  integrity is an open problem, not a solved one.
- A packet received **after** its key was disclosed proves nothing
  (anyone can MAC with a public key) and is rejected. That requires
  loose receiver time synchronization, bootstrapped from the signed
  assistance data and the national time layer -- a receiver with no
  trustworthy clock at all cannot use delayed disclosure. Two
  guards, both pinned by adversarial tests after a hidden-client
  review forged a packet through the first version: a packet whose
  key is already known or derivable from a disclosed later key is
  rejected whatever the receiver clock says, and the acceptance
  window is shortened by the full clock tolerance, because a
  *lagging* receiver clock is the dangerous direction -- the key
  may already be public while the receiver still thinks it is not.
- The marker slot must live on a dedicated authentication marker or
  data symbols, not by silently moving the ranging pulses of a
  legacy-compatible signal; the slot count, marker energy and
  receiver gating are waveform design work this emulation does not
  do. No number here is a measurement or a standard.
- Replay inside the acceptance window is detected only as a
  duplicate; a relay that delays the genuine signal by less than an
  interval is bounded by geometry and clock checks, not by MACs.

Demo keys in ``main`` are fixed, public test material, never keys.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import sys
from dataclasses import dataclass, field

_HASH = hashlib.sha256
MAC_BYTES = 16


def _require_int(name: str, value: int, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}, got {value}")
    return value


class HashChain:
    """One-way chain: ``key(i)`` hashes to ``key(i - 1)``.

    ``key(0)`` is the public commitment, distributed in the signed
    assistance data. Keys are used in increasing interval order and
    disclosed later; knowing a disclosed key reveals only earlier
    keys, which are already spent.
    """

    def __init__(self, seed: bytes, length: int):
        if not isinstance(seed, (bytes, bytearray)) or len(seed) < 16:
            raise ValueError("seed must be at least 16 bytes")
        _require_int("length", length, 1)
        keys = [b""] * (length + 1)
        keys[length] = _HASH(bytes(seed)).digest()
        for i in range(length, 0, -1):
            keys[i - 1] = _HASH(keys[i]).digest()
        self._keys = keys
        self.length = length

    @property
    def commitment(self) -> bytes:
        return self._keys[0]

    def key(self, interval: int) -> bytes:
        _require_int("interval", interval, 1)
        if interval > self.length:
            raise ValueError(
                f"interval {interval} beyond chain length {self.length}; "
                "a new chain must be committed before the old one ends"
            )
        return self._keys[interval]


def verify_chain_key(commitment: bytes, interval: int, key: bytes,
                     known: dict[int, bytes] | None = None) -> bool:
    """True if hashing ``key`` back reaches a trusted chain value."""
    _require_int("interval", interval, 1)
    trusted = {0: commitment, **(known or {})}
    if interval in trusted:
        return hmac.compare_digest(trusted[interval], key)
    value, i = key, interval
    while i > 0:
        value = _HASH(value).digest()
        i -= 1
        if i in trusted:
            return hmac.compare_digest(trusted[i], value)
    return False


def pulse_slot(key: bytes, station: str, interval: int, slots: int) -> int:
    """Unpredictable marker slot for one station and interval."""
    _require_int("slots", slots, 2)
    _require_int("interval", interval, 1)
    if not station:
        raise ValueError("station must be a non-empty identifier")
    digest = hmac.new(
        key, f"farol-marker|{station}|{interval}".encode(), _HASH
    ).digest()
    return int.from_bytes(digest[:8], "big") % slots


def _mac(key: bytes, station: str, interval: int, payload: bytes,
         slot: int) -> bytes:
    message = (
        f"farol-interval|{station}|{interval}|{slot}|".encode() + payload
    )
    return hmac.new(key, message, _HASH).digest()[:MAC_BYTES]


@dataclass(frozen=True)
class Packet:
    station: str
    interval: int
    payload: bytes
    observed_slot: int
    mac: bytes
    disclosed_interval: int | None = None
    disclosed_key: bytes | None = None


class Transmitter:
    """One station: MACs interval ``i``, discloses key ``i - delay``."""

    def __init__(self, station: str, chain: HashChain, delay: int,
                 slots: int = 16):
        if not station:
            raise ValueError("station must be a non-empty identifier")
        self.station = station
        self.chain = chain
        self.delay = _require_int("delay", delay, 1)
        self.slots = _require_int("slots", slots, 2)

    def broadcast(self, interval: int, payload: bytes) -> Packet:
        key = self.chain.key(interval)
        slot = pulse_slot(key, self.station, interval, self.slots)
        disclosed = interval - self.delay
        return Packet(
            station=self.station,
            interval=interval,
            payload=bytes(payload),
            observed_slot=slot,
            mac=_mac(key, self.station, interval, bytes(payload), slot),
            disclosed_interval=disclosed if disclosed >= 1 else None,
            disclosed_key=self.chain.key(disclosed) if disclosed >= 1 else None,
        )


@dataclass
class Receiver:
    """Buffers packets, verifies them only when their key is disclosed.

    ``received_interval`` is the receiver's own loosely synchronized
    interval clock; ``sync_tolerance`` is the largest discrepancy,
    in intervals, between that clock and the transmitter's. A packet
    for interval ``i`` is accepted into the buffer only if even a
    maximally lagging receiver clock still places its arrival before
    key ``i`` is disclosed
    (``received_interval + sync_tolerance < i + delay``), it is not
    implausibly early (``received_interval >= i - sync_tolerance``),
    and its key is not already known or derivable from a key this
    receiver has seen disclosed.
    """

    station: str
    commitment: bytes
    delay: int
    slots: int = 16
    sync_tolerance: int = 1
    _buffer: dict[int, Packet] = field(default_factory=dict)
    _known_keys: dict[int, bytes] = field(default_factory=dict)
    _seen: set[int] = field(default_factory=set)

    def __post_init__(self):
        _require_int("delay", self.delay, 1)
        _require_int("slots", self.slots, 2)
        _require_int("sync_tolerance", self.sync_tolerance, 0)
        if self.sync_tolerance >= self.delay:
            raise ValueError(
                "sync_tolerance must be smaller than the disclosure "
                "delay, or a packet could be accepted after its key "
                "is public"
            )

    def receive(self, packet: Packet, received_interval: int) -> str:
        """Buffer a packet; returns a status, never 'authenticated'."""
        if packet.station != self.station:
            return "rejected: wrong station"
        if packet.interval in self._seen:
            return "rejected: duplicate interval (replay)"
        if any(known >= packet.interval for known in self._known_keys):
            # A disclosed later key derives every earlier key, so this
            # interval's key is public here whatever the clock says.
            return ("rejected: interval key already disclosed or "
                    "derivable, proves nothing")
        if (received_interval + self.sync_tolerance
                >= packet.interval + self.delay):
            return ("rejected: arrived after key disclosure, allowing "
                    "for a lagging receiver clock, proves nothing")
        if received_interval < packet.interval - self.sync_tolerance:
            return "rejected: implausibly early for the receiver clock"
        if not 0 <= packet.observed_slot < self.slots:
            return "rejected: marker slot out of range"
        self._seen.add(packet.interval)
        self._buffer[packet.interval] = packet
        return "buffered: provisional, not yet authenticated"

    def disclose(self, interval: int, key: bytes) -> dict[int, str]:
        """Verify a disclosed key and judge every packet it settles."""
        if not verify_chain_key(self.commitment, interval, key,
                                self._known_keys):
            return {interval: "rejected: key is not on the committed chain"}
        self._known_keys[interval] = key
        verdicts = {}
        # This key also derives every earlier key, so it settles any
        # buffered interval up to itself (loss-tolerant disclosure).
        for i in sorted(j for j in self._buffer if j <= interval):
            packet = self._buffer.pop(i)
            interval_key = key
            for _ in range(interval - i):
                interval_key = _HASH(interval_key).digest()
            expected_slot = pulse_slot(interval_key, self.station, i,
                                       self.slots)
            expected_mac = _mac(interval_key, self.station, i,
                                packet.payload, packet.observed_slot)
            if packet.observed_slot != expected_slot:
                verdicts[i] = ("rejected: pulse marker slot does not match "
                               "the disclosed key (coherent spoof exposed)")
            elif not hmac.compare_digest(packet.mac, expected_mac):
                verdicts[i] = "rejected: MAC does not match the disclosed key"
            else:
                verdicts[i] = "authenticated (delayed, not instant)"
        return verdicts

    @property
    def provisional_intervals(self) -> list[int]:
        return sorted(self._buffer)


def spoof_guess_probability(slots: int, stations: int,
                            intervals: int) -> float:
    """Chance of guessing every marker slot, stated assumptions only.

    Independent uniform slots; a spoofer must guess the slot of each
    station it fakes in each interval it wants believed. This is
    exact arithmetic on the stated model, not a measured attack cost:
    it says nothing about jamming, relay, or a receiver that never
    checks.
    """
    _require_int("slots", slots, 2)
    _require_int("stations", stations, 1)
    _require_int("intervals", intervals, 1)
    return float(slots) ** (-stations * intervals)


def detection_latency_seconds(delay: int, interval_seconds: float) -> float:
    """Worst-case time from a faked interval to its verdict."""
    _require_int("delay", delay, 1)
    if interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")
    return delay * interval_seconds


def demo() -> dict:
    chain = HashChain(b"demo-only-public-test-material", length=64)
    tx = Transmitter("station-A", chain, delay=3, slots=16)
    rx = Receiver("station-A", chain.commitment, delay=3, slots=16)
    statuses, verdicts = {}, {}
    for i in range(1, 9):
        packet = tx.broadcast(i, f"corrections-{i}".encode())
        if i == 5:  # coherent local spoof: plausible data, guessed slot
            packet = Packet(packet.station, i, b"corrections-5",
                            (packet.observed_slot + 1) % 16, packet.mac,
                            packet.disclosed_interval, packet.disclosed_key)
        statuses[i] = rx.receive(packet, received_interval=i)
        if packet.disclosed_key is not None:
            verdicts.update(rx.disclose(packet.disclosed_interval,
                                        packet.disclosed_key))
    return {
        "emulation": "delayed-disclosure authentication, not a measurement",
        "receive_status": statuses,
        "verdicts_after_disclosure": verdicts,
        "still_provisional": rx.provisional_intervals,
        "spoof_guess_probability_16_slots_4_stations_1_interval":
            spoof_guess_probability(16, 4, 1),
        "detection_latency_seconds_delay_3_interval_10s":
            detection_latency_seconds(3, 10.0),
        "open_problem": ("authentication is delayed; fast integrity "
                         "before disclosure still needs physical "
                         "cross-checks and cross-layer comparison"),
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args in (["--help"], ["-h"]):
        print(__doc__)
        return 0
    if args:
        print(f"unknown arguments: {' '.join(args)}", file=sys.stderr)
        return 2
    print(json.dumps(demo(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
