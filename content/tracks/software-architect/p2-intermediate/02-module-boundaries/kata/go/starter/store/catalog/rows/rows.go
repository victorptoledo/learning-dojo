// Package rows is the catalogue's own table. Do not change it.
package rows

// Product is a row of the table.
type Product struct {
	SKU, Title   string
	PriceCents   int64
	WeightGrams  int
	SupplierCode string
}

type Table struct {
	rows map[string]Product
}

func NewTable(products ...Product) *Table {
	table := &Table{rows: map[string]Product{}}
	for _, row := range products {
		table.rows[row.SKU] = row
	}
	return table
}

func (t *Table) Find(sku string) (Product, bool) {
	row, ok := t.rows[sku]
	return row, ok
}
