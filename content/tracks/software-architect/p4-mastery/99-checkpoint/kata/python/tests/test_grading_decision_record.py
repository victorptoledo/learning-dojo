import re
from pathlib import Path

ADRS = Path(__file__).parent.parent / "docs" / "adr"
SECTIONS = ["Status", "Context", "Decision", "Consequences"]


def test_the_migration_is_recorded_as_a_decision():
    records = sorted(p for p in ADRS.glob("*.md") if re.fullmatch(r"\d{4}-[a-z0-9-]+\.md", p.name))
    assert records, "add a record such as docs/adr/0001-strangle-the-pricing-engine.md"
    text = records[0].read_text()
    assert re.search(r"^# \S", text, re.MULTILINE), "the record needs a title line: '# ...'"
    _, *parts = re.split(r"^## +", text, flags=re.MULTILINE)
    sections = {
        title.strip(): body.strip() for title, _, body in (p.partition("\n") for p in parts)
    }
    found = [title for title in sections if title in SECTIONS]
    assert found == SECTIONS, "the record needs these sections, in this order"
    status = sections["Status"]
    assert status.startswith(("Accepted", "Proposed")), "the status is Accepted or Proposed"
    for title in SECTIONS[1:]:
        words = len(sections[title].split())
        assert words >= 15, f"the section {title} says too little ({words} words)"
    assert re.search("shadow|parallel run", text, re.IGNORECASE), (
        "say how the new pricing is checked"
    )
