package links

import (
	"cmp"
	"crypto/rand"
	"fmt"
	"maps"
	"net/url"
	"regexp"
	"slices"
	"strings"
	"sync"
)

var validCode = regexp.MustCompile(`^[A-Za-z0-9-]{3,20}$`)

// Shortener has the rules of short links, with the links in memory.
type Shortener struct {
	mu    sync.Mutex
	links map[string]Link
}

func NewShortener() *Shortener {
	return &Shortener{links: map[string]Link{}}
}

// Create stores a new link, with a random code when none is given.
func (s *Shortener) Create(request NewLink) (Link, error) {
	target, err := validURL(request.URL)
	if err != nil {
		return Link{}, err
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	code := strings.TrimSpace(request.Code)
	if request.Code == "" {
		code = s.freeCode()
	}
	if !validCode.MatchString(code) {
		return Link{}, fmt.Errorf("%w: %s", ErrInvalidCode, code)
	}
	if _, taken := s.links[code]; taken {
		return Link{}, fmt.Errorf("%w: %s", ErrCodeTaken, code)
	}
	link := Link{Code: code, URL: target}
	s.links[code] = link
	return link, nil
}

// Follow counts one click and returns the target url.
func (s *Shortener) Follow(code string) (string, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	link, ok := s.links[code]
	if !ok {
		return "", fmt.Errorf("%w: %s", ErrNotFound, code)
	}
	link.Clicks++
	s.links[code] = link
	return link.URL, nil
}

func (s *Shortener) Find(code string) (Link, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	link, ok := s.links[code]
	if !ok {
		return Link{}, fmt.Errorf("%w: %s", ErrNotFound, code)
	}
	return link, nil
}

// Top returns the most clicked links first; ties by code.
func (s *Shortener) Top(limit int) []Link {
	s.mu.Lock()
	links := slices.Collect(maps.Values(s.links))
	s.mu.Unlock()
	slices.SortFunc(links, func(a, b Link) int {
		return cmp.Or(cmp.Compare(b.Clicks, a.Clicks), strings.Compare(a.Code, b.Code))
	})
	return links[:min(limit, len(links))]
}

// freeCode needs the lock.
func (s *Shortener) freeCode() string {
	for {
		code := rand.Text()[:7]
		if _, taken := s.links[code]; !taken {
			return code
		}
	}
}

func validURL(text string) (string, error) {
	target, err := url.Parse(strings.TrimSpace(text))
	if err != nil || (target.Scheme != "http" && target.Scheme != "https") || target.Hostname() == "" {
		return "", fmt.Errorf("%w: %s", ErrInvalidURL, text)
	}
	return target.String(), nil
}
