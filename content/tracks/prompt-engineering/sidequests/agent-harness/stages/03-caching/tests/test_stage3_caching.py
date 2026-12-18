"""Stage 3 contract: lay prompts out so the cache works, and find what breaks it."""

import json

import pytest

from harness import (
    Tool,
    blocks,
    cache_busters,
    cost,
    estimate_tokens,
    simulate_cache,
    tool_definitions,
)

SYSTEM = "You are a travel assistant. " * 20
TOOLS = tool_definitions(
    [
        Tool(
            "weather",
            "Weather for a city.",
            {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
            None,
        )
    ]
)
M1 = {"role": "user", "content": [{"type": "text", "text": "Weather in Lisbon?"}]}
M2 = {
    "role": "assistant",
    "content": [
        {"type": "tool_use", "id": "t1", "name": "weather", "input": {"city": "Lisbon"}}
    ],
}
M3 = {
    "role": "user",
    "content": [
        {
            "type": "tool_result",
            "tool_use_id": "t1",
            "content": "sunny",
            "is_error": False,
        }
    ],
}
R1 = {"system": SYSTEM, "tools": TOOLS, "messages": [M1]}
R2 = {"system": SYSTEM, "tools": TOOLS, "messages": [M1, M2, M3]}
R3 = {
    "system": "Now: 2026-03-10 14:02. " + SYSTEM,
    "tools": TOOLS,
    "messages": [M1, M2, M3],
}


def test_cache_busters():
    text = "Today is 2026-03-10 14:02. Session id: abc-123. Trace 9f8b2c1e-1d2a-4b3c-8d9e-0a1b2c3d4e5f."
    assert cache_busters(text) == [
        ("timestamp", "2026-03-10 14:02"),
        ("request id", "Session id: abc-123"),
        ("uuid", "9f8b2c1e-1d2a-4b3c-8d9e-0a1b2c3d4e5f"),
    ]
    assert cache_busters("Dates look like 2026-03-10; nothing else here.") == []


def test_blocks_follow_the_api_order():
    parts = blocks(R2)
    assert parts[0] == json.dumps(TOOLS[0], sort_keys=True)
    assert parts[1] == json.dumps(SYSTEM)
    assert parts[2:] == [json.dumps(m, sort_keys=True) for m in (M1, M2, M3)]
    assert [estimate_tokens(p) for p in parts] == [40, 141, 20, 29, 29]


def test_a_growing_conversation_reads_its_own_prefix():
    assert simulate_cache([R1, R2, R2, R3], min_tokens=100) == [
        {"read": 0, "write": 181, "uncached": 20},
        {"read": 181, "write": 49, "uncached": 29},
        {"read": 230, "write": 0, "uncached": 29},
        {"read": 0, "write": 236, "uncached": 29},
    ]


def test_short_prefixes_are_not_cached():
    assert simulate_cache([R1, R2], min_tokens=1024) == [
        {"read": 0, "write": 0, "uncached": 201},
        {"read": 0, "write": 0, "uncached": 259},
    ]


def test_cost():
    assert cost(simulate_cache([R1, R2, R2, R3], min_tokens=100), 3.0) == pytest.approx(
        0.002192
    )
    assert cost([{"read": 1_000_000, "write": 0, "uncached": 0}], 3.0) == pytest.approx(
        0.3
    )
