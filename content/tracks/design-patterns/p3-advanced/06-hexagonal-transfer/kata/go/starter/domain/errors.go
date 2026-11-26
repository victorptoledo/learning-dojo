// Package domain is the transfer use case.
package domain

import "errors"

var (
	// ErrInsufficientFunds means the account cannot pay this much.
	ErrInsufficientFunds = errors.New("insufficient funds")
	// ErrRateUnavailable means no exchange rate is known for a pair of currencies.
	ErrRateUnavailable = errors.New("rate unavailable")
	// ErrUnknownAccount means no account has that id.
	ErrUnknownAccount = errors.New("unknown account")
	// ErrInvalidTransfer means the amount is not positive, or both accounts are the same.
	ErrInvalidTransfer = errors.New("invalid transfer")
)
