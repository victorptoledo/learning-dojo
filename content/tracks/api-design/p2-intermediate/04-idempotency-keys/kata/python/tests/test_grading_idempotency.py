import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from api import create_app
from fastapi.testclient import TestClient
from idempotency import Idempotency
from payments import Gateway, KeyReused, Reply, RequestInProgress, Ticker

REPLAYED = "Idempotent-Replayed"


class Shop:
    def __init__(self):
        self.gateway = Gateway()
        self.ticker = Ticker()
        app = create_app(self.gateway, self.ticker)
        self.client = TestClient(app, raise_server_exceptions=False)

    def call(self, path, body, key="key-1", client="shop-1"):
        headers = {"X-Api-Key": client, "Content-Type": "application/json"}
        if key is not None:
            headers["Idempotency-Key"] = key
        content = body if isinstance(body, str) else json.dumps(body)
        return self.client.post(path, content=content, headers=headers)

    def pay(self, cents=1000, **options):
        return self.call("/payments", {"account": "acct-1", "amountCents": cents}, **options)


@pytest.fixture
def shop() -> Shop:
    return Shop()


def problem(response, status, kind):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["type"] == f"https://api.dojo.example/problems/{kind}"
    return response


def test_a_retry_with_the_same_key_replays_the_first_answer_without_charging_again(shop):
    first = shop.pay(2500)
    assert first.status_code == 201
    assert REPLAYED not in first.headers
    again = shop.pay(2500)
    assert again.status_code == 201
    assert again.headers[REPLAYED] == "true"
    assert again.headers["Location"] == first.headers["Location"] == "/payments/pay_1"
    assert again.json() == first.json()
    assert shop.gateway.charges == 1


def test_the_first_answer_is_not_marked_after_it_was_replayed(shop):
    replies = []
    idempotency = Idempotency(shop.ticker)
    for _ in range(3):
        reply = Reply(201, {"id": 1}, {"Location": "/things/1"})
        replies.append(idempotency.execute("shop", "key", "POST /x", "body", lambda r=reply: r))
    marked = {"Location": "/things/1", REPLAYED: "true"}
    assert [reply.headers for reply in replies] == [{"Location": "/things/1"}, marked, marked]


def test_the_same_request_written_differently_is_still_the_same_request(shop):
    assert shop.call("/payments", '{"account": "a", "amountCents": 700}').status_code == 201
    again = shop.call("/payments", '{ "amountCents":700,\n  "account":"a" }')
    assert (again.status_code, again.headers.get(REPLAYED)) == (201, "true")
    assert shop.gateway.charges == 1


def test_the_same_key_with_a_different_body_is_a_422(shop):
    shop.pay(1000)
    problem(shop.pay(9000), 422, "idempotency-key-reused")
    assert shop.gateway.charges == 1


def test_the_same_key_on_another_operation_is_a_422_too(shop):
    idempotency = Idempotency(shop.ticker)
    idempotency.execute("shop", "key", "POST /payments", "body", lambda: Reply(201, {}))
    with pytest.raises(KeyReused):
        idempotency.execute("shop", "key", "POST /refunds", "body", lambda: Reply(201, {}))


def test_keys_belong_to_one_client(shop):
    a = shop.pay(client="shop-1")
    b = shop.pay(client="shop-2")
    assert REPLAYED not in b.headers
    assert a.json()["id"] != b.json()["id"]
    assert shop.gateway.charges == 2


@pytest.mark.parametrize("key", [None, "", "  "])
def test_a_missing_or_blank_key_is_a_400_and_charges_nothing(shop, key):
    problem(shop.pay(key=key), 400, "idempotency-key-missing")
    assert shop.gateway.charges == 0


def test_a_decline_is_an_answer_too_and_is_replayed_without_a_second_charge(shop):
    problem(shop.pay(1013), 402, "card-declined")
    again = problem(shop.pay(1013), 402, "card-declined")
    assert again.headers[REPLAYED] == "true"
    assert shop.gateway.charges == 1


def test_after_a_503_the_same_key_may_be_retried_and_charges_once(shop):
    shop.gateway.fail_next_charge = True
    assert "Retry-After" in problem(shop.pay(), 503, "gateway-unavailable").headers
    retry = shop.pay()
    assert retry.status_code == 201
    assert REPLAYED not in retry.headers
    assert shop.pay().headers[REPLAYED] == "true"
    assert shop.gateway.charges == 1


def test_an_answer_of_5xx_is_not_remembered(shop):
    idempotency = Idempotency(shop.ticker)
    statuses = iter([502, 201])
    for expected in (502, 201):
        reply = idempotency.execute(
            "shop", "key", "POST /x", "body", lambda: Reply(next(statuses), {})
        )
        assert reply.status == expected


def test_keys_are_remembered_for_24_hours_after_their_first_use(shop):
    first = shop.pay()
    shop.ticker.advance(timedelta(hours=23))
    assert shop.pay().headers[REPLAYED] == "true"
    shop.ticker.advance(timedelta(hours=1))
    later = shop.pay()
    assert later.status_code == 201
    assert REPLAYED not in later.headers
    assert later.json()["id"] != first.json()["id"]
    assert shop.gateway.charges == 2


def test_refunds_are_idempotent_as_well(shop):
    body = {"paymentId": "pay_42", "amountCents": 500}
    assert shop.call("/refunds", body).status_code == 201
    assert shop.call("/refunds", body).headers[REPLAYED] == "true"
    assert shop.gateway.refunds == 1


def test_ten_concurrent_requests_with_one_key_charge_exactly_once(shop):
    with ThreadPoolExecutor(10) as pool:
        answers = list(pool.map(lambda _: shop.pay(6100), range(10)))
    statuses = {answer.status_code for answer in answers}
    assert 201 in statuses
    assert statuses <= {201, 409}
    for answer in answers:
        assert (answer.status_code == 409) == ("Retry-After" in answer.headers)
    assert shop.gateway.charges == 1


def test_a_key_in_progress_is_a_409_and_other_keys_do_not_wait_for_it(shop):
    idempotency = Idempotency(shop.ticker)

    def outer():
        with pytest.raises(RequestInProgress):
            idempotency.execute("shop", "key", "POST /x", "body", lambda: Reply(201, {}))
        return idempotency.execute("shop", "other", "POST /x", "body", lambda: Reply(202, {}))

    with ThreadPoolExecutor(1) as pool:
        running = pool.submit(idempotency.execute, "shop", "key", "POST /x", "body", outer)
        assert running.result(timeout=5).status == 202
