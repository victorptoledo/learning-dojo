from datetime import date

from volume import check


def test_only_a_part_of_monday():
    counts = {date(2031, 5, 5): 1000, date(2031, 5, 12): 1010, date(2031, 5, 19): 990, date(2031, 5, 26): 400}
    finding = check(counts, date(2031, 5, 26))
    assert finding.status == "low"
    assert finding.text == "400 rows, expected 850 to 1150"
