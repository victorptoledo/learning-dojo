// Package notify works, but keeps the held messages and their channels in two parallel
// slices.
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

// Dispatcher sends notifications and holds some during quiet hours.
type Dispatcher struct {
	sent         []string
	held         []string
	heldChannels []Channel
	costCents    int64
}

// NewDispatcher returns a dispatcher with nothing sent.
func NewDispatcher() *Dispatcher { return &Dispatcher{} }

// Send sends now, or holds an SMS or push during quiet hours. It reports whether it sent.
func (d *Dispatcher) Send(channelName, user, text string, hour int) (bool, error) {
	channel, err := validate(channelName, text, hour)
	if err != nil {
		return false, err
	}
	m := channel.Format(user, text)
	if channel.WaitsForQuietHours() && isQuiet(hour) {
		d.held = append(d.held, m)
		d.heldChannels = append(d.heldChannels, channel)
		return false, nil
	}
	d.deliver(channel, m)
	return true, nil
}

// ReleaseHeld sends everything held, in order, outside quiet hours. It returns how many it sent.
func (d *Dispatcher) ReleaseHeld(hour int) (int, error) {
	if err := checkHour(hour); err != nil || isQuiet(hour) {
		return 0, err
	}
	released, channels := d.held, d.heldChannels
	d.held, d.heldChannels = nil, nil
	for i, m := range released {
		d.deliver(channels[i], m)
	}
	return len(released), nil
}

// Sent returns a copy of the messages sent.
func (d *Dispatcher) Sent() []string { return slices.Clone(d.sent) }

// Held returns a copy of the messages held.
func (d *Dispatcher) Held() []string { return slices.Clone(d.held) }

// CostCents returns what the sent messages cost.
func (d *Dispatcher) CostCents() int64 { return d.costCents }

func (d *Dispatcher) deliver(channel Channel, m string) {
	d.sent = append(d.sent, m)
	d.costCents += channel.CostCents()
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
