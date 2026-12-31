package sales

// Product is a product as sales sees it: something with a name and a price.
type Product struct {
	SKU, Name    string
	PriceCents   int64
	Discontinued bool
}

// Products is sales' own store.
type Products struct {
	products map[string]Product
}

func NewProducts() *Products {
	return &Products{products: map[string]Product{}}
}

func (p *Products) Save(product Product) {
	p.products[product.SKU] = product
}

func (p *Products) Find(sku string) (Product, bool) {
	product, ok := p.products[sku]
	return product, ok
}
