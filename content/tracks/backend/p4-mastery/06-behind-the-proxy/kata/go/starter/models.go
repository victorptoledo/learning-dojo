package proxy

import (
	"strings"
)

// ClientInfo is who really sent a request: the client's address, the scheme it used and the host it
// asked for.
type ClientInfo struct {
	IP, Scheme, Host string
}

// ConfigError has every configuration problem, so one restart fixes them all.
type ConfigError struct {
	Problems []string
}

func (e *ConfigError) Error() string { return strings.Join(e.Problems, "; ") }
