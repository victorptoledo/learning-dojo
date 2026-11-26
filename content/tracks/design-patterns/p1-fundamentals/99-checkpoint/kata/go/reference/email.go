package notify

import "strings"

// EmailChannel is an adapter: the first line of the text is the subject, the rest the body.
type EmailChannel struct {
	mailer Mailer
}

// NewEmailChannel sends through mailer.
func NewEmailChannel(mailer Mailer) *EmailChannel {
	return &EmailChannel{mailer: mailer}
}

// Deliver splits the subject from the body and mails the message.
func (c *EmailChannel) Deliver(message Message) error {
	subject, body, _ := strings.Cut(message.Text, "\n")
	c.mailer.Send(message.To, subject, body)
	return nil
}
