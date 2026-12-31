import pytest

from votes import results, vote


def test_the_second_vote_changes_nothing(client):
    vote(client, "lunch", "ana", "pizza")
    assert vote(client, "lunch", "ana", "pizza") is False
    assert vote(client, "lunch", "ana", "soup") is False
    assert results(client, "lunch") == {"pizza": 1}


def test_polls_are_separate(client):
    vote(client, "lunch", "ana", "pizza")
    assert vote(client, "dinner", "ana", "pizza") is True
    assert results(client, "dinner") == {"pizza": 1}


def test_an_empty_poll_has_no_results(client):
    assert results(client, "nobody") == {}


def test_the_items_have_the_agreed_keys(client):
    vote(client, "lunch", "ana", "pizza")
    items = client.scan(TableName="Votes")["Items"]
    assert sorted((i["pk"]["S"], i["sk"]["S"]) for i in items) == [
        ("POLL#lunch", "COUNT#pizza"), ("POLL#lunch", "VOTER#ana")]


@pytest.fixture
def calls(client):
    seen = []
    client.meta.events.register(
        "before-call.dynamodb", lambda model, **_: seen.append(model.name))
    return seen


def test_vote_does_not_read_first(client, calls):
    vote(client, "lunch", "ana", "pizza")
    vote(client, "lunch", "ana", "pizza")
    assert not {"GetItem", "Query", "Scan"} & set(calls)


def test_results_reads_only_the_counts(client):
    for n in range(5):
        vote(client, "lunch", f"voter-{n}", "pizza")
    scanned = []
    client.meta.events.register(
        "after-call.dynamodb.Query", lambda parsed, **_: scanned.append(parsed["ScannedCount"]))
    results(client, "lunch")
    assert scanned == [1], "query with begins_with(sk, ...) so that the votes are not read"
