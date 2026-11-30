package notify

import (
	"fmt"
	"maps"
	"slices"
	"time"
)

// Notifier is naive: the channels are strategies now, but the hub kept the duplicate
// suppression for itself instead of decorating the channels. The structure tests must catch
// it.
type Notifier struct {
	channels map[string]Channel
	clock    func() time.Time
	lastSent map[Message]time.Time
}

// NewNotifier routes to channels.
func NewNotifier(channels map[string]Channel) Notifier {
	return Notifier{channels: maps.Clone(channels), lastSent: map[Message]time.Time{}}
}

// Standard is the production wiring.
func Standard(operator SMSSender, mailer Mailer, clock func() time.Time) Notifier {
	n := NewNotifier(map[string]Channel{"sms": NewSmsChannel(operator), "email": NewEmailChannel(mailer)})
	n.clock = clock
	return n
}

// Send delivers message through its channel.
func (n Notifier) Send(message Message) error {
	channel, ok := n.channels[message.Channel]
	if !ok {
		return fmt.Errorf("unknown channel: %s", message.Channel)
	}
	if n.clock != nil {
		if last, seen := n.lastSent[message]; seen && n.clock().Sub(last) < 10*time.Minute {
			return nil
		}
	}
	if err := channel.Deliver(message); err != nil {
		return err
	}
	if n.clock != nil {
		n.lastSent[message] = n.clock()
	}
	return nil
}

// Channels are the channel names, sorted.
func (n Notifier) Channels() []string {
	return slices.Sorted(maps.Keys(n.channels))
}
