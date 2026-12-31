from votes import results, vote


def test_counts_the_votes(client):
    assert vote(client, "lunch", "ana", "pizza") is True
    assert vote(client, "lunch", "ben", "soup") is True
    assert vote(client, "lunch", "eva", "pizza") is True
    assert results(client, "lunch") == {"pizza": 2, "soup": 1}
