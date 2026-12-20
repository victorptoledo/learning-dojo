"""Answer questions over a long document: chunk, retrieve, extract, merge with citations, and judge. See README.md."""

import json
import math
import re

EXTRACT_INSTRUCTIONS = (
    "List the facts in the document above that help answer the question. "
    'Reply with JSON only: {"facts": [{"claim": "...", "quote": "..."}]}, '
    "where quote is copied word for word from the document. "
    'If nothing helps, reply {"facts": []}.'
)
SYNTH_INSTRUCTIONS = (
    "Answer the question using only the numbered facts. "
    "End every sentence with the numbers of the facts it uses, like [2] or [1][3]. "
    "If the facts do not answer the question, say so."
)


def estimate_tokens(text):
    return math.ceil(len(text) / 4)


def paragraphs(text):
    """(start, end) spans of the paragraphs: text between blank lines, without surrounding whitespace."""
    spans, pos = [], 0
    for m in re.finditer(r"\n[ \t]*\n\s*", text):
        spans.append((pos, m.start()))
        pos = m.end()
    spans.append((pos, len(text)))
    out = []
    for start, end in spans:
        segment = text[start:end]
        if segment.strip():
            lead = len(segment) - len(segment.lstrip())
            out.append((start + lead, start + len(segment.rstrip())))
    return out


def pieces(text, max_tokens):
    """Paragraph spans, with a paragraph longer than the budget cut at whitespace (or anywhere if it has none)."""
    limit = max_tokens * 4
    out = []
    for start, end in paragraphs(text):
        while end - start > limit:
            cut = text.rfind(" ", start + 1, start + limit + 1)
            cut = cut if cut > start else start + limit
            out.append((start, cut))
            start = cut
            while start < end and text[start].isspace():
                start += 1
        out.append((start, end))
    return out


def chunk(text, max_tokens=500, overlap=1):
    if max_tokens < 1 or overlap < 0:
        raise ValueError("max_tokens must be positive and overlap not negative")

    def fits(group):
        return estimate_tokens(text[group[0][0] : group[-1][1]]) <= max_tokens

    chunks, current = [], []
    for piece in pieces(text, max_tokens):
        if current and not fits([*current, piece]):
            chunks.append(current)
            current = current[len(current) - overlap :] if overlap else []
            while current and not fits([*current, piece]):
                current = current[1:]
        current.append(piece)
    if current:
        chunks.append(current)
    return [
        {
            "index": i,
            "start": group[0][0],
            "end": group[-1][1],
            "text": text[group[0][0] : group[-1][1]],
        }
        for i, group in enumerate(chunks)
    ]


STOPWORDS = frozenset(
    "a an and are as at be by do for how i in is it my of on or per the to what when with".split()
)


def terms(text):
    """Lower-case words without stop words: the units BM25 counts."""
    return [w for w in re.findall(r"\w+", text.casefold()) if w not in STOPWORDS]


def rank_chunks(parts, question, k1=1.5, b=0.75):
    """(index, score) of every chunk by BM25 against the question, best first, 4 decimals."""
    docs = [terms(part["text"]) for part in parts]
    if not docs:
        return []
    n = len(docs)
    average = sum(len(d) for d in docs) / n or 1
    ranked = []
    for part, words in zip(parts, docs, strict=True):
        score = 0.0
        for term in dict.fromkeys(terms(question)):
            df = sum(1 for d in docs if term in d)
            tf = words.count(term)
            if not tf:
                continue
            idf = math.log((n - df + 0.5) / (df + 0.5) + 1)
            score += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(words) / average))
        ranked.append((part["index"], round(score, 4)))
    return sorted(ranked, key=lambda pair: (-pair[1], pair[0]))


def select_chunks(parts, question, top=3):
    """The best `top` chunks with a score above 0, ordered for the model's attention."""
    by_index = {part["index"]: part for part in parts}
    best = [by_index[i] for i, score in rank_chunks(parts, question)[:top] if score > 0]
    return attention_order(best)


def attention_order(items):
    """Best first and second best last: the middle of a long prompt is read least."""
    return items[0::2] + items[1::2][::-1]


def extraction_prompt(part, question):
    return (
        f'<document index="{part["index"]}" start="{part["start"]}">\n{part["text"]}\n</document>\n\n'
        f"<question>\n{question}\n</question>\n\n{EXTRACT_INSTRUCTIONS}"
    )


def _balanced_objects(text):
    """Every top-level {...} span, skipping braces inside strings."""
    depth, start, in_string, escape = 0, None, False, False
    for i, ch in enumerate(text):
        if in_string:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
        elif ch == '"' and depth:
            in_string = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                yield text[start : i + 1]


def parse_json_reply(reply):
    """The first JSON object in a reply: inside a ```json fence first, else anywhere."""
    candidates = [
        m.group(1)
        for m in re.finditer(r"```(?:json)?[ \t]*\n(.*?)```", reply, re.DOTALL)
    ]
    candidates += list(_balanced_objects(reply))
    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise ValueError("no JSON object in the reply")


def validate_facts(obj, part):
    facts = obj.get("facts")
    if not isinstance(facts, list):
        raise ValueError("facts must be a list")  # noqa: TRY004 - a bad model reply is bad data
    kept, rejected = [], []
    for i, fact in enumerate(facts):
        ok = isinstance(fact, dict) and all(
            isinstance(fact.get(k), str) and fact[k].strip() for k in ("claim", "quote")
        )
        if not ok:
            rejected.append((i, "shape"))
        else:
            kept.append(
                {
                    "claim": fact["claim"].strip(),
                    "quote": fact["quote"].strip(),
                    "chunk": part["index"],
                }
            )
    return kept, rejected


def claim_key(claim):
    return " ".join(re.sub(r"[^\w\s]", "", claim.casefold()).split())


def merge_facts(fact_lists):
    merged, by_key = [], {}
    for facts in fact_lists:
        for fact in facts:
            key = claim_key(fact["claim"])
            if key in by_key:
                if fact["chunk"] not in by_key[key]["chunks"]:
                    by_key[key]["chunks"].append(fact["chunk"])
                continue
            entry = {
                "claim": fact["claim"],
                "quote": fact["quote"],
                "chunks": [fact["chunk"]],
            }
            by_key[key] = entry
            merged.append(entry)
    return merged


def synthesis_prompt(question, facts):
    lines = [
        f"[{n}] {fact['claim']} (chunks {', '.join(str(c) for c in fact['chunks'])})"
        for n, fact in enumerate(facts, 1)
    ]
    body = "\n".join(lines)
    return f"<facts>\n{body}\n</facts>\n\n<question>\n{question}\n</question>\n\n{SYNTH_INSTRUCTIONS}"


def check_citations(answer, n_facts):
    sentences = [
        s.strip() for s in re.split(r"(?<=[.!?])\s+", answer.strip()) if s.strip()
    ]
    cited, invalid, uncited = set(), set(), []
    for sentence in sentences:
        refs = [int(r) for r in re.findall(r"\[(\d+)\]", sentence)]
        if not refs:
            uncited.append(sentence)
        for ref in refs:
            (cited if 1 <= ref <= n_facts else invalid).add(ref)
    return {
        "cited": sorted(cited),
        "invalid": sorted(invalid),
        "uncited": uncited,
        "coverage": round(len(cited) / n_facts, 2) if n_facts else 0.0,
    }
