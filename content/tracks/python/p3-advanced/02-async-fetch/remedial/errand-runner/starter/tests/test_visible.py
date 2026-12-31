import asyncio

from errands import run_limited


async def tea():
    return "tea"


def test_runs_every_errand():
    assert asyncio.run(run_limited([tea, tea], limit=1)) == ["tea", "tea"]
