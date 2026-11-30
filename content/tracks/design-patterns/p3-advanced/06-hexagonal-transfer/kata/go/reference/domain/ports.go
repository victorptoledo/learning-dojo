package domain

// Accounts is a driven port: where accounts live (the repository).
type Accounts interface {
	Find(id string) (Account, bool)
	Save(account Account) error
}

// ExchangeRates is a driven port: how many units of to one unit of from buys. A missing rate
// is an error wrapping ErrRateUnavailable.
type ExchangeRates interface {
	Rate(from, to string) (float64, error)
}

// RatesFunc lets a plain function be ExchangeRates.
type RatesFunc func(from, to string) (float64, error)

// Rate calls f.
func (f RatesFunc) Rate(from, to string) (float64, error) { return f(from, to) }

// Transactions is a driven port, the unit of work: everything saved inside work commits
// together, or is undone if work returns an error.
type Transactions interface {
	InTransaction(work func() error) error
}

// TransferLog is a driven port: told about every committed transfer.
type TransferLog interface {
	Record(transfer Transfer)
}

// LogFunc lets a plain function be a TransferLog.
type LogFunc func(transfer Transfer)

// Record calls f.
func (f LogFunc) Record(transfer Transfer) { f(transfer) }
