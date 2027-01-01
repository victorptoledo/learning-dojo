package canary_test

import (
	"errors"
	"slices"
	"testing"

	"dojo/canary"
)

var (
	promote  = canary.Verdict{Decision: canary.Promote}
	hold     = canary.Verdict{Decision: canary.Hold, Reasons: []string{"not enough traffic"}}
	rollback = canary.Verdict{Decision: canary.Rollback, Reasons: []string{"error rate 9.00% vs 1.00%"}}
)

// side is a window with 100 latencies: latency(1) to latency(100).
func side(requests, failures int64, latency func(i int64) int64) canary.Window {
	window := canary.Window{Requests: requests, Errors: failures}
	for i := range int64(100) {
		window.LatenciesMs = append(window.LatenciesMs, latency(i+1))
	}
	return window
}

func same(i int64) int64 { return i }

func oneTo(n int64) []int64 { return side(0, 0, same).LatenciesMs[:n] }

func judge(baseline, other canary.Window) (canary.Verdict, error) {
	return canary.Judge(baseline, other,
		canary.Thresholds{MinRequests: 500, MaxErrorRateIncrease: 0.01, MaxLatencyIncrease: 0.2})
}

func wantVerdict(t *testing.T, baseline, other canary.Window, decision canary.Decision, reasons ...string) {
	t.Helper()
	got, err := judge(baseline, other)
	if err != nil || got.Decision != decision || !slices.Equal(got.Reasons, reasons) {
		t.Errorf("Judge = %v %q, %v, want %v %q", got.Decision, got.Reasons, err, decision, reasons)
	}
}

func TestP99IsTheNearestRank(t *testing.T) {
	for _, test := range []struct {
		latencies []int64
		want      int64
	}{
		{oneTo(100), 99},
		{append(oneTo(100), 101), 100},
		{oneTo(50), 50},
		{[]int64{7}, 7},
		{[]int64{10, 1, 5}, 10},
		{nil, 0},
	} {
		if got := canary.P99(test.latencies); got != test.want {
			t.Errorf("P99 of %d values = %d, want %d", len(test.latencies), got, test.want)
		}
	}
}

func TestP99DoesNotReorderTheSliceOfTheCaller(t *testing.T) {
	latencies := []int64{30, 10, 20}
	canary.P99(latencies)
	if !slices.Equal(latencies, []int64{30, 10, 20}) {
		t.Errorf("the slice is now %v", latencies)
	}
}

func TestTooLittleTrafficOnEitherSideMeansHold(t *testing.T) {
	plenty, little := side(1_000, 0, same), side(499, 400, same)
	wantVerdict(t, plenty, little, canary.Hold, "not enough traffic")
	wantVerdict(t, little, plenty, canary.Hold, "not enough traffic")
	wantVerdict(t, side(500, 0, same), side(500, 0, same), canary.Promote)
}

func TestTheErrorRateIsComparedWithTheBaselineAndNotWithZero(t *testing.T) {
	baseline := side(1_000, 50, same)
	wantVerdict(t, baseline, side(1_000, 60, same), canary.Promote)
	wantVerdict(t, baseline, side(1_000, 61, same), canary.Rollback, "error rate 6.10% vs 5.00%")
}

func TestTheP99MayGrowOnlyByTheAllowedFraction(t *testing.T) {
	baseline := side(1_000, 0, func(i int64) int64 { return i * 3 }) // p99 297
	withP99 := func(latency int64) canary.Window {
		return side(1_000, 0, func(i int64) int64 {
			if i >= 99 {
				return latency
			}
			return i * 3
		})
	}
	wantVerdict(t, baseline, withP99(356), canary.Promote)
	wantVerdict(t, baseline, withP99(357), canary.Rollback, "p99 latency 357 ms vs 297 ms")
}

func TestEveryReasonIsReported(t *testing.T) {
	bad := side(1_000, 100, func(i int64) int64 { return i * 10 })
	wantVerdict(t, side(1_000, 0, same), bad, canary.Rollback,
		"error rate 10.00% vs 0.00%", "p99 latency 990 ms vs 99 ms")
}

func TestImpossibleCountsAreRejected(t *testing.T) {
	fine := side(1_000, 0, same)
	if _, err := judge(fine, side(10, 11, same)); err == nil {
		t.Error("11 errors of 10 requests are accepted")
	}
	if _, err := judge(side(10, -1, same), fine); err == nil {
		t.Error("-1 errors are accepted")
	}
}

func newRollout(t *testing.T, steps ...int) *canary.RolloutController {
	t.Helper()
	rollout, err := canary.NewRolloutController(steps)
	if err != nil {
		t.Fatal(err)
	}
	return rollout
}

