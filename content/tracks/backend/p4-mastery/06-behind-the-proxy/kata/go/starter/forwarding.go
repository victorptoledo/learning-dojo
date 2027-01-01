package proxy

import (
	"net/http"
	"net/netip"
)

// Resolve returns the client of a request, and believes the X-Forwarded headers only when they come
// from a trusted proxy.
func Resolve(r *http.Request, trusted []netip.Prefix) ClientInfo {
	panic("todo find the client")
}
