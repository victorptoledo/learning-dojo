// Package shop is the composition root.
package shop

import (
	"dojo/shop/billing"
	"dojo/shop/billing/payments"
	"dojo/shop/orders"
	"dojo/shop/orders/placing"
)

// Shop is the wired shop. Do not change it.
type Shop struct {
	Orders          *placing.Service
	Payments        *payments.Service
	OrderRepository *orders.Repository
	Invoices        *billing.InvoiceService
}

// New wires a shop with empty stores.
func New() *Shop {
	repository := orders.NewRepository()
	invoices := &billing.InvoiceService{}
	return &Shop{
		Orders:          placing.NewService(repository, invoices),
		Payments:        payments.NewService(invoices, orders.NewMarkPaid(repository)),
		OrderRepository: repository,
		Invoices:        invoices,
	}
}
