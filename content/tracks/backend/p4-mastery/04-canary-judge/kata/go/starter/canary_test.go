package canary_test

import (
	"testing"

	"dojo/canary"
)

func TestAHealthyCanaryIsPromoted(t *testing.T) {
	got, err := canary.Judge(
		canary.Window{Requests: 1_000, Errors: 10, LatenciesMs: []int64{100, 120, 140}},
		canary.Window{Requests: 1_000, Errors: 11, LatenciesMs: []int64{100, 125, 145}},
		canary.Thresholds{MinRequests: 500, MaxErrorRateIncrease: 0.01, MaxLatencyIncrease: 0.2})
	if err != nil || got.Decision != canary.Promote || len(got.Reasons) != 0 {
		t.Errorf("Judge = %+v, %v, want a promotion without reasons", got, err)
	}
}

func TestALegacyOrderIsTranslated(t *testing.T) {
	got, err := canary.TranslateOrder(map[string]string{
		"ORD_ID": "A-1001  ", "CUST_NM": "ACME LTD            ", "STAT_CD": "C", "AMT": "000012345",
	})
	want := canary.Order{ID: "A-1001", Customer: "ACME LTD", Status: canary.Closed, TotalCents: 12_345}
	if err != nil || got != want {
		t.Errorf("TranslateOrder = %+v, %v, want %+v", got, err, want)
	}
}
