package statements_test

import (
	"fmt"
	"net/http"
	"testing"
	"time"

	"dojo/statements"
)

func open(t *testing.T) (*statements.Store, http.Handler) {
	t.Helper()
	store := statements.NewStore()
	return store, statements.New(store, statements.NewFakeRates(), time.Now, statements.RealSleep)
}

func TestTheOwnerReadsTheirAccount(t *testing.T) {
	store, api := open(t)
	id := store.AddAccount(statements.Account{Owner: "ada", Nickname: "Main", Currency: "USD", BalanceCents: 12345})
	send(t, api, "GET", fmt.Sprintf("/accounts/%d", id), "", "X-User", "ada").wantStatus(200).
		want("Main", "nickname").want(12345, "balanceCents")
}

func TestSomeoneElseGetsA404(t *testing.T) {
	store, api := open(t)
	id := store.AddAccount(statements.Account{Owner: "bob", Nickname: "Savings", Currency: "USD"})
	send(t, api, "GET", fmt.Sprintf("/accounts/%d", id), "", "X-User", "ada").wantStatus(404)
}

func TestTheStatementIsNewestFirst(t *testing.T) {
	store, api := open(t)
	id := store.AddAccount(statements.Account{Owner: "ada", Nickname: "Main", Currency: "USD"})
	store.AddEntry(id, "2026-11-01", "Salary", 300000)
	store.AddEntry(id, "2026-11-03", "Coffee", -450)
	send(t, api, "GET", fmt.Sprintf("/accounts/%d/entries", id), "", "X-User", "ada").wantStatus(200).
		want("Coffee", 0, "description").want("Salary", 1, "description")
}
