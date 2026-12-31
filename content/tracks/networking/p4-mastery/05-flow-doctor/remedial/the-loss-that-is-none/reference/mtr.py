import re
from dataclasses import dataclass

LINE = re.compile(r"\s*(\d+)\.\|--\s+(\S+)\s+([\d.]+)%?\s+(\d+)\s+[\d.]+\s+([\d.]+)\s+([\d.]+)\b")
SOME_LOSS = 1.0
SLOW_MS = 50.0


@dataclass(frozen=True)
class Hop:
    number: int
    host: str | None
    loss: float
    sent: int
    avg: float
    best: float

    @property
    def answers(self) -> bool:
        return self.loss < 100

    @property
    def name(self) -> str:
        return f"{self.number} ({self.host})"


@dataclass(frozen=True)
class Finding:
    kind: str
    hop: int
    text: str


def parse(text: str) -> list[Hop]:
    hops = []
    for match in filter(None, map(LINE.match, text.splitlines())):
        number, host, loss, sent, avg, best = match.groups()
        name = None if host == "???" else host
        hops.append(Hop(int(number), name, float(loss), int(sent), float(avg), float(best)))
    return hops


def _loss_begins(hops: list[Hop]) -> Hop | None:
    last = hops[-1]
    if not last.answers or last.loss <= SOME_LOSS:
        return None
    begin = last
    for hop in reversed(hops):
        if not hop.answers:
            continue
        if hop.loss * 2 < last.loss:
            break
        begin = hop
    return begin


def _slowest_link(answering: list[Hop]) -> Finding | None:
    lowest = [min(later.best for later in answering[i:]) for i in range(len(answering))]
    delays = [now - before for before, now in zip([0.0, *lowest], lowest, strict=False)]
    if not delays or max(delays) <= SLOW_MS:
        return None
    place = delays.index(max(delays))
    before = answering[place - 1].name if place else "you"
    hop = answering[place]
    return Finding("slow", hop.number, f"{delays[place]:.1f} ms between {before} and {hop.name}")


def diagnose(hops: list[Hop]) -> list[Finding]:
    if not hops:
        return []
    findings = []
    answering = [hop for hop in hops if hop.answers]
    if not hops[-1].answers:
        after = answering[-1] if answering else None
        text = f"no answer after {after.name}" if after else "no answer from the start"
        findings.append(Finding("unreachable", after.number if after else 0, text))
    begin = _loss_begins(hops)
    if begin:
        findings.append(Finding("loss", begin.number, f"{hops[-1].loss:.1f}% loss from {begin.name}"))
    if slow := _slowest_link(answering):
        findings.append(slow)
    for hop in answering:
        real = begin is not None and hop.number >= begin.number
        if hop is not hops[-1] and hop.loss > SOME_LOSS and not real:
            findings.append(Finding("harmless", hop.number, f"{hop.name} limits its answers"))
    return findings
