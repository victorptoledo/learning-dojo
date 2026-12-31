import asyncio
import re
from collections import Counter
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

PLACEHOLDER = re.compile(r"\{\{\s*([\w-]+)\s*\}\}")


@dataclass(frozen=True)
class Step:
    name: str
    template: str


def waits_for(step: Step) -> set[str]:
    return set(PLACEHOLDER.findall(step.template)) - {"input"}


def check(steps: list[Step]) -> list[str]:
    counts = Counter(step.name for step in steps)
    problems = [f"{name} is there twice" for name, count in counts.items() if count > 1]
    if "input" in counts:
        problems.append("input is no name for a step")
    needs: dict[str, set[str]] = {}
    for step in steps:
        needs.setdefault(step.name, set()).update(waits_for(step))
        problems += [f"{step.name} waits for {name}, which does not exist" for name in waits_for(step) - counts.keys()]
    while ready := {name for name, others in needs.items() if not others & needs.keys()}:
        needs = {name: others for name, others in needs.items() if name not in ready}
    if needs:
        problems.append(f"{', '.join(sorted(needs))} wait for each other")
    return sorted(set(problems))


async def run(steps: list[Step], text: str, ask: Callable[[str], Awaitable[str]], at_once: int = 5) -> dict[str, str]:
    if problems := check(steps):
        raise ValueError("; ".join(problems))
    free = asyncio.Semaphore(at_once)
    done = {step.name: asyncio.Event() for step in steps}
    answers = {"input": text}

    async def work(step: Step) -> None:
        for name in waits_for(step):
            await done[name].wait()
        prompt = PLACEHOLDER.sub(lambda match: answers[match[1]], step.template)
        async with free:
            answers[step.name] = await ask(prompt)
        done[step.name].set()

    try:
        async with asyncio.TaskGroup() as group:
            for step in steps:
                group.create_task(work(step))
    except BaseExceptionGroup as errors:
        raise errors.exceptions[0] from None
    return {step.name: answers[step.name] for step in steps}
