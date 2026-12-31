// Package catalog holds the legacy product. After the split it is only an import format.
package catalog

// Product is one type for everybody.
type Product struct {
	SKU, Name, Description string
	PriceCents             int64
	Discontinued           bool
	WeightGrams            int
	BinLocation            string
	StockOnHand            int
}

// Repository is the shared store both services write to.
type Repository struct {
	products map[string]*Product
}

func NewRepository() *Repository {
	return &Repository{products: map[string]*Product{}}
}

func (r *Repository) Save(product *Product) {
	r.products[product.SKU] = product
}

func (r *Repository) Find(sku string) (*Product, bool) {
	product, ok := r.products[sku]
	return product, ok
}
