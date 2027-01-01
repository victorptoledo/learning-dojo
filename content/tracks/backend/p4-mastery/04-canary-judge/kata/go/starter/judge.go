package canary

// P99 returns the 99th percentile by nearest rank, or 0 without values.
func P99(latenciesMs []int64) int64 {
	panic("todo sort a copy and take the nearest rank")
}

// Judge says whether the canary should go further, and why not.
func Judge(baseline, canary Window, thresholds Thresholds) (Verdict, error) {
	panic("todo follow the five rules in the README, in order")
}
