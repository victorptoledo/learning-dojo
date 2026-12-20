from report import options


def test_later_layers_win():
    assert options({"currency": "BRL"}, {"decimals": 0})["currency"] == "BRL"
