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
- Replay inside the acceptance window is detected only as an exact
  duplicate; a relay that delays the genuine signal by less than an
  interval is bounded by geometry and clock checks, not by MACs.
- Conflicting packets for one interval are all kept, up to a capped
  number of distinct candidates per interval, and judged together
  at disclosure, so one forged packet arriving first no longer
  blocks the genuine one received inside the window. If two or more
  distinct candidates authenticate, the interval is rejected as
  equivocation -- only the key owner can MAC two payloads for one
  interval, so the transmitter equivocated or the key leaked before
  disclosure -- rather than one candidate being chosen silently.
  The cap is an assumed emulation limit, not a standard, and the
  limit that remains is honest: an attacker who fills the candidate
  cap before the genuine packet arrives still denies the interval.
  Denial of service and jamming are not solved by MACs; disclosure
  exposes them, it does not prevent them.
- The candidate cap must not multiply the spoofer's slot guesses.
  A hidden-client review relayed one genuine ``(payload, MAC)`` in
  eight marker-slot variants -- the whole candidate cap -- and the
  variant in the true slot authenticated, so a claimed ``1/16``
  guess per station was really ``8/16``, and ``1/65536`` over four
  stations was really ``1/16``. The ruling applied here: the same
  ``(payload, MAC)`` observed in more than one marker slot is an
  ambiguous waveform, not independent packets, and an interval
  whose would-be authenticating candidate was seen that way never
  authenticates. Only a genuine MAC can pass at all, so a spoofer
  is back to one effective slot guess per station and interval:
  one variant may hit, several variants of the same MAC never do.
  Candidates with a different payload or MAC create no ambiguity
  for the genuine packet, and unauthenticatable garbage repeated
  across slots disqualifies only itself. The trade-off is declared,
  not hidden: an attacker who can hear the genuine packet and add
  a slot variant of it denies that interval. That is denial of
  service, in the same honest class as jamming and the candidate
  flood above -- exposed at disclosure, not prevented -- and it is
  accepted because silently believing a guessed waveform is the
  worse failure for a positioning layer.
- The receiver clock only moves forward. Every well-formed,
  in-chain input records a high-water mark, and a stale clock
  sample is clamped to it instead of reopening an acceptance
  window that has already closed: a review showed a receiver that
  had seen interval 60 accepting, on a stale clock of 50, a packet
  forged with key 50, public since interval 53. Input refused as
  malformed or outside the committed chain mutates no state at
  all, clock included, so garbage cannot poison the high-water
  mark. What this cannot fix is a receiver clock that jumps
  forward wrongly in the first place; the clock is the receiver's
  own trusted sample, not something the radio supplies.
- Receiver state is bounded. Only the latest disclosed key is
  kept (every earlier key derives from it by hashing), and a
  buffered interval expires a stated grace after its scheduled
  disclosure, so jammed or missing disclosures cannot grow the
  buffer without limit. An expired interval never authenticates
  late: the grace is an assumed emulation limit, generous enough
  for loss-tolerant disclosure, and a disclosure later than that
  is treated as no disclosure. Authenticated payloads are held,
  by interval, only until the caller drains them.
- A piggybacked key is used, but never trusted because it rode
  along. Broadcasting interval ``i`` carries key ``i - delay``, and
  ``receive`` used to ignore that field, so a caller that only ever
  received packets -- the natural use of the receiver -- never
  authenticated anything and watched the buffer expire. The packet
  is now judged first, on the receiver clock and the keys already
  known, and the piggybacked disclosure is then put through exactly
  the same chain, schedule and clock checks as a disclosure-only
  transmission. The interval MAC does not cover the piggybacked
  field, so it can be stripped, garbled or replaced in transit:
  a malformed or forged one settles nothing and does not deny the
  packet carrying it, a genuine one settles only intervals already
  buffered inside their window, and the schedule check means no
  packet can ever be authenticated by the key it carries itself.
- The chain tail is disclosed, not abandoned. Piggybacked
  disclosure never reveals the last ``delay`` keys, because no
  later packet carries them; the transmitter therefore exposes
  the tail disclosures explicitly, each still refused by the
  receiver before its schedule. A transmitter that broadcasts a
  tail key early has leaked it whatever receivers refuse; the
  schedule check protects receivers, it does not un-leak a key.
- Equivocation detection is local only. A transmitter (or a
  leaked key) that shows one payload to one receiver and a
  different payload to another, for the same interval, gives each
  receiver a single perfectly authenticating candidate, and
  nothing in this module detects that split view. Detecting it
  needs comparison outside one receiver -- monitors or receivers
  exchanging what they authenticated for each interval -- which
  the plan's monitoring layer would have to provide; it is not
  emulated here and no verdict here claims it.
