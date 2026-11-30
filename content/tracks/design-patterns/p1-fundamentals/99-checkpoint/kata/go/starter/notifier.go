package notify

import (
	"fmt"
	"strings"
	"time"
)

// Notifier sends notifications. Every channel is a branch of one switch, the SMS library's
// quirks are handled inline, and duplicate suppression is tangled with sending, so adding a
// channel or turning suppression off for one of them means editing this method.
type Notifier struct {
	sms      LegacySmsGateway
	mailer   Mailer
	clock    func() time.Time
	lastSent map[string]time.Time
}

// NewNotifier sends through the operator library and the mailer.
func NewNotifier(sms LegacySmsGateway, mailer Mailer, clock func() time.Time) *Notifier {
	return &Notifier{sms: sms, mailer: mailer, clock: clock, lastSent: map[string]time.Time{}}
}

// Send delivers message.
func (n *Notifier) Send(message Message) error {
	key := message.Channel + "|" + message.To + "|" + message.Text
	now := n.clock()
	if last, ok := n.lastSent[key]; ok && now.Sub(last) < 10*time.Minute {
		return nil
	}
	switch message.Channel {
	case "sms":
		digits := strings.NewReplacer("+", "", " ", "").Replace(message.To)
		body := message.Text
		if len(body) > 160 {
			body = body[:157] + "..."
		}
		if !n.sms.SendSms(digits, body) {
			return fmt.Errorf("sms to %s failed: %w", message.To, ErrDelivery)
		}
	case "email":
		subject, body, _ := strings.Cut(message.Text, "\n")
		n.mailer.Send(message.To, subject, body)
	default:
		return fmt.Errorf("unknown channel: %s", message.Channel)
	}
	n.lastSent[key] = now
	return nil
}
