from ablation import effects, shorten


def score(lines):
    return 0.5 + 0.4 * ("Answer in JSON." in lines)


def test_one_line_does_all_the_work():
    prompt = ["You are a helpful assistant.", "Answer in JSON.", "Think hard!"]
    assert [round(effect.effect, 6) for effect in effects(prompt, score)] == [0.4, 0, 0]
    result = shorten(prompt, score)
    assert result.lines == ["Answer in JSON."]
    assert result.removed == ["You are a helpful assistant.", "Think hard!"]
