from lint import Finding, lint


def test_a_vague_prompt():
    assert lint("Write a good summary.\nNever use lists.") == [Finding(1, "vague", "good"), Finding(2, "only-no", "Never")]
