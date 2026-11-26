package adapters

import (
	"fmt"

	"dojo/bank/domain"
)

// ConsoleTransferLog is a driven adapter: it prints transfers, as the old code did.
type ConsoleTransferLog struct{}

// Record prints transfer.
func (ConsoleTransferLog) Record(transfer domain.Transfer) {
	fmt.Printf("transferred %d from %s to %s\n", transfer.DebitedCents, transfer.From, transfer.To)
}
