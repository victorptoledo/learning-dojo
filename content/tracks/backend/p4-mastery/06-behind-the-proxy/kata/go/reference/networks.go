package proxy

import (
	"fmt"
	"net/netip"
	"slices"
	"strings"
)

// ParseNetwork returns the IPv4 network, with its host bits cleared. A bare address is a /32.
func ParseNetwork(text string) (netip.Prefix, error) {
	if !strings.Contains(text, "/") {
		text += "/32"
	}
	network, err := netip.ParsePrefix(text)
	if err != nil {
		return netip.Prefix{}, err
	}
	if !network.Addr().Is4() {
		return netip.Prefix{}, fmt.Errorf("not an IPv4 network: %s", text)
	}
	return network.Masked(), nil
}

// Trusted reports whether one of the networks has this address. Anything that is not an IPv4
// address is not trusted.
func Trusted(networks []netip.Prefix, ip string) bool {
	address, err := netip.ParseAddr(ip)
	return err == nil && slices.ContainsFunc(networks, func(network netip.Prefix) bool {
		return network.Contains(address)
	})
}
