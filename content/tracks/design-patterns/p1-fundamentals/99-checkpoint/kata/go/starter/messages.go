// Package notify sends the shop's notifications.
package notify

import "errors"

// Message is a notification: the channel to use ("sms", "email" ...), the recipient and the
// text. Messages are comparable, so one can be a map key.
type Message struct {
	Channel string
	To      string
	Text    string
}

// ErrDelivery means a channel could not deliver a message.
var ErrDelivery = errors.New("delivery failed")
