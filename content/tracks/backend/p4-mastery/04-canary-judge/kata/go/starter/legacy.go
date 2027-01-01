package canary

// TranslateOrder turns a legacy record into an Order, or returns a *LegacyDataError. The legacy
// codes, padding and number formats stop here.
func TranslateOrder(record map[string]string) (Order, error) {
	panic("todo translate each field, and name the one that is wrong")
}
