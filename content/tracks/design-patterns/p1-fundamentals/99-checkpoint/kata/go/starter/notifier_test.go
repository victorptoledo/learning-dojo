// These tests describe the design you are refactoring towards, so they do not compile until
// Channel and its implementations exist (see README.md).
package notify_test

import (
	"slices"
	"testing"
	"time"

	"dojo/notify"
)

func fixedClock() time.Time { return time.Date(2026, 5, 1, 9, 0, 0, 0, time.UTC) }

type recordingOperator struct{ sent []string }

func (o *recordingOperator) SendSms(digits, body string) bool {
	o.sent = append(o.sent, digits+":"+body)
	return true
}

type mailbox struct{ mails []string }

func (m *mailbox) Send(address, subject, body string) {
	m.mails = append(m.mails, address+"|"+subject+"|"+body)
}

func TestTheSMSChannelAdaptsTheOperatorLibrary(t *testing.T) {
	operator := &recordingOperator{}
	if err := notify.NewSmsChannel(operator).Deliver(notify.Message{Channel: "sms", To: "+351 912 345 678", Text: "Your code is 1234"}); err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(operator.sent, []string{"351912345678:Your code is 1234"}) {
		t.Errorf("sent %v", operator.sent)
	}
}

func TestTheNotifierRoutesByChannel(t *testing.T) {
	box := &mailbox{}
	notifier := notify.NewNotifier(map[string]notify.Channel{"email": notify.NewEmailChannel(box)})
	if err := notifier.Send(notify.Message{Channel: "email", To: "ana@example.com", Text: "Order shipped\nIt arrives Friday."}); err != nil {
		t.Fatal(err)
	}
	if !slices.Equal(box.mails, []string{"ana@example.com|Order shipped|It arrives Friday."}) {
		t.Errorf("mails %v", box.mails)
	}
	if err := notifier.Send(notify.Message{Channel: "fax", To: "x", Text: "y"}); err == nil {
		t.Errorf("an unknown channel should be an error")
	}
}

func TestDuplicatesAreDroppedByADecorator(t *testing.T) {
	var delivered []notify.Message
	inner := notify.ChannelFunc(func(m notify.Message) error {
		delivered = append(delivered, m)
		return nil
	})
	channel, err := notify.NewDeduplicatingChannel(inner, fixedClock, 10*time.Minute)
	if err != nil {
		t.Fatal(err)
	}
	message := notify.Message{Channel: "push", To: "device-1", Text: "Hello"}
	_ = channel.Deliver(message)
	_ = channel.Deliver(message)
	if !slices.Equal(delivered, []notify.Message{message}) {
		t.Errorf("delivered %v", delivered)
	}
}
