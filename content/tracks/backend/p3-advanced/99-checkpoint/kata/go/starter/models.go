package statements

// Account is a bank account. Only the nickname is the client's to change; the rest belongs to the
// bank.
type Account struct {
	ID int64
	// Owner is the user who owns the account (the X-User that the gateway sends).
	Owner               string
	Nickname            string
	Currency            string
	BalanceCents        int64
	OverdraftLimitCents int64
}

// AccountView is what a client sees of an account: not the owner, not the overdraft limit.
type AccountView struct {
	ID           int64  `json:"id"`
	Nickname     string `json:"nickname"`
	Currency     string `json:"currency"`
	BalanceCents int64  `json:"balanceCents"`
}

// AccountUpdate is the only thing a client may change on an account.
type AccountUpdate struct {
	Nickname string `json:"nickname"`
}

// EntryView is one line of a statement. The amount is in cents, negative for money going out.
type EntryView struct {
	ID          int64  `json:"id"`
	BookedOn    string `json:"bookedOn"` // such as 2026-11-01
	Description string `json:"description"`
	Amount      int64  `json:"amount"`
}

// BalanceView is the balance converted to a currency; stale when it was converted with an old rate.
type BalanceView struct {
	Currency    string `json:"currency"`
	AmountCents int64  `json:"amountCents"`
	Stale       bool   `json:"stale"`
}

// SloReport is the availability over the window, and what it means for the error budget.
type SloReport struct {
	Total           int     `json:"total"`
	Good            int     `json:"good"`
	Availability    float64 `json:"availability"`
	BurnRate        float64 `json:"burnRate"`
	BudgetRemaining float64 `json:"budgetRemaining"`
	Paging          bool    `json:"paging"`
}
