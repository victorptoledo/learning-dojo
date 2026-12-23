"""Read a TCP connection captured with tcpdump and say what is wrong. See README.md."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    time: float
    src: str
    sport: int
    dst: str
    dport: int
    flags: str
    seq: int | None
    ack: int | None
    win: int
    mss: int | None
    length: int


@dataclass(frozen=True)
class Diagnosis:
    verdict: str
    detail: str


LINE = re.compile(
    r"(?P<time>\d+\.\d+) IP (?P<src>\d+(?:\.\d+){3})\.(?P<sport>\d+) > (?P<dst>\d+(?:\.\d+){3})\.(?P<dport>\d+): "
    r"Flags \[(?P<flags>[^\]]*)\](?:, seq (?P<seq>\d+)(?::\d+)?)?(?:, ack (?P<ack>\d+))?"
    r"(?:, win (?P<win>\d+))?(?:, options \[(?P<options>[^\]]*)\])?, length (?P<length>\d+)"
)
MANY = 3  # copies of one segment that nobody acknowledged


def _number(text: str | None) -> int | None:
    return None if text is None else int(text)


def parse(text: str) -> list[Segment]:
    segments = []
    for line in text.splitlines():
        found = LINE.match(line.strip())
        if found is None:
            continue
        mss = re.search(r"mss (\d+)", found["options"] or "")
        segments.append(Segment(
            time=float(found["time"]),
            src=found["src"], sport=int(found["sport"]), dst=found["dst"], dport=int(found["dport"]),
            flags=found["flags"], seq=_number(found["seq"]), ack=_number(found["ack"]),
            win=int(found["win"] or 0), mss=int(mss[1]) if mss else None, length=int(found["length"]),
        ))
    return segments


def _sides(segments: list[Segment]) -> tuple[list[Segment], list[Segment]]:
    client = (segments[0].src, segments[0].sport)
    sent = [s for s in segments if (s.src, s.sport) == client]
    received = [s for s in segments if (s.src, s.sport) != client]
    return sent, received


def _copies(side: list[Segment]) -> dict[tuple[int | None, int], int]:
    """How many times each data segment or SYN of one side was sent."""
    counts: dict[tuple[int | None, int], int] = {}
    for s in side:
        if s.length > 0 or "S" in s.flags:
            counts[(s.seq, s.length)] = counts.get((s.seq, s.length), 0) + 1
    return counts


def _repeats(side: list[Segment]) -> int:
    return sum(count - 1 for count in _copies(side).values())


def summary(segments: list[Segment]) -> dict:
    client, server = _sides(segments)
    answer = next((s for s in server if s.flags == "S."), None)
    rtt = None
    if answer is not None:
        asked = [s.time for s in client if s.flags == "S" and s.time <= answer.time]
        rtt = round(answer.time - asked[-1], 6) if asked else None
    return {
        "rtt": rtt,
        "client_retransmissions": _repeats(client),
        "server_retransmissions": _repeats(server),
        "client_bytes": sum(length for _, length in _copies(client)),
        "server_bytes": sum(length for _, length in _copies(server)),
    }


def _stuck(side: list[Segment], other: list[Segment]) -> tuple[Segment, bool] | None:
    """A data segment sent again and again without an answer, and whether its size is to blame."""
    copies = _copies(side)
    data = [s for s in side if s.length > 0 and s.seq is not None]
    acked = [s for s in data if any(a.ack is not None and a.time >= s.time and a.ack >= s.seq + s.length for a in other)]
    largest = max((s.length for s in acked), default=0)
    for s in data:
        if copies[(s.seq, s.length)] >= MANY and not any((a.seq, a.length) == (s.seq, s.length) for a in acked):
            return s, s.length > largest
    return None


def _longest_wait(client: list[Segment], server: list[Segment]) -> float:
    waits = [0.0]
    for question in client:
        if question.length > 0:
            answers = [s.time for s in server if s.length > 0 and s.time >= question.time]
            waits += [answers[0] - question.time] if answers else []
    return max(waits)


def diagnose(segments: list[Segment]) -> Diagnosis:
    if not segments:
        raise ValueError("an empty capture")
    client, server = _sides(segments)
    if not server:
        return Diagnosis("no answer", f"{len(client)} segments sent, nothing came back: dropped on the way")
    answer = next((s for s in server if s.flags == "S."), None)
    if answer is None:
        if any("R" in s.flags for s in server):
            return Diagnosis("refused", "the host answered, but nothing listens on that port")
        return Diagnosis("healthy", "the capture has no handshake")
    after = [s for s in segments if s.time >= answer.time and s is not answer]
    for name, side, other in (("client", client, server), ("server", server, client)):
        stuck = _stuck(side, other)
        if stuck is not None:
            segment, by_size = stuck
            verdict = "black hole" if by_size else "stalled"
            return Diagnosis(verdict, f"{segment.length} bytes from the {name} at seq {segment.seq} never acknowledged")
    full = next((s for s in after if s.win == 0 and "R" not in s.flags), None)
    if full is not None:
        return Diagnosis("receiver full", f"{full.src} announced a zero window at {full.time:.3f} s")
    reset = next((s for s in after if "R" in s.flags), None)
    if reset is not None:
        return Diagnosis("reset", f"{reset.src} reset the connection at {reset.time:.3f} s")
    facts = summary(segments)
    repeats = facts["client_retransmissions"] + facts["server_retransmissions"]
    sent = sum(1 for s in segments if s.length > 0)
    if sent and repeats / sent > 0.02:
        return Diagnosis("lossy", f"{repeats} retransmissions in {sent} data segments")
    wait = _longest_wait(client, server)
    if wait > 1 and wait > 10 * (facts["rtt"] or 0):
        return Diagnosis("slow server", f"the network answers in {facts['rtt']} s, the application in {wait:.3f} s")
    return Diagnosis("healthy", f"round trip {facts['rtt']} s, {repeats} retransmissions")
