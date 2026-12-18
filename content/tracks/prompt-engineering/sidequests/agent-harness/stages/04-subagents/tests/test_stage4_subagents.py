"""Stage 4 contract: sub-agents get complete briefs and return short summaries."""

from harness import brief, delegate, estimate_tokens, summarize


def test_brief():
    assert brief(
        "Compare hotel prices in Porto for 12-14 May.",
        ["Two adults", "Budget 150 euros a night"],
        ["Only hotels with free cancellation"],
        "A table of at most 5 hotels: name, price, rating.",
    ) == (
        "<task>\nCompare hotel prices in Porto for 12-14 May.\n</task>\n\n"
        "<context>\n- Two adults\n- Budget 150 euros a night\n</context>\n\n"
        "<constraints>\n- Only hotels with free cancellation\n</constraints>\n\n"
        "<output>\nA table of at most 5 hotels: name, price, rating.\n</output>"
    )
    assert "<constraints>" not in brief("t", ["c"], [], "o")


def test_summarize():
    assert summarize("short", 10) == "short"
    long = "word " * 100
    cut = summarize(long, 10)
    assert cut.endswith("…") and len(cut) <= 40 and estimate_tokens(cut) <= 10


def test_delegate_keeps_the_orchestrator_context_small():
    def run_sub(task):
        return {
            "text": f"Findings for {task}: " + "detail " * 400,
            "usage": {"input_tokens": 5000, "output_tokens": 800},
        }

    out = delegate(run_sub, ["flights", "hotels", "trains"], summary_tokens=50)
    assert [r["task"] for r in out["results"]] == ["flights", "hotels", "trains"]
    assert out["results"][0]["summary"].startswith("Findings for flights: detail")
    assert all(r["tokens"] == 5800 for r in out["results"])
    assert out["total_tokens"] == 17400
    assert out["context_tokens"] <= 150
    assert out["context_tokens"] == sum(
        estimate_tokens(r["summary"]) for r in out["results"]
    )
