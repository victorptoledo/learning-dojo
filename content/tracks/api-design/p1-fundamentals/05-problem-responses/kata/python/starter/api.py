"""GET /accounts/{id} and POST /accounts/{id}/withdrawals."""

from typing import Any

from bank import Bank, WithdrawalRequest
from fastapi import FastAPI


def create_app(bank: Bank) -> FastAPI:
    # TODO: let the bank's errors go, answer 201, and make every error a problem detail.
    app = FastAPI()

    @app.get("/accounts/{account_id}")
    def account(account_id: str) -> Any:
        try:
            return bank.account(account_id)
        except Exception as error:
            return {"error": str(error)}

    @app.post("/accounts/{account_id}/withdrawals")
    def withdraw(account_id: str, body: dict[str, Any]) -> Any:
        try:
            unchecked = WithdrawalRequest.model_construct(
                amount_cents=body.get("amountCents", 0), reference=body.get("reference", "")
            )
            return bank.withdraw(account_id, unchecked)
        except Exception as error:
            return {"error": str(error)}

    return app
