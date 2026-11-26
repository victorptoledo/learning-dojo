package notify

import (
	"fmt"
	"strings"
)

const maxBody = 160

// SMSSender is the part of the operator library the SMS channel uses.
type SMSSender interface {
	SendSms(digits, body string) bool
}

// SmsChannel is an adapter: it hides the operator library's digits-only numbers,
// 160-character limit and booleans.
type SmsChannel struct {
	operator SMSSender
}

// NewSmsChannel sends through operator.
func NewSmsChannel(operator SMSSender) *SmsChannel {
	return &SmsChannel{operator: operator}
}

// Deliver cleans the number, cuts a long text and turns a false into an error.
func (c *SmsChannel) Deliver(message Message) error {
	digits := strings.NewReplacer("+", "", " ", "").Replace(message.To)
	body := message.Text
	if len(body) > maxBody {
		body = body[:maxBody-3] + "..."
	}
	if !c.operator.SendSms(digits, body) {
		return fmt.Errorf("sms to %s failed: %w", message.To, ErrDelivery)
	}
	return nil
}
