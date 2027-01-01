// Package web answers requests.
package web

import (
	"dojo/app/store"
)

type Controller struct {
	repository *store.Memory
}

func NewController() *Controller {
	return &Controller{repository: store.NewMemory()}
}

func (c *Controller) Get(id string) string {
	if item, ok := c.repository.Find(id); ok {
		return item.Name
	}
	return "404"
}
