package shopping_test

import (
	"slices"
	"strings"
	"testing"

	"dojo/shopping"
)

func TestReadsAList(t *testing.T) {
	got, err := shopping.Read(strings.NewReader("2 olive oil\n12 eggs\n"))
	if err != nil {
		t.Fatalf("Read = %v", err)
	}
	want := []shopping.Item{{Quantity: 2, Name: "olive oil"}, {Quantity: 12, Name: "eggs"}}
	if !slices.Equal(got, want) {
		t.Errorf("Read = %v, want %v", got, want)
	}
}
