package notify

import (
	"fmt"
	"maps"
	"slices"
	"time"
)

// Notifier routes each message to the channel named in it. Channels arrive from outside.
type Notifier struct {
	channels map[string]Channel
}

// NewNotifier routes to channels; it keeps its own copy of the map.
func NewNotifier(channels map[string]Channel) Notifier {
	return Notifier{channels: maps.Clone(channels)}
}

// Standard is the production wiring: SMS and email, each suppressing duplicates for ten
// minutes.
func Standard(operator SMSSender, mailer Mailer, clock func() time.Time) Notifier {
	sms, _ := NewDeduplicatingChannel(NewSmsChannel(operator), clock, 10*time.Minute)
	email, _ := NewDeduplicatingChannel(NewEmailChannel(mailer), clock, 10*time.Minute)
	return NewNotifier(map[string]Channel{"sms": sms, "email": email})
}

// Send delivers message through its channel.
func (n Notifier) Send(message Message) error {
	channel, ok := n.channels[message.Channel]
	if !ok {
		return fmt.Errorf("unknown channel: %s", message.Channel)
	}
	return channel.Deliver(message)
}

// Channels are the channel names, sorted.
func (n Notifier) Channels() []string {
	return slices.Sorted(maps.Keys(n.channels))
}
