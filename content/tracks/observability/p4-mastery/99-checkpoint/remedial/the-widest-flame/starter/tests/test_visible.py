from flame import Cost, functions, hottest, read

TEXT = """
main;handle;to_json 40
main;handle;query;parse 5
main;idle 35
main;handle 20
"""


def test_the_wide_place():
    profile = read(TEXT)
    assert functions(profile)["handle"] == Cost(0.2, 0.65)
    assert hottest(profile) == ["main", "handle", "to_json"]
