package warehouse

// StockItem is a product as the warehouse sees it: something with a weight, a place and a count.
type StockItem struct {
	SKU         string
	WeightGrams int
	Bin         string
	OnHand      int
}

// StockItems is the warehouse's own store.
type StockItems struct {
	items map[string]StockItem
}

func NewStockItems() *StockItems {
	return &StockItems{items: map[string]StockItem{}}
}

func (s *StockItems) Save(item StockItem) {
	s.items[item.SKU] = item
}

func (s *StockItems) Find(sku string) (StockItem, bool) {
	item, ok := s.items[sku]
	return item, ok
}
