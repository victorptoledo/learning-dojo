// Package store keeps items in memory.
package store

import (
	"dojo/app/core"
	"dojo/app/web/requestlog"
)

// Memory provides core.Repository.
type Memory struct {
	items map[string]core.Item
}

var _ core.Repository = (*Memory)(nil)

func NewMemory() *Memory {
	return &Memory{items: map[string]core.Item{}}
}

func (m *Memory) Find(id string) (core.Item, bool) {
	requestlog.Note("find " + id)
	item, ok := m.items[id]
	return item, ok
}

func (m *Memory) Save(item core.Item) {
	m.items[item.ID] = item
}
