package links

import (
	"errors"
)

// Link is a short link: /Code redirects to URL.
type Link struct {
	Code   string `json:"code"`
	URL    string `json:"url"`
	Clicks int64  `json:"clicks"`
}

// NewLink is the body of POST /links: the target url, and an optional custom code.
type NewLink struct {
	URL  string `json:"url"`
	Code string `json:"code"`
}

// What can go wrong with a link. Wrap them to say which link: fmt.Errorf("%w: %s", ErrNotFound, code).
var (
	ErrInvalidURL  = errors.New("not an http(s) url")
	ErrInvalidCode = errors.New("codes are 3 to 20 letters, digits or dashes")
	ErrCodeTaken   = errors.New("the code is taken")
	ErrNotFound    = errors.New("no such link")
)
