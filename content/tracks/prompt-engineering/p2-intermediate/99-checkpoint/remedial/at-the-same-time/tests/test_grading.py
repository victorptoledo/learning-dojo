import asyncio

import pytest
from graph import Step, check, run, waits_for


class Model:
    """Answers with the prompt itself. 'sleep' in seconds of its own clock comes from a dictionary."""

    def __init__(self, seconds=None):
        self.seconds = seconds or {}
        self.log = []
        self.running = 0
        self.most = 0

    async def __call__(self, prompt):
        self.log.append(f"+{prompt}")
        self.running += 1
        self.most = max(self.most, self.running)
        try:
            await asyncio.sleep(self.seconds.get(prompt, 0) / 50)
            if "bad" in prompt:
                raise KeyError(prompt)
            self.log.append(f"-{prompt}")
            return prompt
        except asyncio.CancelledError:
            await asyncio.sleep(0)
            self.log.append(f"x{prompt}")
            raise
        finally:
            self.running -= 1


def test_what_a_step_needs():
    assert waits_for(Step("a", "{{input}} {{ b }} {{c-1}} {{b}} {d} {{}}")) == {"b", "c-1"}
    assert waits_for(Step("a", "nothing")) == set()


def test_problems():
    steps = [Step("a", "{{b}}"), Step("b", "{{c}}"), Step("c", "{{b}}"), Step("d", ""), Step("d", "{{x}}"), Step("input", ""), Step("e", "{{x}} {{d}}")]
    assert check(steps) == [
        "a, b, c wait for each other",
        "d is there twice",
        "d waits for x, which does not exist",
        "e waits for x, which does not exist",
        "input is no name for a step",
    ]
    assert check([Step("a", "{{a}}")]) == ["a wait for each other"]
    assert check([Step("a", "{{b}} {{input}}"), Step("b", "")]) == []


def test_nothing_is_asked_when_something_is_wrong():
    model = Model()
    with pytest.raises(ValueError):
        asyncio.run(run([Step("ok", "1"), Step("a", "{{x}}")], "", model))
    assert model.log == []


def test_as_soon_as_possible():
    model = Model({"slow": 10, "fast": 1, "fast!": 1})
    steps = [Step("s", "slow"), Step("f", "fast"), Step("g", "{{f}}!"), Step("end", "{{g}} {{s}}")]
    answers = asyncio.run(run(steps, "", model))
    assert answers["end"] == "fast! slow"
    assert model.log.index("-fast!") < model.log.index("-slow")
    assert model.log[:2] == ["+slow", "+fast"]


def test_not_too_many():
    steps = [Step(f"s{i}", f"{i}") for i in range(10)]
    model = Model({str(i): 1 for i in range(10)})
    asyncio.run(run(steps, "", model, at_once=3))
    assert model.most == 3
    model = Model({str(i): 1 for i in range(10)})
    asyncio.run(run(steps, "", model))
    assert model.most == 5


def test_waiting_steps_take_no_place():
    model = Model()
    steps = [Step("c", "{{b}}c"), Step("b", "{{a}}b"), Step("a", "a")]
    assert asyncio.run(run(steps, "", model, at_once=1)) == {"c": "abc", "b": "ab", "a": "a"}


def test_an_answer_is_no_template():
    async def ask(prompt):
        return prompt

    steps = [Step("a", "{{input}}"), Step("b", "<{{a}}> <{{input}}>")]
    assert asyncio.run(run(steps, "{{a}} \\1", ask))["b"] == "<{{a}} \\1> <{{a}} \\1>"


def test_a_failure_stops_the_others():
    model = Model({"slow": 500, "bad": 1})
    steps = [Step("s", "slow"), Step("b", "bad"), Step("n", "{{b}} next")]
    with pytest.raises(KeyError, match="bad"):
        asyncio.run(run(steps, "", model))
    assert model.log == ["+slow", "+bad", "xslow"]


def test_no_steps():
    assert asyncio.run(run([], "x", Model())) == {}
