// Package shortener is a URL shortener whose links are kept in an append-only file.
package shortener

import (
	"bytes"
	"crypto/rand"
	"encoding/json"
	"errors"
	"fmt"
	"maps"
	"math/big"
	"net/http"
	"net/url"
	"os"
	"slices"
	"strings"
	"sync"
)

const (
	codeLength = 7
	maxURL     = 2048
	alphabet   = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
)

type record struct {
	Code string `json:"code"`
	URL  string `json:"url"`
}

// Service answers the HTTP API and keeps every link in its data file.
type Service struct {
	baseURL string
	mu      sync.RWMutex
	file    *os.File
	byCode  map[string]string
	byURL   map[string]string

	redirects int
	byStatus  map[int]int
}

// Open loads the links kept in dataFile, creating the file when it does not exist.
func Open(dataFile, baseURL string) (*Service, error) {
	s := &Service{
		baseURL:  strings.TrimRight(baseURL, "/"),
		byCode:   map[string]string{},
		byURL:    map[string]string{},
		byStatus: map[int]int{},
	}
	data, err := os.ReadFile(dataFile)
	if err != nil && !errors.Is(err, os.ErrNotExist) {
		return nil, err
	}
	// A last line without a line end was never confirmed: drop it.
	complete := data
	if end := bytes.LastIndexByte(data, '\n'); end+1 != len(data) {
		complete = data[:end+1]
		if err := os.Truncate(dataFile, int64(end+1)); err != nil {
			return nil, err
		}
	}
	for number, line := range bytes.Split(complete, []byte("\n")) {
		if len(bytes.TrimSpace(line)) == 0 {
			continue
		}
		var r record
		if err := json.Unmarshal(line, &r); err != nil || r.Code == "" || r.URL == "" {
			return nil, fmt.Errorf("%s: line %d is not a link", dataFile, number+1)
		}
		s.byCode[r.Code] = r.URL
		s.byURL[r.URL] = r.Code
	}
	s.file, err = os.OpenFile(dataFile, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o600)
	if err != nil {
		return nil, err
	}
	return s, nil
}

// Close closes the data file.
func (s *Service) Close() error {
	s.mu.Lock()
	defer s.mu.Unlock()
	return s.file.Close()
}

// statusWriter remembers the status code a handler wrote.
type statusWriter struct {
	http.ResponseWriter
	status int
}

func (w *statusWriter) WriteHeader(status int) {
	w.status = status
	w.ResponseWriter.WriteHeader(status)
}

func (s *Service) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path == "/metrics" && r.Method == http.MethodGet {
		s.metrics(w)
		return
	}
	recorder := &statusWriter{ResponseWriter: w, status: http.StatusOK}
	s.route(recorder, r)
	s.mu.Lock()
	s.byStatus[recorder.status]++
	if recorder.status == http.StatusMovedPermanently {
		s.redirects++
	}
	s.mu.Unlock()
}

// metrics writes the counters in the Prometheus text format.
func (s *Service) metrics(w http.ResponseWriter) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	w.Header().Set("Content-Type", "text/plain; version=0.0.4")
	fmt.Fprintf(w, "# TYPE shortener_links gauge\nshortener_links %d\n", len(s.byCode))
	fmt.Fprintf(w, "# TYPE shortener_redirects_total counter\nshortener_redirects_total %d\n", s.redirects)
	fmt.Fprintln(w, "# TYPE shortener_requests_total counter")
	statuses := slices.Sorted(maps.Keys(s.byStatus))
	for _, status := range statuses {
		fmt.Fprintf(w, "shortener_requests_total{status=\"%d\"} %d\n", status, s.byStatus[status])
	}
}

func (s *Service) route(w http.ResponseWriter, r *http.Request) {
	switch {
	case r.URL.Path == "/links":
		if r.Method != http.MethodPost {
			w.Header().Set("Allow", http.MethodPost)
			writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "use POST"})
			return
		}
		s.create(w, r)
	case r.URL.Path == "/healthz" && r.Method == http.MethodGet:
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	case r.Method == http.MethodGet && !strings.Contains(r.URL.Path[1:], "/"):
		s.mu.RLock()
		target, ok := s.byCode[r.URL.Path[1:]]
		s.mu.RUnlock()
		if !ok {
			http.NotFound(w, r)
			return
		}
		http.Redirect(w, r, target, http.StatusMovedPermanently)
	default:
		http.NotFound(w, r)
	}
}

func (s *Service) create(w http.ResponseWriter, r *http.Request) {
	var body struct {
		URL string `json:"url"`
	}
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<16)).Decode(&body); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "the body must be {\"url\": \"...\"}"})
		return
	}
	if !valid(body.URL) {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "url must be an absolute http or https URL"})
		return
	}
	s.mu.Lock()
	code, known := s.byURL[body.URL]
	if !known {
		var err error
		if code, err = s.newCode(); err == nil {
			err = s.append(record{Code: code, URL: body.URL})
		}
		if err != nil {
			s.mu.Unlock()
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "the link was not saved"})
			return
		}
		s.byCode[code] = body.URL
		s.byURL[body.URL] = code
	}
	s.mu.Unlock()
	short := s.baseURL + "/" + code
	status := http.StatusOK
	if !known {
		status = http.StatusCreated
		w.Header().Set("Location", short)
	}
	writeJSON(w, status, map[string]string{"code": code, "url": body.URL, "short_url": short})
}

// newCode returns an unused code; the caller holds the write lock.
func (s *Service) newCode() (string, error) {
	for {
		var b strings.Builder
		for range codeLength {
			n, err := rand.Int(rand.Reader, big.NewInt(int64(len(alphabet))))
			if err != nil {
				return "", err
			}
			b.WriteByte(alphabet[n.Int64()])
		}
		if _, taken := s.byCode[b.String()]; !taken {
			return b.String(), nil
		}
	}
}

// append writes one link to the data file and flushes it to disk.
func (s *Service) append(r record) error {
	line, err := json.Marshal(r)
	if err != nil {
		return err
	}
	if _, err := s.file.Write(append(line, '\n')); err != nil {
		return err
	}
	return s.file.Sync()
}

func valid(raw string) bool {
	if raw == "" || len(raw) > maxURL {
		return false
	}
	u, err := url.Parse(raw)
	return err == nil && (u.Scheme == "http" || u.Scheme == "https") && u.Host != ""
}

func writeJSON(w http.ResponseWriter, status int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(body)
}
