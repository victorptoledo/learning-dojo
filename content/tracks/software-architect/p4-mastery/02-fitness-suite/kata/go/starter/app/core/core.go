// Package core is part of a small app for the suite to measure. Do not change it.
package core

type Item struct {
	ID, Name string
}

type Events interface {
	Saved(Item)
}

type Repository interface {
	Find(id string) (Item, bool)
	Save(Item)
}
