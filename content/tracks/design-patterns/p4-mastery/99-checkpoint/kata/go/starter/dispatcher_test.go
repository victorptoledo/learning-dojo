// Characterisation tests: they pin today's behaviour of Dispatcher, so they pass before and
// after the refactoring. Keep them green after every small step.
package notify_test

import (
	"slices"
	"testing"

	"dojo/notify"
)

func TestEmailGoesOutAtAnyHourForFree(t *testing.T) {
	d := notify.NewDispatcher()
	if sent, err := d.Send("email", "ana", "Your invoice is ready", 23); !sent || err != nil {
		t.Fatalf("got %v, %v", sent, err)
	}
	if !slices.Equal(d.Sent(), []string{"EMAIL ana: Your invoice is ready"}) || d.CostCents() != 0 {
		t.Errorf("sent %q, cost %d", d.Sent(), d.CostCents())
	}
}

func TestSmsAndPushWaitForTheMorning(t *testing.T) {
	d := notify.NewDispatcher()
	if sent, _ := d.Send("sms", "bo", "Code 1234", 23); sent {
		t.Errorf("an SMS at 23:00 should wait")
	}
	if sent, _ := d.Send("push", "bo", "New message", 6); sent {
		t.Errorf("a push at 06:00 should wait")
	}
	want := []string{"SMS bo: Code 1234", "PUSH bo: New message"}
	if !slices.Equal(d.Held(), want) {
		t.Errorf("held %q", d.Held())
	}
	if n, _ := d.ReleaseHeld(5); n != 0 {
		t.Errorf("released %d at 05:00", n)
	}
	if n, _ := d.ReleaseHeld(9); n != 2 {
		t.Errorf("released %d at 09:00", n)
	}
	if !slices.Equal(d.Sent(), want) || d.CostCents() != 6 {
		t.Errorf("sent %q, cost %d", d.Sent(), d.CostCents())
	}
}

func TestUnknownChannelsAreRefused(t *testing.T) {
	if _, err := notify.NewDispatcher().Send("fax", "cy", "hi", 10); err == nil || err.Error() != "unknown channel: fax" {
		t.Errorf("got %v", err)
	}
}
