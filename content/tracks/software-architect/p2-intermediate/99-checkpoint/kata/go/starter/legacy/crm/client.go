// Package crm is the legacy CRM's client library. Do not change it.
package crm

import (
	"maps"
)

type Client struct {
	records map[string]map[string]string
}

func NewClient() *Client {
	return &Client{records: map[string]map[string]string{}}
}

// Load adds a record, as the CRM's nightly import would.
func (c *Client) Load(custNo string, record map[string]string) {
	c.records[custNo] = maps.Clone(record)
}

// FetchCustomer returns the raw record, or false when the customer number is unknown.
func (c *Client) FetchCustomer(custNo string) (map[string]string, bool) {
	record, ok := c.records[custNo]
	return record, ok
}
