import asyncio

from graph import Step, run


def test_a_title_and_a_text():
    async def ask(prompt):
        return prompt.upper()

    steps = [Step("page", "{{title}}: {{ summary }}"), Step("title", "t {{input}}"), Step("summary", "s {{input}}")]
    assert asyncio.run(run(steps, "x", ask)) == {"page": "T X: S X", "title": "T X", "summary": "S X"}
