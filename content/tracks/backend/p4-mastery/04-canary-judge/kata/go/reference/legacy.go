package canary

import (
	"regexp"
	"strconv"
	"strings"
)

var statuses = map[string]OrderStatus{"A": Open, "C": Closed, "X": Cancelled}

var amountFormat = regexp.MustCompile(`^([0-9]{9})(-?)$`)

// TranslateOrder turns a legacy record into an Order, or returns a *LegacyDataError. The legacy
// codes, padding and number formats stop here.
func TranslateOrder(record map[string]string) (Order, error) {
	for _, field := range []string{"ORD_ID", "CUST_NM", "STAT_CD"} {
		if strings.TrimSpace(record[field]) == "" {
			return Order{}, &LegacyDataError{field, "is missing or blank"}
		}
	}
	status, ok := statuses[strings.TrimSpace(record["STAT_CD"])]
	if !ok {
		return Order{}, &LegacyDataError{"STAT_CD", "has an unknown code: " + record["STAT_CD"]}
	}
	amount := amountFormat.FindStringSubmatch(record["AMT"])
	if amount == nil {
		return Order{}, &LegacyDataError{"AMT", "is not nine digits of cents: " + record["AMT"]}
	}
	cents, err := strconv.ParseInt(amount[2]+amount[1], 10, 64)
	if err != nil {
		return Order{}, err
	}
	return Order{strings.TrimSpace(record["ORD_ID"]), strings.TrimSpace(record["CUST_NM"]), status, cents}, nil
}
