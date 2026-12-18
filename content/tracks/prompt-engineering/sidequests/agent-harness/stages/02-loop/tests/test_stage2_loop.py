"""Stage 2 contract: the agent loop, with its stopping rules."""

from harness import Tool, run_agent

TOOLS = [
    Tool(
        "add",
        "Add two numbers.",
        {
            "type": "object",
            "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
            "required": ["a", "b"],
        },
        lambda a, b: str(a + b),
    ),
    Tool(
        "echo",
        "Echo text.",
        {"type": "object", "properties": {"text": {"type": "string"}}},
        lambda text="": text,
    ),
]


def text(t):
    return {"type": "text", "text": t}


def use(id_, name, **kw):
    return {"type": "tool_use", "id": id_, "name": name, "input": kw}


def scripted(*turns, usage=(100, 20)):
    requests = []

    def model(request):
        requests.append(request)
        content = turns[min(len(requests), len(turns)) - 1]
        return {
            "content": content,
            "usage": {"input_tokens": usage[0], "output_tokens": usage[1]},
        }

    model.requests = requests
    return model


def test_a_direct_answer_is_one_step():
    model = scripted([text("Hello!")])
    result = run_agent(model, "Be brief.", "Hi", TOOLS)
    assert (result["text"], result["stop"], result["steps"]) == (
        "Hello!",
        "end_turn",
        1,
    )
    assert model.requests[0]["system"] == "Be brief."
    assert [t["name"] for t in model.requests[0]["tools"]] == ["add", "echo"]
    assert result["messages"] == [
        {"role": "user", "content": [{"type": "text", "text": "Hi"}]},
        {"role": "assistant", "content": [text("Hello!")]},
    ]
    assert result["usage"] == {"input_tokens": 100, "output_tokens": 20}


def test_tool_results_come_back_in_one_user_turn():
    model = scripted(
        [text("Let me add."), use("t1", "add", a=2, b=3), use("t2", "add", a=1)],
        [text("2 + 3 = "), text("5.")],
    )
    result = run_agent(model, "", "What is 2 + 3?", TOOLS)
    assert result["text"] == "2 + 3 = 5."
    assert result["steps"] == 2
    tool_turn = result["messages"][2]
    assert tool_turn["role"] == "user"
    assert [
        (b["tool_use_id"], b["content"], b["is_error"]) for b in tool_turn["content"]
    ] == [
        ("t1", "5", False),
        ("t2", "invalid input: $.b: required", True),
    ]
    assert len(model.requests[1]["messages"]) == 3
    assert result["usage"] == {"input_tokens": 200, "output_tokens": 40}


def test_max_steps():
    model = scripted(
        [use("t", "echo", text="again")], [use("t", "echo", text="and again")]
    )
    result = run_agent(model, "", "go", TOOLS, max_steps=2)
    assert (result["stop"], result["steps"], result["text"]) == ("max_steps", 2, "")
    assert result["messages"][-1]["role"] == "user"


def test_a_token_budget():
    model = scripted(
        [use("t", "echo", text="a")],
        [use("t", "echo", text="b")],
        [text("done")],
        usage=(300, 50),
    )
    result = run_agent(model, "", "go", TOOLS, budget=500)
    assert (result["stop"], result["steps"]) == ("budget", 2)


def test_the_same_call_three_times_is_a_loop():
    model = scripted([use("t", "echo", text="same")])
    result = run_agent(model, "", "go", TOOLS, max_steps=10)
    assert (result["stop"], result["steps"]) == ("loop", 3)
    varied = scripted(
        [use("t", "echo", text="1")],
        [use("t", "echo", text="2")],
        [use("t", "echo", text="1")],
        [text("ok")],
    )
    assert run_agent(varied, "", "go", TOOLS)["stop"] == "end_turn"
