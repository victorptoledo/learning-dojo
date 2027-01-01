package proxy

import (
	"cmp"
	"net"
	"net/http"
	"net/netip"
	"slices"
	"strings"
)

// Resolve returns the client of a request, and believes the X-Forwarded headers only when they come
// from a trusted proxy.
func Resolve(r *http.Request, trusted []netip.Prefix) ClientInfo {
	remote, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		remote = r.RemoteAddr
	}
	client := ClientInfo{IP: remote, Scheme: "http", Host: r.Host}
	if !Trusted(trusted, remote) {
		return client
	}
	chain := append(splitValues(r.Header.Values("X-Forwarded-For")...), remote)
	client.IP = chain[0]
	for _, ip := range slices.Backward(chain) {
		if !Trusted(trusted, ip) {
			client.IP = ip
			break
		}
	}
	if strings.EqualFold(last(r.Header.Values("X-Forwarded-Proto")), "https") {
		client.Scheme = "https"
	}
	client.Host = cmp.Or(last(r.Header.Values("X-Forwarded-Host")), r.Host)
	// ... then walk X-Forwarded-For plus the remote address from the right
	return client
}

// splitValues returns the comma-separated values of all lines, trimmed, without the empty ones.
func splitValues(lines ...string) []string {
	var values []string
	for _, line := range lines {
		for value := range strings.SplitSeq(line, ",") {
			if value = strings.TrimSpace(value); value != "" {
				values = append(values, value)
			}
		}
	}
	return values
}

// last returns the value of the nearest proxy, or "".
func last(lines []string) string {
	values := splitValues(lines...)
	if len(values) == 0 {
		return ""
	}
	return values[len(values)-1]
}