- Everything arriving by radio is untrusted input, so malformed
  packets and disclosures are rejected, never raised: a hidden-client
  review buffered an interval-0 packet and crashed disclosure with
  it, leaving the genuine interval unjudged, and a claimed disclosure
  interval of a billion would have been hashed a billion times before
  being refused. The receiver therefore also knows the committed
  chain length from the signed assistance data, a disclosure is
  checked against the receiver clock (a key cannot be disclosed
  before its schedule), and intervals outside the chain or ahead of
  that schedule are refused before any hashing. What remains is
  honest: a *distinct* garbage disclosure for a legitimate, already
  scheduled interval still costs hashing back to the nearest trusted
  key -- piggybacked ones included -- because telling it from the
  genuine key is exactly that hashing, so a real receiver must still
  rate-limit disclosures at the radio layer and keep chains short or
  checkpointed in the signed assistance data. What no longer costs
  that hashing is the same garbage again (an exact, capped cache of
  keys already judged off-chain; the genuine key is never in it, so
  garbage cannot block it, and evicting an entry costs the attacker
  a full verification of its own), a disclosure at or below the
  latest known key (redundant whatever it carries, so its key is
  neither hashed nor trusted), or settling many buffered intervals
  (their keys are derived incrementally, once, not re-hashed from
  the disclosed key per interval). Absurd integer magnitudes are
  refused without being formatted -- an interval of ``10 ** 5000``
  used to crash the rejection message itself -- and the trusted
  configuration magnitudes (chain length, delay, grace, candidates,
  payload, station name) carry declared assumed caps, because an
  uncapped magnitude is not fast, it is unbounded. A key leaked
  before its schedule is a compromise of the transmitter, outside
  what delayed disclosure can repair.

Demo keys in ``main`` are fixed, public test material, never keys.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import sys
from dataclasses import dataclass, field

_HASH = hashlib.sha256
MAC_BYTES = 16
KEY_BYTES = 32  # SHA-256 output; commitments and chain keys
# Assumed emulation limit, not a standard. The assumed design has 16
# marker slots; 65,536 is already far beyond any pulse-position
# marker this emulation could mean, and an unbounded count was worse
# than absurd: the slot is derived from 64 digest bits, so slots past
# 2**64 are unreachable and "1/slots" silently overstates the
# spoofer's difficulty, while a huge enough count crashed the guess
# arithmetic with an overflow instead of a clean refusal.
MAX_MARKER_SLOTS = 2 ** 16
# Bound on stations x intervals in the guess arithmetic, generous
# past any network or chain this emulation means (a million stations
# for a million million intervals). Past it the exponent itself no
# longer converts to a float, which used to raise OverflowError.
MAX_GUESS_STATION_INTERVALS = 10 ** 18
# Declared assumed emulation caps, not standards, each generous past
# the assumed design (delay 3, grace 64, 8 candidates, 1,024-byte
# payloads on a slow data channel). Trusted configuration still
# needs them: verifying a disclosure costs one hash per interval of
# gap, a transmitter chain stores one key per interval, and the
# buffer holds delay plus grace intervals of candidates, so an
# uncapped magnitude -- a chain of 10 ** 12, a grace of 10 ** 12, a
# million candidates checked against each arrival -- is not a faster
# receiver, it is an unbounded one. A chain of a million intervals
# is about 116 days at an assumed interval of 10 seconds, after
# which the next committed chain takes over, as the design already
# requires; worst-case verification of one disclosure is then a
# million hashes, stated, not whatever a config file says. The caps
# are individual: maxing every one at once is still an operator
# choice with a large product, and no number here is a measurement.
MAX_CHAIN_LENGTH = 10 ** 6
MAX_DISCLOSURE_DELAY = 1024
MAX_DISCLOSURE_GRACE_INTERVALS = 8192
MAX_CANDIDATES = 64
MAX_PAYLOAD_BYTES = 8192
MAX_STATION_CHARS = 128
# Exact (interval, key) pairs already judged off the committed
# chain. Capped and first-in first-out: the genuine key can never be
# an entry, so no amount of garbage blocks it, and pushing an entry
# out costs the attacker one full verification per eviction.
MAX_REJECTED_DISCLOSURES = 256


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _require_int(name: str, value: int, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < minimum:
        # The value itself is not formatted: an absurd magnitude
        # (10 ** 5000) raises inside integer-to-string conversion,
        # which would turn a clean refusal into a crash.
        raise ValueError(f"{name} must be >= {minimum}")
    return value


def _require_bounded(name: str, value: int, minimum: int,
                     maximum: int) -> int:
    _require_int(name, value, minimum)
    if value > maximum:
        raise ValueError(
            f"{name} must be <= {maximum}, the declared assumed "
            "emulation cap; an uncapped magnitude is unbounded "
            "hashing, memory or buffer, not a faster receiver")
    return value


def _require_slots(slots: int) -> int:
    _require_int("slots", slots, 2)
    if slots > MAX_MARKER_SLOTS:
        raise ValueError(
            f"slots must be <= {MAX_MARKER_SLOTS}, the assumed "
            "emulation limit; more slots than the 64-bit slot "
            "derivation can reach would overstate the spoofer's "
            "difficulty instead of measuring it")
    return slots


def _require_station(station: str) -> str:
    if not isinstance(station, str) or not station:
        raise ValueError("station must be a non-empty identifier")
    if len(station) > MAX_STATION_CHARS:
        raise ValueError(
            f"station must be at most {MAX_STATION_CHARS} characters, "
            "the declared assumed emulation cap")
    if "|" in station:
        # The marker and MAC messages are pipe-separated, so a pipe
        # in the identifier makes two different (station, interval,
        # slot, payload) tuples encode to the same MAC message under
        # one key. Refusing it keeps the encoding unambiguous.
        raise ValueError(
            "station must not contain '|', the field separator of "
            "the marker and MAC messages")
    return station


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
        _require_bounded("length", length, 1, MAX_CHAIN_LENGTH)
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
                f"interval beyond chain length {self.length}; "
                "a new chain must be committed before the old one ends"
            )
        return self._keys[interval]


