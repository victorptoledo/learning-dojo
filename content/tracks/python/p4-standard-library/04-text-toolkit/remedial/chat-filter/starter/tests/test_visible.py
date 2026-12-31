from chat import plain


def test_accents_and_case_do_not_matter():
    assert plain("JOSÉ") == plain("jose") == "jose"
