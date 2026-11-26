package domain

import (
	"fmt"
	"math"
	"strconv"
	"strings"

	"dojo/bank/legacy"
)

// TransferMoney moves money between accounts. The domain reaches straight into the global
// account map, the 2009 rate feed and the console, and it debits before it has checked
// everything: a transfer to an unknown account, or between currencies without a rate, loses
// the money.
func TransferMoney(fromID, toID string, cents int64) error {
	from, ok := Accounts[fromID]
	if !ok {
		return fmt.Errorf("%w: %s", ErrUnknownAccount, fromID)
	}
	if from.BalanceCents < cents {
		return fmt.Errorf("%w in %s", ErrInsufficientFunds, fromID)
	}
	from.BalanceCents -= cents

	to, ok := Accounts[toID]
	if !ok {
		return fmt.Errorf("%w: %s", ErrUnknownAccount, toID)
	}
	credited := cents
	if from.Currency != to.Currency {
		answer := legacy.FxFeed{}.Quote(from.Currency + to.Currency)
		if answer == "N/A" {
			return fmt.Errorf("%w: %s to %s", ErrRateUnavailable, from.Currency, to.Currency)
		}
		rate, _ := strconv.ParseFloat(strings.Split(answer, "=")[1], 64)
		credited = int64(math.RoundToEven(rate * float64(cents)))
	}
	to.BalanceCents += credited
	fmt.Printf("transferred %d %s from %s to %s\n", cents, from.Currency, fromID, toID)
	return nil
}