def verify_chain_key(commitment: bytes, interval: int, key: bytes,
                     known: dict[int, bytes] | None = None) -> bool:
    """True if hashing ``key`` back reaches a trusted chain value.

    ``known`` holds keys already verified on this chain; the nearest
    one is the anchor, below the interval (hash ``key`` back to it)
    or above it (hash the known later key back to the interval), so
    keeping only the latest disclosed key still verifies every
    earlier one. An entry for interval 0 in ``known`` is ignored,
    never honoured: the commitment comes from the signed assistance
    data, and a caller-supplied ``known={0: foreign}`` must not be
    able to re-anchor the chain onto a foreign one.
    """
    _require_bounded("interval", interval, 1, MAX_CHAIN_LENGTH)
    for name, value in (("commitment", commitment), ("key", key)):
        if not isinstance(value, bytes) or len(value) != KEY_BYTES:
            raise ValueError(f"{name} must be {KEY_BYTES} bytes")
    if known is not None and not isinstance(known, dict):
        raise ValueError("known must be a dict of interval to key, or None")
    trusted = {0: commitment}
    for known_interval, known_key in (known or {}).items():
        if _is_int(known_interval) and known_interval == 0:
            continue  # the commitment is not the caller's to replace
        _require_bounded("known interval", known_interval, 1,
                         MAX_CHAIN_LENGTH)
        if not isinstance(known_key, bytes) or len(known_key) != KEY_BYTES:
            raise ValueError(f"known key must be {KEY_BYTES} bytes")
        trusted[known_interval] = known_key
    if interval in trusted:
        return hmac.compare_digest(trusted[interval], key)
    below = max(i for i in trusted if i < interval)
    above = min((i for i in trusted if i > interval), default=None)
    if above is not None and above - interval < interval - below:
        value = trusted[above]
        for _ in range(above - interval):
            value = _HASH(value).digest()
        return hmac.compare_digest(value, key)
    value = key
    for _ in range(interval - below):
        value = _HASH(value).digest()
    return hmac.compare_digest(trusted[below], value)


