// Package notify sends notifications by email, SMS and push. Three teams added a layer each
// "to make it extensible": a global config, a strategy per channel, a factory for the
// strategies and a provider for the factory. It works, and dispatcher_test.go pins what it does.
package notify

import (
	"errors"
	"fmt"
	"strings"
)

// Config holds the global settings, one instance for the whole application.
type Config struct {
	QuietStart, QuietEnd, SmsMax, PushMax int
}

var configInstance *Config

// GetConfigInstance returns the one Config.
func GetConfigInstance() *Config {
	if configInstance == nil {
		configInstance = &Config{QuietStart: 22, QuietEnd: 7, SmsMax: 160, PushMax: 40}
	}
	return configInstance
}

// NotificationStrategy formats a message for one channel.
type NotificationStrategy interface {
	Format(user, text string) string
}

// EmailStrategy formats emails.
type EmailStrategy struct{}

// Format formats an email.
func (EmailStrategy) Format(user, text string) string { return "EMAIL " + user + ": " + text }

// SmsStrategy formats text messages.
type SmsStrategy struct{}

// Format formats an SMS, cutting long texts.
func (SmsStrategy) Format(user, text string) string {
	limit := GetConfigInstance().SmsMax
	if len(text) > limit {
		text = text[:limit-3] + "..."
	}
	return "SMS " + user + ": " + text
}

// PushStrategy formats push notifications.
type PushStrategy struct{}

// Format formats a push notification, keeping the start of the text.
func (PushStrategy) Format(user, text string) string {
	limit := GetConfigInstance().PushMax
	if len(text) > limit {
		text = text[:limit]
	}
	return "PUSH " + user + ": " + text
}

// NotificationStrategyFactory makes strategies.
type NotificationStrategyFactory struct{}

// Create returns the strategy for a channel, or nil.
func (NotificationStrategyFactory) Create(kind string) NotificationStrategy {
	if kind == "email" {
		return EmailStrategy{}
	} else if kind == "sms" {
		return SmsStrategy{}
	} else if kind == "push" {
		return PushStrategy{}
	}
	return nil
}

// NotificationStrategyFactoryProvider provides the factory.
type NotificationStrategyFactoryProvider struct{}

var providerInstance *NotificationStrategyFactoryProvider

// GetProviderInstance returns the one provider.
func GetProviderInstance() *NotificationStrategyFactoryProvider {
	if providerInstance == nil {
		providerInstance = &NotificationStrategyFactoryProvider{}
	}
	return providerInstance
}

// Factory returns a factory.
func (*NotificationStrategyFactoryProvider) Factory() NotificationStrategyFactory {
	return NotificationStrategyFactory{}
}

// Dispatcher sends notifications and holds some during quiet hours.
type Dispatcher struct {
	sent      []string
	held      []string
	heldKinds []string
	cost      int64
}

// NewDispatcher returns a dispatcher with nothing sent.
func NewDispatcher() *Dispatcher { return &Dispatcher{} }

// Send sends now, or holds an SMS or push during quiet hours. It reports whether it sent.
func (d *Dispatcher) Send(kind, user, text string, hour int) (bool, error) {
	strategy := GetProviderInstance().Factory().Create(kind)
	if strategy == nil {
		return false, fmt.Errorf("unknown channel: %s", kind)
	}
	if strings.TrimSpace(text) == "" {
		return false, errors.New("text is required")
	}
	if hour < 0 || hour > 23 {
		return false, errors.New("hour must be 0-23")
	}
	message := strategy.Format(user, text)
	config := GetConfigInstance()
	if kind == "sms" {
		if hour >= config.QuietStart || hour < config.QuietEnd {
			d.held = append(d.held, message)
			d.heldKinds = append(d.heldKinds, "sms")
			return false, nil
		}
		d.sent = append(d.sent, message)
		d.cost = d.cost + 5
		return true, nil
	} else if kind == "push" {
		if hour >= config.QuietStart || hour < config.QuietEnd {
			d.held = append(d.held, message)
			d.heldKinds = append(d.heldKinds, "push")
			return false, nil
		}
		d.sent = append(d.sent, message)
		d.cost = d.cost + 1
		return true, nil
	}
	d.sent = append(d.sent, message)
	return true, nil
}

// ReleaseHeld sends everything held, in order, outside quiet hours. It returns how many it sent.
func (d *Dispatcher) ReleaseHeld(hour int) (int, error) {
	if hour < 0 || hour > 23 {
		return 0, errors.New("hour must be 0-23")
	}
	config := GetConfigInstance()
	if hour >= config.QuietStart || hour < config.QuietEnd {
		return 0, nil
	}
	count := 0
	for i := range d.held {
		d.sent = append(d.sent, d.held[i])
		if d.heldKinds[i] == "sms" {
			d.cost = d.cost + 5
		} else if d.heldKinds[i] == "push" {
			d.cost = d.cost + 1
		}
		count++
	}
	d.held = nil
	d.heldKinds = nil
	return count, nil
}

// Sent returns a copy of the messages sent.
func (d *Dispatcher) Sent() []string { return append([]string{}, d.sent...) }

// Held returns a copy of the messages held.
func (d *Dispatcher) Held() []string { return append([]string{}, d.held...) }

// CostCents returns what the sent messages cost.
func (d *Dispatcher) CostCents() int64 { return d.cost }
