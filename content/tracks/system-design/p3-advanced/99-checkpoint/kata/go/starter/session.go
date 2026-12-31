package replicated

// Token is what a session has seen of one partition: the epoch it saw it in and the log position.
type Token struct{ Epoch, Position int }

// Session is a client's session: one token per partition it has written to or read from.
type Session struct{ tokens map[int]Token }

// NewSession returns a session that has seen nothing.
func NewSession() *Session { return &Session{tokens: map[int]Token{}} }

// Token returns the token of a partition, and false if the session has not touched it yet.
func (s *Session) Token(partition int) (Token, bool) {
	token, found := s.tokens[partition]
	return token, found
}

// Advance replaces the token of a partition. The store decides what the new token is.
func (s *Session) Advance(partition int, token Token) { s.tokens[partition] = token }
