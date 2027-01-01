package pricing_test

import (
	"os"
	"os/exec"
	"regexp"
	"testing"
)

var gradingResult = regexp.MustCompile(`(?m)^ *--- (PASS|FAIL|SKIP): `)

// gradingRun starts this test program again, for your tests only, and returns how many ran and
// how many failed.
func gradingRun(t *testing.T, bug string) (tests, failures int) {
	t.Helper()
	command := exec.Command(os.Args[0], "-test.v", "-test.timeout=20s", "-test.skip=^TestGrading")
	command.Env = append(os.Environ(), gradingVariable+"="+bug)
	output, err := command.CombinedOutput()
	for _, result := range gradingResult.FindAllSubmatch(output, -1) {
		tests++
		if string(result[1]) == "FAIL" {
			failures++
		}
	}
	if tests == 0 {
		t.Fatalf("your tests did not run: %v\n%s", err, output)
	}
	if err != nil && failures == 0 {
		failures++ // a panic ends the program
	}
	return tests, failures
}

func TestGradingYourTestsPassAgainstTheRealRules(t *testing.T) {
	if _, failures := gradingRun(t, ""); failures != 0 {
		t.Error("a test fails against the correct implementation")
	}
}

func TestGradingYouWroteAtLeastSixTests(t *testing.T) {
	if tests, _ := gradingRun(t, ""); tests < 6 {
		t.Errorf("found %d tests", tests)
	}
}

func TestGradingKillsTheMutant(t *testing.T) {
	for bug, hint := range map[string]string{
		"bulk-boundary":      "exactly 10 units",
		"unit-rounding":      "a bulk line whose unit price is not a multiple of 10",
		"quantity-zero":      "a line with 0 units",
		"quantity-101":       "a line with 101 units",
		"empty-cart":         "no lines at all",
		"coupon-boundary":    "a subtotal of exactly 5 000 with SAVE5",
		"unknown-coupon":     "a coupon that does not exist",
		"gold-before-coupon": "a Gold order just above 5 000 with SAVE5",
		"gold-rounding":      "a Gold amount whose 95 % ends in .5 or more",
		"shipping-boundary":  "an amount of exactly 3 000",
	} {
		t.Run(bug, func(t *testing.T) {
			if _, failures := gradingRun(t, bug); failures == 0 {
				t.Errorf("mutant %q survived: no test failed. Hint: %s", bug, hint)
			}
		})
	}
}
