from settings import merge


def test_later_layers_win():
    assert merge({"timeout": 30}, {"timeout": 5})["timeout"] == 5