def pulse_slot(key: bytes, station: str, interval: int, slots: int) -> int:
    """Unpredictable marker slot for one station and interval."""
    _require_slots(slots)
    _require_bounded("interval", interval, 1, MAX_CHAIN_LENGTH)
    _require_station(station)
    if not isinstance(key, bytes) or len(key) != KEY_BYTES:
        raise ValueError(f"key must be {KEY_BYTES} bytes")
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
    """One station: MACs interval ``i``, discloses key ``i - delay``.

    Broadcasting the same interval twice is deliberately not refused
    here: the emulation needs it to model a transmitter that
    equivocates or a key that leaked, and the receiver tests pin
    what happens then. A real transmitter must never reuse an
    interval, and nothing here is that guard.
    """

    def __init__(self, station: str, chain: HashChain, delay: int,
                 slots: int = 16, max_payload_bytes: int = 1024):
        self.station = _require_station(station)
        if not isinstance(chain, HashChain):
            raise ValueError("chain must be a HashChain")
        self.chain = chain
        self.delay = _require_bounded("delay", delay, 1,
                                      MAX_DISCLOSURE_DELAY)
        self.slots = _require_slots(slots)
        # The same assumed limit the receiver enforces, so the
        # transmitter cannot spend a MAC over a payload -- 100 MB
        # measured in review -- that every receiver refuses unread.
        self.max_payload_bytes = _require_bounded(
            "max_payload_bytes", max_payload_bytes, 1, MAX_PAYLOAD_BYTES)

    def broadcast(self, interval: int, payload: bytes) -> Packet:
        if not isinstance(payload, (bytes, bytearray)):
            # bytes(5) is five zero bytes, not a payload anyone chose.
            raise ValueError("payload must be bytes")
        if len(payload) > self.max_payload_bytes:
            raise ValueError(
                f"payload of {len(payload)} bytes exceeds the assumed "
                f"{self.max_payload_bytes}-byte limit every receiver "
                "enforces")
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

    def tail_disclosures(self) -> list[tuple[int, bytes]]:
        """The keys no piggybacked packet ever carries, on schedule.

        Broadcasting interval ``i`` discloses key ``i - delay``, so
        after the last broadcast the last ``delay`` intervals (the
        whole chain, if it is shorter than the delay) would stay
        provisional forever. Each ``(interval, key)`` here is due at
        ``interval + delay`` and must be broadcast then, as a
        disclosure-only transmission while the next committed chain
        takes over; disclosing them one by one on schedule keeps
        every tail interval at the normal detection latency, where
        waiting for the final key alone would delay the earlier tail
        and could let it expire. The receiver refuses any of them
        before its schedule, but that protects receivers only: a key
        broadcast early is leaked however politely it is refused.
        """
        first = max(1, self.chain.length - self.delay + 1)
        return [(i, self.chain.key(i))
                for i in range(first, self.chain.length + 1)]

    def final_disclosure(self) -> tuple[int, bytes]:
        """The last chain key, due at ``chain length + delay``.

        It derives every earlier key, so on its own it settles any
        tail interval still buffered within the receiver's grace;
        :meth:`tail_disclosures` is the on-schedule path.
        """
        return self.chain.length, self.chain.key(self.chain.length)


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

    An interval holds up to ``max_candidates`` distinct conflicting
    packets (distinct by payload, observed slot and MAC), judged
    together at disclosure: keeping only the first arrival would let
    one forged packet deny the interval to the genuine one. The cap
    is an assumed emulation limit, not a standard; a flood that
    fills it before the genuine packet arrives still denies the
    interval, and that denial is exposed, not prevented.

    ``chain_length`` comes with the commitment in the signed
    assistance data: without it, a claimed interval of a billion
    would be hashed a billion times before it could be refused.
    Malformed radio input is rejected with a reason, never raised,
    so one garbage packet cannot crash the disclosure that would
    have judged the genuine intervals behind it.

    The clock is monotonic: a sample older than the newest one seen
    on well-formed, in-chain input is clamped to that high-water
    mark, in ``receive`` and ``disclose`` alike, so a stale sample
    cannot reopen a closed window. Input refused as malformed or
    outside the chain records no clock and mutates nothing.

    State is bounded. Only the latest disclosed key is kept, and a
    buffered interval ``i`` expires once the clock passes
    ``i + delay + disclosure_grace_intervals + sync_tolerance`` --
    its scheduled disclosure, plus an assumed grace for lost or
    jammed disclosures, plus the tolerance so a fast receiver clock
    does not expire an interval early. The grace is an assumed
    emulation limit, not a standard; an expired interval is dropped
    and never authenticates late. What authenticated is not left to
    guesswork either: the payload of every authenticated interval
    is held in ``authenticated_payloads`` until the caller drains
    it with ``drain_authenticated_payloads``, and draining is the
    caller's duty -- undrained payloads are bounded only by the
    chain length and the payload cap.
    """

    station: str
    commitment: bytes
    delay: int
    chain_length: int
    slots: int = 16
    sync_tolerance: int = 1
    max_candidates: int = 8
    # Assumed emulation limit, not a standard: the slow data channel
    # carries small corrections, and an unbounded payload would let
    # a handful of buffered candidates exhaust receiver memory.
    max_payload_bytes: int = 1024
    # Assumed emulation limit, not a standard: intervals of grace
    # after a scheduled disclosure before the buffered interval
    # expires. Generous next to any plausible delay, so loss-tolerant
    # disclosure keeps working, finite so jammed disclosures cannot
    # grow the buffer without limit.
    disclosure_grace_intervals: int = 64
    _buffer: dict[int, list[Packet]] = field(default_factory=dict)
    # At most one entry: the latest disclosed key, from which every
    # earlier key derives by hashing.
    _known_keys: dict[int, bytes] = field(default_factory=dict)
    _authenticated_payloads: dict[int, bytes] = field(default_factory=dict)
    _clock_high_water: int | None = None
    _expiry_checked_clock: int | None = None
    # Exact (interval, key) pairs judged off-chain, oldest first,
    # capped at MAX_REJECTED_DISCLOSURES. Only a key that failed
    # verification against the commitment enters, so the genuine
    # key never can, and an off-chain verdict never expires: the
    # commitment does not change and known keys are on it.
    _rejected_disclosures: dict[tuple[int, bytes], None] = field(
        default_factory=dict)

    def __post_init__(self):
        _require_station(self.station)
        if (not isinstance(self.commitment, bytes)
                or len(self.commitment) != KEY_BYTES):
            raise ValueError(f"commitment must be {KEY_BYTES} bytes")
        _require_bounded("delay", self.delay, 1, MAX_DISCLOSURE_DELAY)
        _require_bounded("chain_length", self.chain_length, 1,
                         MAX_CHAIN_LENGTH)
        _require_bounded("max_payload_bytes", self.max_payload_bytes, 1,
                         MAX_PAYLOAD_BYTES)
        _require_slots(self.slots)
        _require_int("sync_tolerance", self.sync_tolerance, 0)
        _require_bounded("max_candidates", self.max_candidates, 1,
                         MAX_CANDIDATES)
        _require_bounded("disclosure_grace_intervals",
                         self.disclosure_grace_intervals, 0,
                         MAX_DISCLOSURE_GRACE_INTERVALS)
        if self.sync_tolerance >= self.delay:
            raise ValueError(
                "sync_tolerance must be smaller than the disclosure "
                "delay, or a packet could be accepted after its key "
                "is public"
            )

    def _malformed(self, packet: Packet,
                   received_interval: int) -> str | None:
        """Why this radio input is not even a packet, or None."""
        if not isinstance(packet, Packet):
            return "not a packet"
        if not _is_int(received_interval) or received_interval < 0:
            return "receiver clock is not a non-negative integer interval"
        if not isinstance(packet.station, str) or not packet.station:
            return "station is not a non-empty identifier"
        if not _is_int(packet.interval):
            return "interval is not an integer"
        if not 1 <= packet.interval <= self.chain_length:
            # The claimed interval is not formatted: 10 ** 5000
            # raises inside integer-to-string conversion, so the
            # rejection itself used to crash on radio input.
            return ("interval is outside the "
                    f"committed chain of {self.chain_length}")
        if not _is_int(packet.observed_slot):
            return "marker slot is not an integer"
        if not isinstance(packet.payload, bytes):
            return "payload is not bytes"
        if len(packet.payload) > self.max_payload_bytes:
            return (f"payload of {len(packet.payload)} bytes exceeds "
                    f"the assumed {self.max_payload_bytes}-byte limit")
        if (not isinstance(packet.mac, bytes)
                or len(packet.mac) != MAC_BYTES):
            return f"MAC is not {MAC_BYTES} bytes"
        return None

    def _advance_clock(
            self, received_interval: int) -> tuple[int, dict[int, str]]:
        """Clamp a clock sample to the high-water mark; expire buffer.

        Returns the effective clock and a verdict for every interval
        this sample expired. Called only for well-formed, in-chain
        input, so refused garbage can neither move the clock nor
        expire anything.
        """
        if (self._clock_high_water is None
                or received_interval > self._clock_high_water):
            self._clock_high_water = received_interval
        clock = self._clock_high_water
        if clock == self._expiry_checked_clock:
            # Expiry depends only on the clock, and a packet accepted
            # at this clock arrived before its disclosure, so it
            # cannot already be past disclosure plus grace. Rescanning
            # the whole buffer per arrival let a flood of duplicates
            # at one clock bill one full buffer scan each.
            return clock, {}
        self._expiry_checked_clock = clock
        expired = {}
        for i in sorted(self._buffer):
            deadline = (i + self.delay + self.disclosure_grace_intervals
                        + self.sync_tolerance)
            if clock > deadline:
                del self._buffer[i]
                expired[i] = (
                    f"rejected: expired undisclosed (no disclosure by "
                    f"interval {deadline}, the scheduled disclosure "
                    f"plus the assumed "
                    f"{self.disclosure_grace_intervals}-interval grace; "
                    "an expired interval never authenticates late)")
        return clock, expired

    def receive(self, packet: Packet, received_interval: int) -> str:
        """Buffer a packet and use any key it piggybacks; status only.

        The status is about this packet, so it is never
        'authenticated': authentication is delayed, and no packet is
        ever authenticated by the key it carries itself. It does say
        what the piggybacked disclosure produced; the per-interval
        verdicts themselves are :meth:`receive_with_verdicts`, and
        what authenticated is in ``authenticated_payloads``.
        """
        status, _verdicts = self.receive_with_verdicts(
            packet, received_interval)
        return status

    def receive_with_verdicts(
            self, packet: Packet,
            received_interval: int) -> tuple[str, dict[int, str]]:
        """Receive one packet; also return every verdict it caused.

        Broadcasting interval ``i`` piggybacks key ``i - delay``, and
        ignoring that field -- as this receiver once did -- meant a
        caller that only ever received packets authenticated nothing
        and watched the buffer expire. The field is used here, but it
        is untrusted radio input like everything else, and the
        interval MAC does not cover it, so it can be stripped, garbled
        or replaced in transit. Three rules keep using it safe:

        1. The packet is judged first, on the receiver clock and the
           keys already known, and buffered or refused on its own
           merits. A malformed or forged piggyback therefore cannot
           deny the genuine packet carrying it, and a packet refused
           as malformed or for another station mutates nothing at
           all, its piggyback included -- garbage still cannot poison
           the clock.
        2. The piggybacked disclosure then goes through
           :meth:`disclose` unchanged: committed chain, disclosure
           schedule, monotonic clock, refused before any hashing when
           absurd or early. A well-formed packet refused for another
           reason -- a duplicate, a flood, a late arrival -- can still
           carry the genuine scheduled key, and using it is safe for
           the same reason a disclosure-only transmission is: the key
           is verified against the commitment, not believed.
        3. The schedule check is what no ordering may lose. A packet
           buffered inside its window arrived, tolerance included,
           before ``interval + delay``, so every key whose disclosure
           is due by then is for a strictly earlier interval: the key
           a packet carries can never authenticate that packet, and a
           forgery MACed with an already public key is refused by the
           window before its own piggyback is even looked at.

        A piggyback with only one of interval and key present is
        ignored and said so; a present one is never raised on,
        whatever types or magnitudes arrived. The verdicts returned
        are every interval this call settled, expired or refused a
        disclosure for; an interval that expired in this call keeps
        its expiry verdict even if the piggyback also named it.
        """
        malformed = self._malformed(packet, received_interval)
        if malformed:
            return f"rejected: malformed packet ({malformed})", {}
        if packet.station != self.station:
            return "rejected: wrong station", {}
        # A stale sample is clamped to the newest clock already seen:
        # it must not reopen a window that has closed.
        received_interval, expired = self._advance_clock(received_interval)
        status = self._buffer_packet(packet, received_interval)
        verdicts = dict(expired)
        disclosed, key = packet.disclosed_interval, packet.disclosed_key
        if (disclosed is None) != (key is None):
            status += ("; piggybacked disclosure ignored (interval "
                       "and key must both be present)")
        elif disclosed is not None:
            # Exactly the disclosure-only path, on the clamped clock:
            # chain commitment, schedule and bounds are not re-decided
            # here, so the two paths can never drift apart.
            for interval, verdict in self.disclose(
                    disclosed, key,
                    received_interval=received_interval).items():
                verdicts.setdefault(interval, verdict)
            settled = sorted(i for i in verdicts if i not in expired)
            # An absurd claimed interval stays a verdict key, but is
            # never formatted: 10 ** 5000 crashes integer-to-string
            # conversion, and the status line is not worth a crash.
            labelled = [i if abs(i) <= MAX_CHAIN_LENGTH
                        else "an absurd interval" for i in settled]
            status += (f"; piggybacked disclosure produced verdicts "
                       f"for intervals {labelled}" if settled else
                       "; piggybacked disclosure settled nothing")
        if expired:
            status += f"; intervals {sorted(expired)} expired undisclosed"
        return status, verdicts

    def _buffer_packet(self, packet: Packet, received_interval: int) -> str:
        """Judge the packet itself, before any piggyback is looked at."""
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
        candidates = self._buffer.setdefault(packet.interval, [])
        fingerprint = (packet.payload, packet.observed_slot, packet.mac)
        if any((c.payload, c.observed_slot, c.mac) == fingerprint
               for c in candidates):
            return "rejected: duplicate packet (replay)"
        if len(candidates) >= self.max_candidates:
            return ("rejected: candidate limit for the interval reached "
                    f"({self.max_candidates}); a flood before the genuine "
                    "packet can still deny the interval")
        candidates.append(packet)
        if len(candidates) > 1:
            return (f"buffered: provisional, conflicting candidate "
                    f"{len(candidates)} for the interval, not yet "
                    "authenticated")
        return "buffered: provisional, not yet authenticated"

    def disclose(self, interval: int, key: bytes,
                 received_interval: int) -> dict[int, str]:
        """Verify a disclosed key and judge every packet it settles.

        ``received_interval`` is the same loosely synchronized
        receiver clock ``receive`` uses, and it is required here too:
        key ``i`` is scheduled for disclosure at ``i + delay``, so a
        claimed disclosure ahead of that schedule -- or outside the
        committed chain -- is refused before any hashing, instead of
        letting an attacker name a huge interval and bill the
        receiver one hash per interval. A malformed interval is
        reported under key 0, which is never a valid interval.
        """
        if not _is_int(interval) or not _is_int(received_interval) \
                or received_interval < 0:
            return {0: "rejected: malformed disclosure (interval and "
                       "receiver clock must be integer intervals)"}
        if not 1 <= interval <= self.chain_length:
            return {interval: (
                f"rejected: interval outside the committed chain of "
                f"{self.chain_length}, refused before any hashing")}
        # Same monotonic clock as receive: a stale sample cannot make
        # a disclosure look early, or a buffered interval look young.
        received_interval, expired = self._advance_clock(received_interval)
        if interval > received_interval + self.sync_tolerance - self.delay:
            return {**expired, interval: (
                "rejected: disclosure claimed before its schedule "
                "for the receiver clock, refused before any hashing")}
        if not isinstance(key, bytes) or len(key) != KEY_BYTES:
            return {**expired, interval: (
                f"rejected: malformed key (not {KEY_BYTES} bytes)")}
        if self._known_keys and interval <= max(self._known_keys):
            # Redundant whatever it carries: every interval it could
            # settle was settled or refused when the later key was
            # verified, and new packets for them are refused as
            # already disclosed. The key is therefore neither hashed
            # nor trusted -- garbage for an old interval used to bill
            # the whole gap back to the nearest anchor, every time,
            # for a verdict that could change nothing.
            return dict(expired)
        if (interval, key) in self._rejected_disclosures:
            return {**expired, interval:
                    "rejected: key is not on the committed chain"}
        if not verify_chain_key(self.commitment, interval, key,
                                self._known_keys):
            # Remember the exact pair, capped and first-in first-out.
            # This is not a rate limit and cannot become one: only a
            # key already judged off-chain is stored, so the genuine
            # disclosure behind any amount of garbage is verified and
            # accepted exactly as before, and evicting an entry costs
            # the attacker a full verification of its own. A distinct
            # garbage key still costs the gap hashing -- telling it
            # from the genuine key is that hashing -- which stays a
            # declared limit for radio-layer rate limiting, short
            # chains and signed checkpoints.
            self._rejected_disclosures[(interval, key)] = None
            while len(self._rejected_disclosures) > MAX_REJECTED_DISCLOSURES:
                del self._rejected_disclosures[
                    next(iter(self._rejected_disclosures))]
            return {**expired, interval:
                    "rejected: key is not on the committed chain"}
        if not self._known_keys or interval > max(self._known_keys):
            # Only the latest key is kept; earlier ones derive from it.
            self._known_keys = {interval: key}
        verdicts = dict(expired)
        # This key also derives every earlier key, so it settles any
        # buffered interval up to itself (loss-tolerant disclosure).
        settling = sorted(j for j in self._buffer if j <= interval)
        # Derive every settling key in one walk back from the
        # disclosed key. Re-hashing from it per interval was quadratic
        # in the buffered count -- 3,000 jammed intervals cost about
        # 4.5 million hashes to settle instead of about 3,000 -- so
        # the disclosure that ends a jamming run was itself the
        # denial of service. Same keys, same verdicts, linear work.
        interval_keys, value, at = {}, key, interval
        for i in reversed(settling):
            while at > i:
                value = _HASH(value).digest()
                at -= 1
            interval_keys[i] = value
        for i in settling:
            candidates = self._buffer.pop(i)
            interval_key = interval_keys[i]
            expected_slot = pulse_slot(interval_key, self.station, i,
                                       self.slots)
            # The same (payload, MAC) in several marker slots is one
            # waveform guessed several ways, not independent packets.
            slots_seen: dict[tuple[bytes, bytes], set[int]] = {}
            for packet in candidates:
                slots_seen.setdefault((packet.payload, packet.mac),
                                      set()).add(packet.observed_slot)
            authenticated, failures = [], []
            for packet in candidates:
                expected_mac = _mac(interval_key, self.station, i,
                                    packet.payload, packet.observed_slot)
                if packet.observed_slot != expected_slot:
                    failures.append(
                        "rejected: pulse marker slot does not match "
                        "the disclosed key (coherent spoof exposed)")
                elif not hmac.compare_digest(packet.mac, expected_mac):
                    failures.append(
                        "rejected: MAC does not match the disclosed key")
                else:
                    authenticated.append(packet)
            ambiguous = [p for p in authenticated
                         if len(slots_seen[(p.payload, p.mac)]) > 1]
            if ambiguous:
                # Without this, the candidate cap multiplies the slot
                # guesses: eight relayed variants of one genuine MAC
                # turned 1/16 per station into 8/16. Several variants
                # of the same MAC now never authenticate, so one
                # effective guess remains. The declared cost is denial
                # of service: adding a variant of the genuine packet
                # denies the interval, exposed here, not prevented.
                variants = max(len(slots_seen[(p.payload, p.mac)])
                               for p in ambiguous)
                verdicts[i] = (
                    f"rejected: ambiguous waveform (the same payload "
                    f"and MAC observed in {variants} marker slots, so "
                    "the marker was guessed several ways or a variant "
                    "was added to deny the interval; the interval never "
                    "authenticates and no candidate is chosen)")
            elif len(authenticated) > 1:
                # Distinct candidates, so only the key owner could have
                # MACed them all: never choose one silently.
                verdicts[i] = (
                    f"rejected: equivocation ({len(authenticated)} "
                    "distinct candidates authenticate for the same "
                    "interval, so the transmitter equivocated or the "
                    "key leaked before disclosure; no candidate is "
                    "chosen)")
            elif len(authenticated) == 1:
                self._authenticated_payloads[i] = authenticated[0].payload
                verdicts[i] = "authenticated (delayed, not instant)"
                if failures:
                    verdicts[i] += (
                        f"; {len(failures)} conflicting candidate(s) "
                        "discarded at disclosure")
            elif len(candidates) == 1:
                verdicts[i] = failures[0]
            else:
                verdicts[i] = (
                    f"rejected: no candidate authenticated "
                    f"({len(candidates)} conflicting candidates, none "
                    "matched the disclosed key)")
        return verdicts

    @property
    def provisional_intervals(self) -> list[int]:
        return sorted(self._buffer)

    @property
    def authenticated_payloads(self) -> dict[int, bytes]:
        """Undrained authenticated payloads, by interval (a copy).

        A verdict string alone never said *which* candidate won, so a
        caller holding a genuine and a forged payload had to guess.
        Only an interval that authenticated exactly one candidate
        appears here; equivocation, ambiguity, expiry and failure
        put nothing in.
        """
        return dict(self._authenticated_payloads)

    def drain_authenticated_payloads(self) -> dict[int, bytes]:
        """Take every undrained authenticated payload and clear them.

        Draining is the caller's duty: payloads are kept, undropped,
        until drained, so a caller that never drains holds up to one
        capped payload per chain interval.
        """
        drained, self._authenticated_payloads = (
            self._authenticated_payloads, {})
        return drained


def _guess_exponent(slots: int, stations: int, intervals: int) -> int:
    """Validated station-intervals a spoofer must all guess right."""
    _require_slots(slots)
    _require_int("stations", stations, 1)
    _require_int("intervals", intervals, 1)
    exponent = stations * intervals
    if exponent > MAX_GUESS_STATION_INTERVALS:
        raise ValueError(
            f"stations x intervals must be <= "
            f"{MAX_GUESS_STATION_INTERVALS}, the assumed emulation "
            "bound; past it the exponent itself stops converting to "
            "a float and the arithmetic crashed instead of refusing")
    return exponent


def spoof_guess_probability(slots: int, stations: int,
                            intervals: int) -> float:
    """Chance of guessing every marker slot, stated assumptions only.

    Independent uniform slots; a spoofer must guess the slot of each
    station it fakes in each interval it wants believed. One
    effective guess per station and interval is a receiver rule, not
    a gift of the arithmetic: it holds only because ``Receiver``
    rejects the same payload and MAC observed in more than one
    marker slot as an ambiguous waveform. Without that rule the
    candidate cap multiplies the guesses -- eight candidates over
    sixteen slots and four stations give ``(8/16) ** 4 = 1/16``,
    not ``16 ** -4``. This is exact arithmetic on the stated model,
    not a measured attack cost: it says nothing about jamming,
    denial of service by added slot variants, relay inside the
    window, or a receiver that never checks.

    The inputs are bounded, and a probability too small for a float
    is refused rather than returned. Unbounded, this crashed with
    ``OverflowError`` on huge slots or counts, claimed ``1/slots``
    for slot counts the 64-bit slot derivation can never reach, and
    -- the dangerous one for a security number -- silently returned
    ``0.0`` once the true probability underflowed the smallest
    float, which reads as "impossible" when it only means "smaller
    than about 5e-324". Ask :func:`spoof_guess_log10_probability`
    for those cases. Probabilities near the bottom of the float
    range are subnormal and lose relative precision; the logarithm
    is the honest form there too.
    """
    exponent = _guess_exponent(slots, stations, intervals)
    probability = float(slots) ** -exponent
    if probability == 0.0:
        raise ValueError(
            "the guess probability is smaller than the smallest "
            "float (about 5e-324), not zero; use "
            "spoof_guess_log10_probability instead of reading an "
            "underflow as impossibility")
    return probability


def spoof_guess_log10_probability(slots: int, stations: int,
                                  intervals: int) -> float:
    """Base-10 logarithm of :func:`spoof_guess_probability`.

    Same model, same bounds, and the form that stays meaningful
    where the probability itself underflows a float: a result of
    ``-602.06`` is one chance in ``10 ** 602.06``, a very small
    number that is still not zero and still not a measured attack
    cost.
    """
    exponent = _guess_exponent(slots, stations, intervals)
    return -float(exponent) * math.log10(slots)


def detection_latency_seconds(delay: int, interval_seconds: float) -> float:
    """Worst-case time from a faked interval to its verdict."""
    _require_int("delay", delay, 1)
    finite = False
    if isinstance(interval_seconds, (int, float)):
        try:
            finite = math.isfinite(interval_seconds)
        except OverflowError:
            # An int with hundreds of digits: isfinite converts to
            # float first, and that conversion is where this crashed.
            finite = False
    if (isinstance(interval_seconds, bool)
            or not isinstance(interval_seconds, (int, float))
            or not finite
            or interval_seconds <= 0):
        raise ValueError(
            "interval_seconds must be a finite positive number")
    try:
        latency = delay * interval_seconds
    except OverflowError:
        raise ValueError(
            "the detection latency is too large to represent as a "
            "finite number of seconds") from None
    if isinstance(latency, float) and not math.isfinite(latency):
        # 3 intervals of 1e308 seconds is not a latency of infinity
        # anyone can plan around; it is an input outside the model.
        raise ValueError(
            "the detection latency is too large to represent as a "
            "finite number of seconds")
    return latency

def demo() -> dict:
    chain = HashChain(b"demo-only-public-test-material", length=64)
    tx = Transmitter("station-A", chain, delay=3, slots=16)
    rx = Receiver("station-A", chain.commitment, delay=3,
                  chain_length=chain.length, slots=16)
    statuses, verdicts = {}, {}
    for i in range(1, 9):
        packet = tx.broadcast(i, f"corrections-{i}".encode())
        if i == 5:  # coherent local spoof: plausible data, guessed slot
            packet = Packet(packet.station, i, b"corrections-5",
                            (packet.observed_slot + 1) % 16, packet.mac,
                            packet.disclosed_interval, packet.disclosed_key)
        # Receiving is enough: the key each packet piggybacks goes
        # through the same checks as a disclosure-only transmission.
        statuses[i], caused = rx.receive_with_verdicts(
            packet, received_interval=i)
        verdicts.update(caused)
    return {
        "emulation": "delayed-disclosure authentication, not a measurement",
        "receive_status": statuses,
        "verdicts_after_disclosure": verdicts,
        "authenticated_payloads": {
            i: payload.decode()
            for i, payload in rx.drain_authenticated_payloads().items()},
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
