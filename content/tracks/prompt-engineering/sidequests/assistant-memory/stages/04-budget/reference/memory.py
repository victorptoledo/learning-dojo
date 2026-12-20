"""Long-term memory for an assistant: notes kept outside the context window. See README.md."""

import html
import json
import math
import os
import re
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta

KINDS = {"fact": None, "preference": None, "task": timedelta(days=7)}
"""The kinds of note, and how long a note of that kind stays active (None: until replaced)."""

KEY = re.compile(r"[a-z0-9]+(?:[.-][a-z0-9]+)*")


@dataclass(frozen=True)
class Note:
    key: str
    text: str
    kind: str
    importance: int
    at: datetime
    source: str


def check(key, text, kind, importance):
    """The problems with a note's fields, in field order; empty when they are valid."""
    problems = []
    if not isinstance(key, str) or not KEY.fullmatch(key):
        problems.append(f"bad key {key!r}")
    if not isinstance(text, str) or not text.strip():
        problems.append("empty text")
    if kind not in KINDS:
        problems.append(f"unknown kind {kind!r}")
    if type(importance) is not int or not 1 <= importance <= 5:
        problems.append(f"importance must be 1 to 5, got {importance!r}")
    return problems


class Memory:
    def __init__(self):
        self._history = {}

    def remember(self, key, text, *, kind, importance, at, source):
        """Stores a note; a note with the same key replaces it and goes into its history."""
        problems = check(key, text, kind, importance)
        if not isinstance(at, datetime) or at.tzinfo is None:
            problems.append("the time must be an aware datetime")
        if problems:
            raise ValueError("; ".join(problems))
        versions = self._history.setdefault(key, [])
        if versions and at < versions[-1].at:
            raise ValueError(
                f"{key} has a newer version from {versions[-1].at.isoformat()}"
            )
        note = Note(key, text.strip(), kind, importance, at, source)
        versions.append(note)
        return note

    def get(self, key, *, now):
        """The current version of a note, or None when there is none or it expired."""
        versions = self._history.get(key)
        if not versions:
            return None
        note = versions[-1]
        return note if is_active(note, now) else None

    def history(self, key):
        return list(self._history.get(key, []))

    def forget(self, key):
        """Removes a note and its history; whether there was one."""
        return self._history.pop(key, None) is not None

    def active(self, now):
        """The current, unexpired notes, sorted by key."""
        notes = (versions[-1] for versions in self._history.values())
        return sorted((n for n in notes if is_active(n, now)), key=lambda n: n.key)

    def save(self, path):
        """Writes every version as JSON, atomically: a temporary file renamed over the target."""
        data = {
            "version": 1,
            "notes": [
                {**asdict(note), "at": note.at.isoformat()}
                for key in sorted(self._history)
                for note in self._history[key]
            ],
        }
        folder = os.path.dirname(os.path.abspath(path))
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".memory-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as out:
                json.dump(data, out, ensure_ascii=False, indent=2)
                out.write("\n")
                out.flush()
                os.fsync(out.fileno())
            os.replace(tmp, path)
        except BaseException:
            os.unlink(tmp)
            raise

    @classmethod
    def load(cls, path):
        """Reads a file written by save; a missing file is an empty memory."""
        memory = cls()
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return memory
        if data.get("version") != 1:
            raise ValueError(f"unsupported memory version {data.get('version')!r}")
        for item in data["notes"]:
            memory.remember(
                item["key"],
                item["text"],
                kind=item["kind"],
                importance=item["importance"],
                at=datetime.fromisoformat(item["at"]),
                source=item["source"],
            )
        return memory


def is_active(note, now):
    ttl = KINDS[note.kind]
    return ttl is None or now < note.at + ttl


STOPWORDS = frozenset(
    re.findall(
        r"\w+",
        "a an and are as at be but by do does for from has have how i in is it its me my "
        "of on or our so that the their them they this to was we what when where which "
        "who why will with you your",
    )
)


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def words(text):
    """The lower-case words of a text, without stop words."""
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOPWORDS


def note_line(note):
    """One note as a line of the memory block."""
    return (
        f'<note key="{note.key}" kind="{note.kind}" date="{note.at.date().isoformat()}">'
        f"{html.escape(note.text, quote=False)}</note>"
    )


def render_notes(notes):
    """The memory block for the system prompt; empty when there are no notes."""
    if not notes:
        return ""
    return "<memory>\n" + "".join(note_line(n) + "\n" for n in notes) + "</memory>"


def score(note, query, now, half_life=timedelta(days=30)):
    """How useful a note is for a query: overlap, plus one for a preference, times importance, halved every half-life."""
    overlap = len(
        words(query)
        & words(note.key.replace(".", " ").replace("-", " ") + " " + note.text)
    )
    if note.kind == "preference":
        overlap += 1
    age = max(now - note.at, timedelta(0))
    return overlap * note.importance * 0.5 ** (age / half_life)


def ranked(memory, query, now):
    """The active notes with a score above zero, best first, ties by key."""
    scored = [(score(n, query, now), n) for n in memory.active(now)]
    return [n for s, n in sorted(scored, key=lambda p: (-p[0], p[1].key)) if s > 0]


