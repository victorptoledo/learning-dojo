package dojo_test

import (
	"reflect"
	"slices"
	"strings"
	"testing"

	"dojo/shop/sales"
	"dojo/shop/warehouse"
)

func TestStructureOnlyTheRootKnowsBothContexts(t *testing.T) {
	graph := gradingScan("dojo/shop")
	if graph["dojo/shop/sales"] == nil || graph["dojo/shop/warehouse"] == nil {
		t.Fatal("the scan found no package dojo/shop/sales or dojo/shop/warehouse")
	}
	for pkg, uses := range graph {
		here := gradingComponentOf(pkg, "dojo/shop")
		if here == "dojo/shop" {
			continue
		}
		for _, used := range uses {
			if there := gradingComponentOf(used, "dojo/shop"); strings.HasPrefix(used, "dojo/shop") && there != here {
				t.Errorf("%s -> %s", pkg, used)
			}
		}
	}
}

func fieldsOf(value any) []string {
	var names []string
	for _, field := range reflect.VisibleFields(reflect.TypeOf(value)) {
		names = append(names, field.Name)
	}
	return names
}

func TestEachContextHasItsOwnModel(t *testing.T) {
	if got, want := fieldsOf(sales.Product{}), []string{"SKU", "Name", "PriceCents", "Discontinued"}; !slices.Equal(got, want) {
		t.Errorf("sales.Product has the fields %v, want %v", got, want)
	}
	if got, want := fieldsOf(warehouse.StockItem{}), []string{"SKU", "WeightGrams", "Bin", "OnHand"}; !slices.Equal(got, want) {
		t.Errorf("warehouse.StockItem has the fields %v, want %v", got, want)
	}
}
