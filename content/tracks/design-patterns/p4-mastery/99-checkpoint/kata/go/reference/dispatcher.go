// Package notify sends notifications now, or holds the ones that wait for the end of quiet
// hours.
package notify

import (
	"errors"
	"slices"
	"strings"
)

const (
	quietFrom  = 22
	quietUntil = 7
)

type message struct {
	channel Channel
	text    string
}

// Dispatcher sends notifications and holds some during quiet hours.
type Dispatcher struct {
	sent      []string
	held      []message
	costCents int64
}

// NewDispatcher returns a dispatcher with nothing sent.
func NewDispatcher() *Dispatcher { return &Dispatcher{} }

// Send sends now, or holds an SMS or push during quiet hours. It reports whether it sent.
func (d *Dispatcher) Send(channelName, user, text string, hour int) (bool, error) {
	channel, err := validate(channelName, text, hour)
	if err != nil {
		return false, err
	}
	m := message{channel: channel, text: channel.Format(user, text)}
	if channel.WaitsForQuietHours() && isQuiet(hour) {
		d.held = append(d.held, m)
		return false, nil
	}
	d.deliver(m)
	return true, nil
}

// ReleaseHeld sends everything held, in order, outside quiet hours. It returns how many it sent.
func (d *Dispatcher) ReleaseHeld(hour int) (int, error) {
	if err := checkHour(hour); err != nil || isQuiet(hour) {
		return 0, err
	}
	released := d.held
	d.held = nil
	for _, m := range released {
		d.deliver(m)
	}
	return len(released), nil
}

// Sent returns a copy of the messages sent.
func (d *Dispatcher) Sent() []string { return slices.Clone(d.sent) }

// Held returns a copy of the messages held.
func (d *Dispatcher) Held() []string {
	texts := []string{}
	for _, m := range d.held {
		texts = append(texts, m.text)
	}
	return texts
}

// CostCents returns what the sent messages cost.
func (d *Dispatcher) CostCents() int64 { return d.costCents }

func (d *Dispatcher) deliver(m message) {
	d.sent = append(d.sent, m.text)
	d.costCents += m.channel.CostCents()
}

func validate(channelName, text string, hour int) (Channel, error) {
	channel, err := ParseChannel(channelName)
	if err != nil {
		return nil, err
	}
	if len(strings.TrimSpace(text)) == 0 {
		return nil, errors.New("text is required")
	}
	return channel, checkHour(hour)
}

func isQuiet(hour int) bool { return hour >= quietFrom || hour < quietUntil }

func checkHour(hour int) error {
	if hour < 0 || hour > 23 {
		return errors.New("hour must be 0-23")
	}
	return nil
}
