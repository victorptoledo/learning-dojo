"""An assistant you can afford to run: routing, a latency budget, untrusted output and alerts. See README.md."""

import asyncio
import math
import re
import sqlite3
import time
from dataclasses import dataclass
from typing import AsyncIterator, Awaitable, Callable

# Dollars per million tokens: (input, output).
PRICES = {"small": (1.0, 5.0), "large": (5.0, 25.0)}
LONG_REQUEST = 2000


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Outcome:
    text: str
    route: str
    escalated: bool
    cost: float


def cost(model, reply):
    price_in, price_out = PRICES[model]
    return round((reply.input_tokens * price_in + reply.output_tokens * price_out) / 1_000_000, 6)


def route(text, classifier):
    if len(text) > LONG_REQUEST or "```" in text:
        return "large"
    return "large" if classifier(text) >= 0.5 else "small"


def answer(text, models, classifier, validate):
    chosen = route(text, classifier)
    reply = models[chosen](text)
    spent = cost(chosen, reply)
    if chosen == "small" and not validate(reply.text):
        reply = models["large"](text)
        spent = round(spent + cost("large", reply), 6)
        return Outcome(reply.text, "small", True, spent)
    return Outcome(reply.text, chosen, False, spent)


def compare(texts, models, classifier, validate):
    outcomes = [answer(t, models, classifier, validate) for t in texts]
    all_large = round(sum(cost("large", models["large"](t)) for t in texts), 6)
    spent = round(sum(o.cost for o in outcomes), 6)
    return {
        "requests": len(texts),
        "small": sum(1 for o in outcomes if o.route == "small"),
        "escalated": sum(1 for o in outcomes if o.escalated),
        "valid": sum(1 for o in outcomes if validate(o.text)),
        "cost": spent,
        "all_large_cost": all_large,
        "saving": round(1 - spent / all_large, 3) if all_large else 0.0,
    }


RERANK_MIN = 0.2


class BudgetExceeded(Exception):
    pass


class FirstTokenTimeout(Exception):
    pass


@dataclass(frozen=True)
class Context:
    passages: list
    category: str
    notes: list


@dataclass(frozen=True)
class StreamResult:
    text: str
    ttft: float
    complete: bool


async def gather_context(question, retrieve, classify, rerank, budget):
    loop = asyncio.get_running_loop()
    deadline = loop.time() + budget
    notes = []
    retrieval = asyncio.ensure_future(retrieve(question))
    classification = asyncio.ensure_future(classify(question))
    done, _ = await asyncio.wait({retrieval, classification}, timeout=budget)
    if retrieval not in done:
        retrieval.cancel()
        classification.cancel()
        raise BudgetExceeded("retrieve")
    passages = retrieval.result()
    if classification in done and classification.exception() is None:
        category = classification.result()
    else:
        classification.cancel()
        category = "unknown"
        notes.append("classify skipped")
    remaining = deadline - loop.time()
    if remaining >= RERANK_MIN:
        try:
            passages = await asyncio.wait_for(rerank(question, passages), timeout=remaining)
        except TimeoutError:
            notes.append("rerank timed out")
    else:
        notes.append("rerank skipped")
    return Context(passages, category, notes)


async def stream_answer(chunks: AsyncIterator[str], first_token_timeout, total_timeout):
    loop = asyncio.get_running_loop()
    start = loop.time()
    iterator = aiter(chunks)
    try:
        first = await asyncio.wait_for(anext(iterator), timeout=first_token_timeout)
    except StopAsyncIteration:
        return StreamResult("", round(loop.time() - start, 3), True)
    except TimeoutError:
        raise FirstTokenTimeout(f"no token in {first_token_timeout}s") from None
    ttft = round(loop.time() - start, 3)
    parts = [first]
    while True:
        remaining = start + total_timeout - loop.time()
        if remaining <= 0:
            return StreamResult("".join(parts), ttft, False)
        try:
            parts.append(await asyncio.wait_for(anext(iterator), timeout=remaining))
        except StopAsyncIteration:
            return StreamResult("".join(parts), ttft, True)
        except TimeoutError:
            return StreamResult("".join(parts), ttft, False)


async def limited(calls: list[Callable[[], Awaitable]], max_concurrency):
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    gate = asyncio.Semaphore(max_concurrency)

    async def one(call):
        async with gate:
            return await call()

    return await asyncio.gather(*(one(c) for c in calls), return_exceptions=True)


MAX_ROWS = 100
FORBIDDEN = {"insert", "update", "delete", "drop", "alter", "create", "attach", "detach", "pragma",
             "replace", "vacuum", "reindex", "truncate", "grant"}


class UnsafeSQL(Exception):
    pass


class QueryTimeout(Exception):
    pass


