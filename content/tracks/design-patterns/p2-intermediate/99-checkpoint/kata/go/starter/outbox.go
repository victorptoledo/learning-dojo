// Package quotes prices quotes for the shop's customers.
package quotes

// AuditLog records every quote for the auditors.
type AuditLog struct{ entries []string }

// Record adds an entry.
func (a *AuditLog) Record(entry string) { a.entries = append(a.entries, entry) }

// Entries are the entries so far.
func (a *AuditLog) Entries() []string { return append([]string(nil), a.entries...) }

// SalesTeamMail tells the sales team about big quotes.
type SalesTeamMail struct{ outbox []string }

// Send mails text.
func (m *SalesTeamMail) Send(text string) { m.outbox = append(m.outbox, text) }

// Outbox is what was sent so far.
func (m *SalesTeamMail) Outbox() []string { return append([]string(nil), m.outbox...) }
