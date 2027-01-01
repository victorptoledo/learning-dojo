package canary

import (
	"fmt"
	"slices"
)

// P99 returns the 99th percentile by nearest rank, or 0 without values.
func P99(latenciesMs []int64) int64 {
	if len(latenciesMs) == 0 {
		return 0
	}
	rank := (len(latenciesMs)*99 + 99) / 100 // rounded up
	return slices.Sorted(slices.Values(latenciesMs))[rank-1]
}

// Judge says whether the canary should go further, and why not.
func Judge(baseline, canary Window, thresholds Thresholds) (Verdict, error) {
	for _, side := range []Window{baseline, canary} {
		if side.Errors < 0 || side.Errors > side.Requests {
			return Verdict{}, fmt.Errorf("%d errors, want between 0 and the %d requests", side.Errors, side.Requests)
		}
	}
	if min(baseline.Requests, canary.Requests) < thresholds.MinRequests {
		return Verdict{Hold, []string{"not enough traffic"}}, nil
	}
	var reasons []string
	errorsBefore := float64(baseline.Errors) / float64(baseline.Requests)
	errorsNow := float64(canary.Errors) / float64(canary.Requests)
	if errorsNow-errorsBefore > thresholds.MaxErrorRateIncrease {
		reasons = append(reasons, fmt.Sprintf("error rate %.2f%% vs %.2f%%", errorsNow*100, errorsBefore*100))
	}
	p99Before, p99Now := P99(baseline.LatenciesMs), P99(canary.LatenciesMs)
	if float64(p99Now) > float64(p99Before)*(1+thresholds.MaxLatencyIncrease) {
		reasons = append(reasons, fmt.Sprintf("p99 latency %d ms vs %d ms", p99Now, p99Before))
	}
	// ... the same for the p99 latency
	if len(reasons) > 0 {
		return Verdict{Rollback, reasons}, nil
	}
	return Verdict{Decision: Promote}, nil
}