def _strip_literals(sql):
    out, i = [], 0
    while i < len(sql):
        if sql[i] == "'":
            j = i + 1
            while True:
                if j >= len(sql):
                    raise UnsafeSQL("unterminated string")
                if sql[j] == "'":
                    if j + 1 < len(sql) and sql[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            out.append("''")
            i = j + 1
        else:
            out.append(sql[i])
            i += 1
    return "".join(out)


def check_sql(sql, allowed_tables):
    code = _strip_literals(sql.strip())
    if "--" in code or "/*" in code:
        raise UnsafeSQL("comments are not allowed")
    code = code.rstrip()
    if code.endswith(";"):
        code = code[:-1].rstrip()
        sql = sql.strip()[:-1].rstrip()
    else:
        sql = sql.strip()
    if ";" in code:
        raise UnsafeSQL("one statement only")
    words = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", code)
    lowered = [w.lower() for w in words]
    if not lowered or lowered[0] not in {"select", "with"}:
        raise UnsafeSQL("only SELECT is allowed")
    for word in lowered:
        if word in FORBIDDEN:
            raise UnsafeSQL(f"{word.upper()} is not allowed")
    ctes = {m.lower() for m in re.findall(r"(?:\bwith|,)\s+(?:recursive\s+)?([A-Za-z_][A-Za-z0-9_]*)\s+as\s*\(", code, re.I)}
    allowed = {t.lower() for t in allowed_tables} | ctes
    for table in re.findall(r"\b(?:from|join)\s+([A-Za-z_][A-Za-z0-9_.]*)", code, re.I):
        if table.lower() not in allowed:
            raise UnsafeSQL(f"table {table} is not allowed")
    limit = re.search(r"\blimit\s+(\d+)\s*$", code, re.I)
    if limit is None:
        return f"{sql} LIMIT {MAX_ROWS}"
    if int(limit.group(1)) > MAX_ROWS:
        tail = re.search(r"\d+\s*$", sql)
        return sql[: tail.start()] + str(MAX_ROWS)
    return sql


def run_readonly(path, sql, timeout):
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    deadline = time.monotonic() + timeout
    conn.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 1000)
    try:
        return conn.execute(sql).fetchall()
    except sqlite3.OperationalError as e:
        if "interrupted" in str(e):
            raise QueryTimeout(f"query ran over {timeout}s") from None
        raise
    finally:
        conn.close()


def html_table(headers, rows):
    from html import escape

    head = "".join(f"<th>{escape(str(h))}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>" for row in rows)
    return f"<table><tr>{head}</tr>{body}</table>"


ERROR_STATUSES = {"429", "5xx", "timeout"}
MIN_SAMPLE = 20


def percentile(values, p):
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(records):
    routes = {}
    for r in records:
        routes.setdefault(r["route"], []).append(r)
    summary = {}
    for name in sorted(routes):
        rs = routes[name]
        n = len(rs)
        rated = [r["feedback"] for r in rs if r.get("feedback") is not None]
        summary[name] = {
            "requests": n,
            "error_rate": round(sum(1 for r in rs if r["status"] in ERROR_STATUSES) / n, 3),
            "refusal_rate": round(sum(1 for r in rs if r["status"] == "refused") / n, 3),
            "p50_ms": percentile([r["latency_ms"] for r in rs], 50),
            "p95_ms": percentile([r["latency_ms"] for r in rs], 95),
            "fallback_rate": round(sum(1 for r in rs if r.get("fallback")) / n, 3),
            "cache_hit_rate": round(sum(1 for r in rs if r.get("cached")) / n, 3),
            "cost": round(sum(r["cost"] for r in rs), 6),
            "thumbs_down_rate": round(sum(1 for f in rated if f < 0) / len(rated), 3) if rated else None,
        }
    return summary


def tenant_costs(records):
    costs = {}
    for r in records:
        costs[r["tenant"]] = round(costs.get(r["tenant"], 0) + r["cost"], 6)
    return dict(sorted(costs.items()))


def alerts(current, baseline):
    now, before = summarize(current), summarize(baseline)
    found = []
    for name, s in now.items():
        if s["requests"] < MIN_SAMPLE:
            continue
        if s["error_rate"] > 0.05:
            found.append(f"{name}: error rate {s['error_rate']:.1%} > 5.0%")
        old = before.get(name)
        if old is None:
            continue
        if s["p95_ms"] > 1.5 * old["p95_ms"]:
            found.append(f"{name}: p95 latency {s['p95_ms']} ms > 1.5 x {old['p95_ms']} ms")
        if s["thumbs_down_rate"] is not None and old["thumbs_down_rate"] is not None \
                and s["thumbs_down_rate"] - old["thumbs_down_rate"] >= 0.10:
            found.append(f"{name}: thumbs down {s['thumbs_down_rate']:.1%}, was {old['thumbs_down_rate']:.1%}")
    old_costs = tenant_costs(baseline)
    for tenant, spent in tenant_costs(current).items():
        usual = old_costs.get(tenant)
        if usual and spent > 10 * usual:
            found.append(f"tenant {tenant}: cost {spent:.2f} > 10 x {usual:.2f}")
    return found
