package bank_test

import (
	"net/http"
	"strings"
	"testing"

	"dojo/bank"
)

const problemType = "https://api.dojo.example/problems/"

func withdraw(t *testing.T, api http.Handler, account, body string) answer {
	t.Helper()
	return send(t, api, "POST", "/accounts/"+account+"/withdrawals", body)
}

func newAPI() http.Handler { return bank.NewHandler(bank.NewBank()) }

// wantProblem checks what every problem detail has.
func (a answer) wantProblem(status int) answer {
	a.t.Helper()
	a.wantStatus(status).wantHeader("Content-Type", "application/problem+json")
	return a.want(status, "status").want(nil, "error")
}

func TestAWithdrawalIs201CreatedWithItsLocation(t *testing.T) {
	created := withdraw(t, newAPI(), "acc-1", `{"amountCents": 1500, "reference": "groceries"}`).wantStatus(201)
	created.want("acc-1", "accountId").want(1500, "amountCents").want("groceries", "reference").want(8500, "balanceAfterCents")
	if location := created.Header().Get("Location"); !strings.HasSuffix(location, "/accounts/acc-1/withdrawals/1") {
		t.Errorf("Location: %q", location)
	}
}

func TestAnUnknownAccountIsA404ProblemWithEveryMember(t *testing.T) {
	send(t, newAPI(), "GET", "/accounts/acc-9", "").wantProblem(404).
		want(problemType+"account-not-found", "type").
		want("Account not found", "title").
		want("account acc-9 does not exist", "detail").
		want("/accounts/acc-9", "instance")
}

func TestWithdrawingFromAnUnknownAccountIs404Too(t *testing.T) {
	withdraw(t, newAPI(), "acc-9", `{"amountCents": 100, "reference": "rent"}`).wantProblem(404).
		want(problemType+"account-not-found", "type").
		want("/accounts/acc-9/withdrawals", "instance")
}

func TestAFrozenAccountIsA409ConflictProblem(t *testing.T) {
	withdraw(t, newAPI(), "acc-3", `{"amountCents": 100, "reference": "rent"}`).wantProblem(409).
		want(problemType+"account-frozen", "type").
		want("Account frozen", "title").
		want("account acc-3 is frozen", "detail")
}

func TestInsufficientFundsIsA422ProblemWithExtensionMembers(t *testing.T) {
	api := newAPI()
	withdraw(t, api, "acc-2", `{"amountCents": 900, "reference": "bike"}`).wantProblem(422).
		want(problemType+"insufficient-funds", "type").
		want("Insufficient funds", "title").
		want("balance 500 is less than the 900 requested", "detail").
		want(500, "balance").
		want(900, "requested")
	send(t, api, "GET", "/accounts/acc-2", "").want(500, "balanceCents")
}

func TestInvalidFieldsAreA400ProblemWithOneJSONPointerPerError(t *testing.T) {
	withdraw(t, newAPI(), "acc-1", `{"amountCents": -5, "reference": ""}`).wantProblem(400).
		want(problemType+"validation-error", "type").
		want("Invalid request", "title").
		want("the request has 2 invalid fields", "detail").
		want("/accounts/acc-1/withdrawals", "instance").
		want("#/amountCents", "errors", 0, "pointer").
		want("#/reference", "errors", 1, "pointer")
}

func TestOneInvalidFieldSaysSoInTheSingular(t *testing.T) {
	invalid := withdraw(t, newAPI(), "acc-1", `{"reference": "no amount"}`).wantProblem(400).
		want("the request has 1 invalid field", "detail").
		want("#/amountCents", "errors", 0, "pointer")
	if detail, _ := invalid.at("errors", 0, "detail").(string); detail == "" {
		t.Error("the field error has no detail")
	}
}

func TestMalformedJSONIsA400Problem(t *testing.T) {
	withdraw(t, newAPI(), "acc-1", `{"amountCents": `).wantProblem(400)
}

func TestAnUnknownPathIsA404Problem(t *testing.T) {
	send(t, newAPI(), "GET", "/no/such/thing", "").wantProblem(404)
}

func TestABugIsA500ProblemThatLeaksNothing(t *testing.T) {
	bug := withdraw(t, newAPI(), "acc-1", `{"amountCents": 666, "reference": "the bug"}`).wantProblem(500).
		want("Internal Server Error", "title").
		want("an unexpected error occurred", "detail").
		want("/accounts/acc-1/withdrawals", "instance")
	for _, secret := range []string{"10.0.3.7", "Ledger"} {
		if strings.Contains(bug.Body.String(), secret) {
			t.Errorf("the answer reveals %q: %s", secret, bug.Body)
		}
	}
}
