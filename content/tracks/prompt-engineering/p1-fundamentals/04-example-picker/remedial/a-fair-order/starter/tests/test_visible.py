from order import Example, fair_order, problems


def test_three_times_spam_at_the_end():
    examples = [Example("Hi mum", "ham"), Example("Lunch?", "ham"), Example("Win!", "spam"), Example("Free!", "spam"), Example("Click!", "spam")]
    assert problems(examples) == ["spam has 3 of 5 examples", "the last 3 examples are spam"]
    assert [example.output for example in fair_order(examples)] == ["spam", "ham", "spam", "ham", "spam"]
