"""GET /accounts/{id} and POST /accounts/{id}/withdrawals."""

from bank import Account, Bank, Withdrawal, WithdrawalRequest
from fastapi import FastAPI, Request, Response
from problems import add_problem_handlers


def create_app(bank: Bank) -> FastAPI:
    app = FastAPI()
    add_problem_handlers(app)

    @app.get("/accounts/{account_id}")
    def account(account_id: str) -> Account:
        return bank.account(account_id)

    @app.post("/accounts/{account_id}/withdrawals", status_code=201)
    def withdraw(
        account_id: str, body: WithdrawalRequest, request: Request, response: Response
    ) -> Withdrawal:
        withdrawal = bank.withdraw(account_id, body)
        response.headers["Location"] = f"{request.url}/{withdrawal.id}"
        return withdrawal

    return app
