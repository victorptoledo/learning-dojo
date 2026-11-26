package notify_test

import (
	"errors"
	"go/ast"
	"go/token"
	"os"
	"reflect"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/notify"
)

// handClock is a clock the test moves by hand.
type handClock struct{ now time.Time }

func newHandClock() *handClock {
	return &handClock{now: time.Date(2026, 5, 1, 9, 0, 0, 0, time.UTC)}
}

func (c *handClock) Now() time.Time           { return c.now }
func (c *handClock) Advance(by time.Duration) { c.now = c.now.Add(by) }

type gradingOperator struct {
	notify.LegacySmsGateway
	sent []string
	down bool
}

func (o *gradingOperator) SendSms(digits, body string) bool {
	o.sent = append(o.sent, digits+":"+body)
	return !o.down && o.LegacySmsGateway.SendSms(digits, body)
}

type gradingMailbox struct {
	show  func(address, subject, body string) string
	mails []string
}

func (m *gradingMailbox) Send(address, subject, body string) {
	m.mails = append(m.mails, m.show(address, subject, body))
}

func msg(channel, to, text string) notify.Message {
	return notify.Message{Channel: channel, To: to, Text: text}
}

func dedup(t *testing.T, inner notify.Channel, clock func() time.Time, window time.Duration) notify.Channel {
	t.Helper()
	channel, err := notify.NewDeduplicatingChannel(inner, clock, window)
	if err != nil {
		t.Fatalf("NewDeduplicatingChannel failed: %v", err)
	}
	return channel
}

func TestSMSNumbersAreCleanedAndLongTextsCut(t *testing.T) {
	operator := &gradingOperator{}
	sms := notify.NewSmsChannel(operator)
	_ = sms.Deliver(msg("sms", "+44 20 7946 0000", strings.Repeat("a", 160)))
	_ = sms.Deliver(msg("sms", "351912345678", strings.Repeat("b", 161)))
	want := []string{"442079460000:" + strings.Repeat("a", 160), "351912345678:" + strings.Repeat("b", 157) + "..."}
	if !slices.Equal(operator.sent, want) {
		t.Errorf("sent %v", operator.sent)
	}
}

func TestAFailedSMSBecomesAnError(t *testing.T) {
	operator := &gradingOperator{down: true}
	err := notify.NewSmsChannel(operator).Deliver(msg("sms", "+1 555", "hi"))
	if !errors.Is(err, notify.ErrDelivery) || !strings.HasPrefix(err.Error(), "sms to +1 555 failed") {
		t.Errorf("got %v, want an error starting with \"sms to +1 555 failed\" that wraps ErrDelivery", err)
	}
}

func TestEmailSplitsSubjectAndBody(t *testing.T) {
	box := &gradingMailbox{show: func(a, s, b string) string { return a + "|" + s + "|" + b }}
	email := notify.NewEmailChannel(box)
	_ = email.Deliver(msg("email", "a@x.org", "Only a subject"))
	_ = email.Deliver(msg("email", "b@x.org", "Subject\nline one\nline two"))
	if !slices.Equal(box.mails, []string{"a@x.org|Only a subject|", "b@x.org|Subject|line one\nline two"}) {
		t.Errorf("mails %q", box.mails)
	}
}

func TestDuplicatesAreDroppedOnlyInsideTheWindow(t *testing.T) {
	clock := newHandClock()
	var delivered []notify.Message
	channel := dedup(t, notify.ChannelFunc(func(m notify.Message) error {
		delivered = append(delivered, m)
		return nil
	}), clock.Now, 10*time.Minute)
	hello := msg("push", "dev-1", "hello")
	_ = channel.Deliver(hello)
	clock.Advance(9 * time.Minute)
	_ = channel.Deliver(hello)
	_ = channel.Deliver(msg("push", "dev-2", "hello"))
	_ = channel.Deliver(msg("push", "dev-1", "hello again"))
	clock.Advance(time.Minute)
	_ = channel.Deliver(hello)
	want := []notify.Message{hello, msg("push", "dev-2", "hello"), msg("push", "dev-1", "hello again"), hello}
	if !slices.Equal(delivered, want) {
		t.Errorf("delivered %v", delivered)
	}
	if _, err := notify.NewDeduplicatingChannel(channel, clock.Now, 0); err == nil {
		t.Errorf("a zero window should be refused")
	}
}

func TestAFailedDeliveryIsNotRemembered(t *testing.T) {
	clock := newHandClock()
	attempts := 0
	channel := dedup(t, notify.ChannelFunc(func(notify.Message) error {
		attempts++
		if attempts == 1 {
			return notify.ErrDelivery
		}
		return nil
	}), clock.Now, 10*time.Minute)
	message := msg("sms", "1", "x")
	if err := channel.Deliver(message); !errors.Is(err, notify.ErrDelivery) {
		t.Errorf("the first delivery should fail, got %v", err)
	}
	_ = channel.Deliver(message)
	_ = channel.Deliver(message)
	if attempts != 2 {
		t.Errorf("attempts = %d: the retry after a failure goes through, the duplicate after it does not", attempts)
	}
}

