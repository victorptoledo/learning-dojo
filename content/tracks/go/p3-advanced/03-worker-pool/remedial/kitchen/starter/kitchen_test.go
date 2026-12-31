package kitchen_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/kitchen"
)

func TestCookPreparesEveryOrder(t *testing.T) {
	got := kitchen.Cook([]string{"soup", "rice"}, 2, strings.ToUpper)
	if want := []string{"SOUP", "RICE"}; !slices.Equal(got, want) {
		t.Errorf("Cook = %v, want %v", got, want)
	}
}
