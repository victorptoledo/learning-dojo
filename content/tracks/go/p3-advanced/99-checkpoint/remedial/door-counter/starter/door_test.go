package door_test

import (
	"testing"
	"time"

	"dojo/door"
)

func TestCloseReportsWhatIsLeft(t *testing.T) {
	var reports []int
	c := door.Start(time.Hour, func(n int) { reports = append(reports, n) })
	for range 3 {
		if err := c.Enter(t.Context()); err != nil {
			t.Fatalf("Enter = %v", err)
		}
	}
	c.Close()
	if len(reports) != 1 || reports[0] != 3 {
		t.Errorf("reports = %v, want [3]", reports)
	}
}
