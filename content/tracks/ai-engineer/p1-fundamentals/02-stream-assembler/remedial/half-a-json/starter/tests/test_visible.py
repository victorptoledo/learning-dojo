from partial import read


def test_the_soup_is_not_ready():
    text = '{"title": "Tomato soup", "steps": ["Cut the onions", "Fry th'
    assert read(text) == {"title": "Tomato soup", "steps": ["Cut the onions", "Fry th"]}
