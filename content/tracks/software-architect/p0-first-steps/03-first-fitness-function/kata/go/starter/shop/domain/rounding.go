package domain

// divideHalfEven is amount/divisor for non-negative numbers, rounded half to even.
func divideHalfEven(amount, divisor int64) int64 {
	quotient, twice := amount/divisor, 2*(amount%divisor)
	if twice > divisor || twice == divisor && quotient%2 == 1 {
		quotient++
	}
	return quotient
}
