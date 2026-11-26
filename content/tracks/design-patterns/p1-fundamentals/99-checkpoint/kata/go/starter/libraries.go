package notify

// LegacySmsGateway is the telecom operator's client library. You cannot change it. Numbers
// are digits only ("351912345678", no "+" or spaces), bodies are at most 160 characters, and a
// failed send returns false instead of an error.
type LegacySmsGateway struct{}

// SendSms sends body to digits.
func (LegacySmsGateway) SendSms(digits, body string) bool {
	for _, r := range digits {
		if r < '0' || r > '9' {
			return false
		}
	}
	return len(digits) > 0 && len(body) <= 160
}

// Mailer is the mail library's interface. You cannot change it.
type Mailer interface {
	Send(address, subject, body string)
}
