package sheet_test

import (
	"slices"
	"testing"

	"dojo/sheet"
)

func TestVisibleFormulasFollowPrecedence(t *testing.T) {
	for text, want := range map[string]float64{"1+2*3": 7, "(1+2)*3": 9} {
		expr, err := sheet.Parse(text)
		if err != nil || expr.Eval(func(string) float64 { return 0 }) != want {
			t.Errorf("%s should be %v (err %v)", text, want, err)
		}
	}
}

func TestVisibleRangesWalkRowByRow(t *testing.T) {
	r, err := sheet.ParseRange("A1:B2")
	if err != nil {
		t.Fatal(err)
	}
	if got := slices.Collect(r.All()); !slices.Equal(got, []string{"A1", "B1", "A2", "B2"}) {
		t.Errorf("A1:B2 = %v", got)
	}
}

func TestVisibleFormulasFollowTheirInputs(t *testing.T) {
	s := sheet.New()
	_, _ = s.Set("A1", "2")
	_, _ = s.Set("B1", "=A1*3")
	_, _ = s.Set("A1", "5")
	if s.Value("B1") != 15 {
		t.Errorf("B1 = %v, want 15", s.Value("B1"))
	}
}
