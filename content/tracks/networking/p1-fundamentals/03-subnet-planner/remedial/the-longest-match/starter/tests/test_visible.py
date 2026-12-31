from table import Table


def test_the_most_precise_one_wins():
    table = Table()
    table.add("0.0.0.0/0", "internet")
    table.add("10.0.0.0/8", "office")
    table.add("10.1.0.0/16", "lab")
    assert table.lookup("10.1.2.3") == "lab"
    assert table.lookup("10.2.2.3") == "office"
    assert table.lookup("8.8.8.8") == "internet"
    assert table.why("10.2.2.3") == ["10.0.0.0/8 via office", "0.0.0.0/0 via internet"]