func TestNewChannelsPlugInWithoutChangingTheNotifier(t *testing.T) {
	var pushed []notify.Message
	notifier := notify.NewNotifier(map[string]notify.Channel{"push": notify.ChannelFunc(func(m notify.Message) error {
		pushed = append(pushed, m)
		return nil
	})})
	if err := notifier.Send(msg("push", "dev", "hi")); err != nil || !slices.Equal(pushed, []notify.Message{msg("push", "dev", "hi")}) {
		t.Errorf("pushed %v, %v", pushed, err)
	}
	if got := notifier.Channels(); !slices.Equal(got, []string{"push"}) {
		t.Errorf("Channels() = %v", got)
	}
	if err := notifier.Send(msg("sms", "1", "x")); err == nil || err.Error() != "unknown channel: sms" {
		t.Errorf("got %v, want unknown channel: sms", err)
	}
}

func TestTheStandardWiringBehavesLikeTheOldNotifier(t *testing.T) {
	clock := newHandClock()
	operator := &gradingOperator{}
	box := &gradingMailbox{show: func(a, s, _ string) string { return a + "|" + s }}
	notifier := notify.Standard(operator, box, clock.Now)
	if got := notifier.Channels(); !slices.Equal(got, []string{"email", "sms"}) {
		t.Errorf("Channels() = %v", got)
	}
	sms := msg("sms", "+351 91", "code 1")
	_ = notifier.Send(sms)
	_ = notifier.Send(sms)
	_ = notifier.Send(msg("email", "a@x.org", "code 1"))
	_ = notifier.Send(msg("email", "a@x.org", "code 1"))
	clock.Advance(10 * time.Minute)
	_ = notifier.Send(sms)
	if !slices.Equal(operator.sent, []string{"35191:code 1", "35191:code 1"}) {
		t.Errorf("sms sent %v", operator.sent)
	}
	if !slices.Equal(box.mails, []string{"a@x.org|code 1"}) {
		t.Errorf("mails %v", box.mails)
	}
}

func TestStructureRoutingSendingAndSuppressingLiveInSeparateTypes(t *testing.T) {
	if reflect.TypeFor[notify.Channel]().Kind() != reflect.Interface {
		t.Fatalf("Channel must be an interface")
	}
	clock := newHandClock()
	channels := map[string]any{
		"SmsChannel":   notify.NewSmsChannel(&gradingOperator{}),
		"EmailChannel": notify.NewEmailChannel(&gradingMailbox{}),
		"Dedup":        dedup(t, notify.ChannelFunc(func(notify.Message) error { return nil }), clock.Now, time.Minute),
	}
	for name, channel := range channels {
		if _, ok := channel.(notify.Channel); !ok {
			t.Errorf("%s must implement Channel", name)
		}
	}
	if typ := reflect.TypeFor[notify.Notifier](); typ.NumField() != 1 || typ.Field(0).Type.Kind() != reflect.Map {
		t.Errorf("Notifier should hold only its map of channels")
	}
	file := source(t, "notifier.go")
	bad := count(file, func(n ast.Node) bool {
		switch e := n.(type) {
		case *ast.SwitchStmt:
			return true
		case *ast.BinaryExpr:
			lit, isLit := e.Y.(*ast.BasicLit)
			return (e.Op == token.EQL || e.Op == token.NEQ) && isLit && lit.Kind == token.STRING
		case *ast.SelectorExpr:
			return e.Sel.Name == "Sub" || e.Sel.Name == "Before" || e.Sel.Name == "After"
		}
		return false
	})
	if bad > 0 {
		t.Errorf("Notifier should only look the channel up: no switch, string comparison or time arithmetic (%d found)", bad)
	}
	for _, call := range calls(file) {
		if strings.HasSuffix(call, ".SendSms") || strings.HasSuffix(call, "mailer.Send") || call == "clock" || strings.HasSuffix(call, ".clock") {
			t.Errorf("Notifier should hand the message to a channel, not %s", call)
		}
	}
	if !contains(structFields(t, source(t, "dedup.go"), "DeduplicatingChannel"), "Channel") {
		t.Errorf("DeduplicatingChannel should wrap another Channel")
	}
	entries, _ := os.ReadDir(".")
	for _, entry := range entries {
		name := entry.Name()
		if !strings.HasSuffix(name, ".go") || strings.HasSuffix(name, "_test.go") || name == "sms.go" || name == "libraries.go" {
			continue
		}
		for _, call := range calls(source(t, name)) {
			if strings.HasSuffix(call, ".SendSms") {
				t.Errorf("only SmsChannel may call the operator library: %s", name)
			}
		}
	}
}
