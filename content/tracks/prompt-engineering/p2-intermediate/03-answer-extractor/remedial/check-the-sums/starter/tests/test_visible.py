from sums import find_sums, first_mistake


def test_seventeen_times_six():
    text = "There are 17 boxes.\nEach has 6 cups: 17 * 6 = 112 cups.\nWe add 5: 112 + 5 = 117."
    assert [sum.text for sum in find_sums(text)] == ["17 * 6 = 112", "112 + 5 = 117"]
    mistake = first_mistake(text)
    assert mistake is not None
    assert (mistake.claimed, mistake.correct) == ("112", 102)