def recall(memory, query, now, budget):
    """The best notes, in rank order, while their lines fit in the token budget; stops at the first that does not."""
    chosen = []
    used = 0
    for note in ranked(memory, query, now):
        cost = estimate_tokens(note_line(note))
        if used + cost > budget:
            break
        chosen.append(note)
        used += cost
    return chosen


EXTRACT_PROMPT = """You keep the long-term memory of a support assistant.
Read the conversation and the notes already kept, and reply with the changes to make.

<notes>
{notes}
</notes>

<conversation>
{transcript}
</conversation>

For each durable fact, preference or open task, reply with
<note key="short.dotted-key" kind="fact|preference|task" importance="1-5">one sentence</note>
reusing the key of a note that changed. Reply with <forget key="..."/> for a note that is no
longer true. Do not keep secrets, one-off details or anything already kept unchanged."""


@dataclass(frozen=True)
class Proposal:
    key: str
    text: str | None  # None to forget the note
    kind: str | None = None
    importance: int | None = None


def render_extract_prompt(turns, existing, *, max_chars):
    """The metaprompt: each turn cut to max_chars (with " [truncated]") and then escaped."""
    lines = []
    for role, text in turns:
        if len(text) > max_chars:
            text = text[:max_chars] + " [truncated]"
        lines.append(
            f'<turn role="{html.escape(role)}">{html.escape(text, quote=False)}</turn>'
        )
    return EXTRACT_PROMPT.format(
        notes=render_notes(existing) or "(none)", transcript="\n".join(lines)
    )


TAG = re.compile(r"<(note|forget)\b([^>]*?)(/?)>", re.DOTALL)
ATTR = re.compile(r'(\w+)="([^"]*)"')
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+?\d[\d ().-]{7,}\d")


def redact(text):
    return PHONE.sub("[phone]", EMAIL.sub("[email]", text))


def parse_notes(reply):
    """The proposals in a reply and the problems with the others, both in reply order."""
    proposals, problems = [], []
    position = 0
    number = 0
    for match in TAG.finditer(reply):
        if match.start() < position:
            continue
        number += 1
        name, raw, closed = match.groups()
        attrs = dict(ATTR.findall(raw))
        if name == "forget":
            position = match.end()
            key = attrs.get("key", "")
            if KEY.fullmatch(key):
                proposals.append(Proposal(key, None))
            else:
                problems.append(f"item {number}: bad key {key!r}")
            continue
        end = reply.find("</note>", match.end())
        if closed or end < 0:
            position = match.end()
            problems.append(f"item {number}: the note is not closed")
            continue
        position = end + len("</note>")
        text = redact(html.unescape(reply[match.end() : end]).strip())
        importance = attrs.get("importance", "")
        importance = int(importance) if importance.isdigit() else importance
        found = check(attrs.get("key", ""), text, attrs.get("kind", ""), importance)
        if found:
            problems.append(f"item {number}: " + "; ".join(found))
        else:
            proposals.append(Proposal(attrs["key"], text, attrs["kind"], importance))
    return proposals, problems


def apply(memory, proposals, *, at, source):
    """Applies proposals in order; one line per proposal saying what happened."""
    changes = []
    for p in proposals:
        current = memory.get(p.key, now=at)
        if p.text is None:
            changes.append(
                f"forgot {p.key}" if memory.forget(p.key) else f"missing {p.key}"
            )
        elif current is not None and (
            current.text,
            current.kind,
            current.importance,
        ) == (p.text, p.kind, p.importance):
            changes.append(f"unchanged {p.key}")
        else:
            memory.remember(
                p.key,
                p.text,
                kind=p.kind,
                importance=p.importance,
                at=at,
                source=source,
            )
            changes.append(f"{'updated' if current is not None else 'added'} {p.key}")
    return changes


@dataclass(frozen=True)
class Probe:
    """A question the assistant will be asked, and the notes it needs to answer it."""

    query: str
    needs: tuple[str, ...]


def missing(memory, probe, now, budget):
    """The needed keys that recall leaves out, in the probe's order."""
    kept = {n.key for n in recall(memory, probe.query, now, budget)}
    return [key for key in probe.needs if key not in kept]


def coverage(memory, probes, now, budget):
    """The share of probes whose needs are all recalled."""
    if not probes:
        raise ValueError("no probes")
    return sum(not missing(memory, p, now, budget) for p in probes) / len(probes)


def budget_for(memory, probe, now):
    """The smallest budget that recalls every needed note, or None when one never ranks."""
    used = 0
    pending = set(probe.needs)
    for note in ranked(memory, probe.query, now):
        if not pending:
            break
        used += estimate_tokens(note_line(note))
        pending.discard(note.key)
    return None if pending else used


def smallest_budget(memory, probes, now):
    """The smallest budget that covers every probe, or None when one of them cannot be covered."""
    budgets = [budget_for(memory, p, now) for p in probes]
    return None if None in budgets else max(budgets, default=0)


def report(memory, probes, now, budgets):
    """One line per budget: the budget, the coverage as a percentage, and the probes that fail."""
    lines = []
    for budget in budgets:
        failing = [p.query for p in probes if missing(memory, p, now, budget)]
        line = f"{budget:>6} tokens {coverage(memory, probes, now, budget):>6.1%}"
        lines.append(line + (" missing: " + " | ".join(failing) if failing else ""))
    return lines
