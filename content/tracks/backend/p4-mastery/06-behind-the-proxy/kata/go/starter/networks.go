package proxy

import (
	"net/netip"
)

// ParseNetwork returns the IPv4 network, with its host bits cleared. A bare address is a /32.
func ParseNetwork(text string) (netip.Prefix, error) {
	panic("todo parse the network, and refuse anything that is not one")
}

// Trusted reports whether one of the networks has this address. Anything that is not an IPv4
// address is not trusted.
func Trusted(networks []netip.Prefix, ip string) bool {
	panic("todo look for the address in every network")
}
