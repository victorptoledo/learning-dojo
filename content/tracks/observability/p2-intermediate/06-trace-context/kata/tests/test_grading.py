import asyncio
from itertools import count

import pytest
from tracer import Context, Tracer, current, extract, inject, parse

TRACE, SPAN = "4bf92f3577b34da6a3ce929d0e0e4736", "00f067aa0ba902b7"


class Lab:
    def __init__(self):
        ids, ticks = count(1), count(0)
        self.done = []
        self.tracer = Tracer(
            lambda: next(ticks), lambda size: f"{next(ids):0{size * 2}x}", self.done.append
        )


@pytest.fixture
def lab():
    return Lab()


@pytest.mark.parametrize(
    "header",
    [
        "",
        "garbage",
        f"00-{TRACE}-{SPAN}",
        f"00-{TRACE.upper()}-{SPAN}-01",
        f"00-{TRACE[:-1]}-{SPAN}-01",
        f"00-{'0' * 32}-{SPAN}-01",
        f"00-{TRACE}-{'0' * 16}-01",
        f"ff-{TRACE}-{SPAN}-01",
        f"00-{TRACE}-{SPAN}-01-extra",
        f"00-{TRACE}-{SPAN}-01\n",
    ],
)
def test_parse_refuses_invalid_headers(header):
    assert parse(header) is None


def test_parse_reads_only_the_sampled_bit():
    sampled = [parse(f"00-{TRACE}-{SPAN}-{flags}").sampled for flags in ("00", "01", "02", "03")]
    assert sampled == [False, True, False, True]


def test_parse_accepts_a_future_version_with_more_parts():
    assert parse(f"01-{TRACE}-{SPAN}-01-what-ever") == Context(TRACE, SPAN, True)


def test_extract_ignores_the_case_of_the_header():
    headers = {"Host": "x", "TraceParent": f"00-{TRACE}-{SPAN}-01"}
    assert extract(headers) == Context(TRACE, SPAN, True)


def test_extract_survives_missing_and_broken_headers():
    assert extract({}) is None
    assert extract({"traceparent": "oops"}) is None


def test_inject_writes_the_span_and_its_decision(lab):
    headers = {"a": "b"}
    with lab.tracer.span("call", parent=Context(TRACE, SPAN, False)) as span:
        inject(span, headers)
    assert headers == {"a": "b", "traceparent": f"00-{TRACE}-{span.span_id}-00"}


def test_spans_nest_and_end_from_the_inside_out(lab):
    with lab.tracer.span("outer", "SERVER") as outer:
        with lab.tracer.span("first") as first:
            assert current() is first
        with lab.tracer.span("second") as second:
            pass
        assert current() is outer
    assert current() is None
    assert [span.name for span in lab.done] == ["first", "second", "outer"]
    assert outer.parent_id is None
    assert first.parent_id == second.parent_id == outer.span_id
    assert {span.trace_id for span in lab.done} == {outer.trace_id}
    assert (outer.start, first.start, first.end, second.start, second.end, outer.end) == (
        0,
        1,
        2,
        3,
        4,
        5,
    )


def test_two_roots_have_different_traces(lab):
    with lab.tracer.span("a"):
        pass
    with lab.tracer.span("b"):
        pass
    assert lab.done[0].trace_id != lab.done[1].trace_id


def test_a_given_parent_wins_over_the_current_span(lab):
    with lab.tracer.span("worker"):
        with lab.tracer.span("message", "CONSUMER", parent=Context(TRACE, SPAN, True)) as span:
            pass
    assert (span.trace_id, span.parent_id, span.kind) == (TRACE, SPAN, "CONSUMER")


def test_attributes_and_links_are_kept(lab):
    links = (Context(TRACE, SPAN, True), Context(TRACE, "1" * 16, True))
    with lab.tracer.span("batch", links=links, size=2) as span:
        span.attributes["done"] = True
    assert span.attributes == {"size": 2, "done": True}
    assert span.links == list(links)


def test_an_unsampled_trace_is_not_exported_but_still_nests(lab):
    with lab.tracer.span("in", parent=Context(TRACE, SPAN, False)) as span:
        with lab.tracer.span("below") as below:
            assert below.parent_id == span.span_id
            assert below.sampled is False
    assert lab.done == []


def test_an_exception_is_recorded_and_the_stack_unwinds(lab):
    problem = ValueError("no funds")
    with pytest.raises(ValueError) as caught:
        with lab.tracer.span("outer"):
            with lab.tracer.span("charge"):
                raise problem
    assert caught.value is problem
    assert current() is None
    for span in lab.done:
        assert span.status == "ERROR"
        assert span.events == [("exception", {"type": "ValueError", "message": "no funds"})]
        assert span.end is not None


def test_a_status_set_by_the_code_is_kept(lab):
    with lab.tracer.span("a") as span:
        span.status = "OK"
    assert lab.done[0].status == "OK"


def test_concurrent_tasks_do_not_mix_their_spans(lab):
    async def request(name):
        with lab.tracer.span(name) as root:
            await asyncio.sleep(0)
            with lab.tracer.span(f"{name}-child") as child:
                await asyncio.sleep(0)
                assert current() is child
            assert current() is root
            assert child.trace_id == root.trace_id

    async def main():
        await asyncio.gather(*(request(name) for name in "abc"))

    asyncio.run(main())
    assert len({span.trace_id for span in lab.done}) == 3
