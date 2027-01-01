package catalog_test

import (
	"testing"

	"dojo/catalog"
)

func TestOneProductIsAResourceOfItsOwn(t *testing.T) {
	handler := catalog.NewHandler(catalog.NewStore())
	send(t, handler, "GET", "/products/1", "").wantStatus(200).want("Kettle", "name")
}

func TestCreatingAProductAnswers201(t *testing.T) {
	handler := catalog.NewHandler(catalog.NewStore())
	send(t, handler, "POST", "/products", `{"name": "Teapot", "category": "kitchen", "priceCents": 1599}`).wantStatus(201)
}
