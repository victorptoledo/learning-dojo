from cors import Policy, answer_headers

POLICY = Policy(frozenset({"https://shop.example"}))


def test_one_friend_and_one_stranger():
    assert answer_headers("GET", {"Origin": "https://shop.example"}, POLICY) == {
        "Vary": "Origin",
        "Access-Control-Allow-Origin": "https://shop.example",
    }
    assert answer_headers("GET", {"Origin": "https://evil.example"}, POLICY) == {"Vary": "Origin"}
