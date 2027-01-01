package catalog

import (
	"maps"
	"slices"
	"strings"
	"sync"
)

// Product is a product of the catalog. Prices are in cents to avoid floating point.
type Product struct {
	ID         int64  `json:"id"`
	Name       string `json:"name"`
	Category   string `json:"category"`
	PriceCents int64  `json:"priceCents"`
}

// ProductRequest is what a client sends to create or replace a product. Every field is required:
// PriceCents is a pointer to tell a missing price from a price of 0.
type ProductRequest struct {
	Name       string `json:"name"`
	Category   string `json:"category"`
	PriceCents *int64 `json:"priceCents"`
}

// Valid tells whether every field is there, no text is blank and the price is 0 or more.
func (r ProductRequest) Valid() bool {
	return strings.TrimSpace(r.Name) != "" && strings.TrimSpace(r.Category) != "" && r.PriceCents != nil && *r.PriceCents >= 0
}

func (r ProductRequest) product(id int64) Product {
	return Product{ID: id, Name: r.Name, Category: r.Category, PriceCents: *r.PriceCents}
}

// Store is the catalog, in memory. Its methods take valid requests only.
type Store struct {
	mu       sync.Mutex
	products map[int64]Product
	nextID   int64
}

// NewStore returns a store with three products (ids 1 to 3).
func NewStore() *Store {
	return &Store{nextID: 4, products: map[int64]Product{
		1: {1, "Kettle", "kitchen", 2999},
		2: {2, "Toaster", "kitchen", 3499},
		3: {3, "Desk lamp", "lighting", 1999},
	}}
}

// All returns every product, ordered by id.
func (s *Store) All() []Product {
	s.mu.Lock()
	defer s.mu.Unlock()
	all := make([]Product, 0, len(s.products))
	for _, id := range slices.Sorted(maps.Keys(s.products)) {
		all = append(all, s.products[id])
	}
	return all
}

// InCategory returns the products of one category, ordered by id.
func (s *Store) InCategory(category string) []Product {
	return slices.DeleteFunc(s.All(), func(product Product) bool { return product.Category != category })
}

func (s *Store) Find(id int64) (Product, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	product, ok := s.products[id]
	return product, ok
}

func (s *Store) Create(request ProductRequest) Product {
	s.mu.Lock()
	defer s.mu.Unlock()
	product := request.product(s.nextID)
	s.products[product.ID] = product
	s.nextID++
	return product
}

// Replace replaces every field of an existing product; false if there is no such product.
func (s *Store) Replace(id int64, request ProductRequest) (Product, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if _, ok := s.products[id]; !ok {
		return Product{}, false
	}
	s.products[id] = request.product(id)
	return s.products[id], true
}

// Delete reports whether a product was removed.
func (s *Store) Delete(id int64) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	_, ok := s.products[id]
	delete(s.products, id)
	return ok
}
