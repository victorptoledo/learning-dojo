from cache import Block, shared_tokens


def test_the_instructions_are_the_same():
    rules = Block("You are a librarian.", 2000)
    assert shared_tokens([rules, Block("Hi", 5)], [rules, Block("Hello", 5)]) == 2000