func wantApply(t *testing.T, rollout *canary.RolloutController, verdict canary.Verdict, want int) {
	t.Helper()
	if got, err := rollout.Apply(verdict); err != nil || got != want || rollout.Percent() != want {
		t.Errorf("Apply(%v) = %d, %v, and Percent() = %d, want %d", verdict.Decision, got, err, rollout.Percent(), want)
	}
}

func TestPromotionsWalkTheStepsAndStopAt100(t *testing.T) {
	rollout := newRollout(t, 1, 5, 25, 50, 100)
	if rollout.Percent() != 0 {
		t.Errorf("starts at %d", rollout.Percent())
	}
	wantApply(t, rollout, promote, 1)
	wantApply(t, rollout, promote, 5)
	wantApply(t, rollout, hold, 5)
	wantApply(t, rollout, promote, 25)
	wantApply(t, rollout, promote, 50)
	if rollout.Finished() {
		t.Error("finished at 50")
	}
	wantApply(t, rollout, promote, 100)
	if !rollout.Finished() {
		t.Error("not finished at 100")
	}
	wantApply(t, rollout, promote, 100)
}

func TestARollbackGoesToZeroAndBlocksPromotionUntilReset(t *testing.T) {
	rollout := newRollout(t, 10, 100)
	wantApply(t, rollout, promote, 10)
	wantApply(t, rollout, rollback, 0)
	if _, err := rollout.Apply(promote); !errors.Is(err, canary.ErrRolledBack) {
		t.Errorf("a promotion after a rollback: %v, want %v", err, canary.ErrRolledBack)
	}
	wantApply(t, rollout, hold, 0)
	rollout.Reset()
	wantApply(t, rollout, promote, 10)
}

func TestThePlanMustMakeSense(t *testing.T) {
	for _, steps := range [][]int{{}, {5, 50}, {5, 5, 100}, {50, 10, 100}, {0, 100}, {50, 150, 100}, {-5, 100}} {
		if _, err := canary.NewRolloutController(steps); err == nil {
			t.Errorf("the plan %v is accepted", steps)
		}
	}
}

func TestTheControllerKeepsItsOwnPlan(t *testing.T) {
	steps := []int{50, 100}
	rollout := newRollout(t, steps...)
	steps[0] = 99
	wantApply(t, rollout, promote, 50)
}

// legacy is a good record with one field changed.
func legacy(field, value string) map[string]string {
	record := map[string]string{
		"ORD_ID": "  B-7 ", "CUST_NM": "Umbrella Corp       ", "STAT_CD": "A", "AMT": "000000500",
	}
	record[field] = value
	return record
}

func wantOrder(t *testing.T, record map[string]string, want canary.Order) {
	t.Helper()
	if got, err := canary.TranslateOrder(record); err != nil || got != want {
		t.Errorf("TranslateOrder(%q) = %+v, %v, want %+v", record, got, err, want)
	}
}

func wantRejected(t *testing.T, record map[string]string, field string) {
	t.Helper()
	_, err := canary.TranslateOrder(record)
	if problem, ok := errors.AsType[*canary.LegacyDataError](err); !ok || problem.Field != field {
		t.Errorf("TranslateOrder(%q): %v, want a *LegacyDataError for %s", record, err, field)
	}
}

func TestEveryStatusCodeHasAMeaning(t *testing.T) {
	for code, status := range map[string]canary.OrderStatus{"A": canary.Open, "C": canary.Closed, "X": canary.Cancelled} {
		wantOrder(t, legacy("STAT_CD", code), canary.Order{ID: "B-7", Customer: "Umbrella Corp", Status: status, TotalCents: 500})
	}
	wantRejected(t, legacy("STAT_CD", "Z"), "STAT_CD")
}

func TestAmountsAreNineDigitsOfCentsWithATrailingMinusForRefunds(t *testing.T) {
	for amount, cents := range map[string]int64{"000000500": 500, "000000500-": -500, "000000000": 0} {
		wantOrder(t, legacy("AMT", amount), canary.Order{ID: "B-7", Customer: "Umbrella Corp", TotalCents: cents})
	}
	for _, amount := range []string{"12.50", "-000000500", "00000050", "0000000500", "000000500\n"} {
		wantRejected(t, legacy("AMT", amount), "AMT")
	}
}

func TestAMissingOrBlankFieldIsNamed(t *testing.T) {
	for _, field := range []string{"ORD_ID", "CUST_NM", "STAT_CD", "AMT"} {
		missing := legacy(field, "")
		delete(missing, field)
		wantRejected(t, missing, field)
		wantRejected(t, legacy(field, "      "), field)
	}
}
