from dataset import Example, read

GOOD = '{"messages": [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]}'


def test_one_good_line_and_one_bad():
    examples, problems = read(GOOD + "\n{oops\n")
    assert examples == [Example(1, [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}])]
    assert problems == ["line 2: no JSON"]
