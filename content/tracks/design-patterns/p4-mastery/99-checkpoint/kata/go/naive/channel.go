package notify

import "fmt"

// Channel is a way to reach a user. The unexported method seals it: only this package's
// three types can be a Channel, and each owns its format, its price and whether it waits for
// quiet hours.
type Channel interface {
	Format(user, text string) string
	CostCents() int64
	WaitsForQuietHours() bool
	channel()
}

// ParseChannel reads the exact lower-case name of a channel.
func ParseChannel(name string) (Channel, error) {
	switch name {
	case "email":
		return Email{}, nil
	case "sms":
		return SMS{}, nil
	case "push":
		return Push{}, nil
	}
	return nil, fmt.Errorf("unknown channel: %s", name)
}

// Email is sent at any hour, for free.
type Email struct{}

// SMS is cut at 160 characters, costs 5 cents and waits for quiet hours to end.
type SMS struct{}

// Push keeps the first 40 characters, costs 1 cent and waits for quiet hours to end.
type Push struct{}

const (
	smsMaxLength    = 160
	pushTitleLength = 40
)

func (Email) channel() {}
func (SMS) channel()   {}
func (Push) channel()  {}

// Format formats an email.
func (Email) Format(user, text string) string { return "EMAIL " + user + ": " + text }

// CostCents is 0: email is free.
func (Email) CostCents() int64 { return 0 }

// WaitsForQuietHours is false: email goes out at any hour.
func (Email) WaitsForQuietHours() bool { return false }

// Format formats an SMS, cutting a long text to 157 characters and "...".
func (SMS) Format(user, text string) string {
	if len(text) > smsMaxLength {
		text = text[:smsMaxLength-3] + "..."
	}
	return "SMS " + user + ": " + text
}

// CostCents is 5.
func (SMS) CostCents() int64 { return 5 }

// WaitsForQuietHours is true.
func (SMS) WaitsForQuietHours() bool { return true }

// Format formats a push notification with the first 40 characters of the text.
func (Push) Format(user, text string) string {
	return "PUSH " + user + ": " + text[:min(pushTitleLength, len(text))]
}

// CostCents is 1.
func (Push) CostCents() int64 { return 1 }

// WaitsForQuietHours is true.
func (Push) WaitsForQuietHours() bool { return true }
