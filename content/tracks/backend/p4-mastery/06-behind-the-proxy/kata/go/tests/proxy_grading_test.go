package proxy_test

import (
	"errors"
	"fmt"
	"net/http/httptest"
	"net/netip"
	"slices"
	"strings"
	"testing"
	"time"

	"dojo/proxy"
)

const db = "postgres://shop:s3cret@db.internal:5432/shop"

func network(t *testing.T, text string) netip.Prefix {
	t.Helper()
	parsed, err := proxy.ParseNetwork(text)
	if err != nil {
		t.Fatalf("ParseNetwork(%q): %v", text, err)
	}
	return parsed
}

func TestANetworkContainsItsAddresses(t *testing.T) {
	for _, test := range []struct {
		network, ip string
		want        bool
	}{
		{"10.1.0.0/16", "10.1.0.0", true},
		{"10.1.0.0/16", "10.1.255.254", true},
		{"10.1.0.0/16", "10.2.0.1", false},
		{"10.1.0.0/16", "9.1.0.1", false},
		{"172.16.0.9", "172.16.0.9", true},
		{"172.16.0.9", "172.16.0.10", false},
		{"0.0.0.0/0", "255.255.255.255", true},
		{"8.8.8.8/32", "8.8.8.9", false},
		{"128.0.0.0/1", "200.1.1.1", true},
		{"128.0.0.0/1", "127.255.255.255", false},
		{"0.0.0.0/0", "unknown", false},
		{"0.0.0.0/0", "::1", false},
		{"0.0.0.0/0", "1.2.3", false},
	} {
		if got := proxy.Trusted([]netip.Prefix{network(t, test.network)}, test.ip); got != test.want {
			t.Errorf("%s in %s: %t, want %t", test.ip, test.network, got, test.want)
		}
	}
}

func TestHostBitsAreCleared(t *testing.T) {
	if a, b := network(t, "192.168.1.77/24"), network(t, "192.168.1.0/24"); a != b {
		t.Errorf("%v is not %v", a, b)
	}
}

func TestInvalidNetworksAreRejected(t *testing.T) {
	for _, text := range []string{
		"10.0.0.0/33", "10.0.0/8", "256.0.0.1", "10.0.0.0/", "fe80::1", "fe80::/10", "proxy", "10.0.0.0/8/1",
	} {
		if got, err := proxy.ParseNetwork(text); err == nil {
			t.Errorf("ParseNetwork(%q) = %v, want an error", text, got)
		}
	}
}

// load reads settings from names and values, with a good DATABASE_URL.
func load(variables ...string) (proxy.Settings, error) {
	env := map[string]string{"DATABASE_URL": db}
	for pair := range slices.Chunk(variables, 2) {
		env[pair[0]] = pair[1]
	}
	return proxy.LoadSettings(func(name string) string { return env[name] })
}

func mustLoad(t *testing.T, variables ...string) proxy.Settings {
	t.Helper()
	settings, err := load(variables...)
	if err != nil {
		t.Fatal(err)
	}
	return settings
}

func wantProblems(t *testing.T, err error, want ...string) {
	t.Helper()
	problem, ok := errors.AsType[*proxy.ConfigError](err)
	if !ok {
		t.Errorf("error %v, want a *ConfigError", err)
	} else if !slices.Equal(problem.Problems, want) {
		t.Errorf("problems:\n got %q\nwant %q", problem.Problems, want)
	}
}

func TestReadsEverySetting(t *testing.T) {
	got := mustLoad(t, "PORT", "9090", "LOG_LEVEL", "warn",
		"TRUSTED_PROXIES", " 10.0.0.0/8 , ,192.168.0.1", "SHUTDOWN_GRACE_SECONDS", "45")
	if got.Port != 9090 || got.DatabaseURL != db || got.LogLevel != "WARN" || got.ShutdownGrace != 45*time.Second {
		t.Errorf("settings: %v", got)
	}
	want := []netip.Prefix{network(t, "10.0.0.0/8"), network(t, "192.168.0.1/32")}
	if !slices.Equal(got.TrustedProxies, want) {
		t.Errorf("trusted proxies %v, want %v", got.TrustedProxies, want)
	}
}

func TestDefaultsAndBlankValues(t *testing.T) {
	got := mustLoad(t, "PORT", "", "LOG_LEVEL", "  ")
	if got.Port != 8080 || got.LogLevel != "INFO" || len(got.TrustedProxies) != 0 || got.ShutdownGrace != 20*time.Second {
		t.Errorf("settings: %v", got)
	}
}

func TestTheDatabaseURLIsRequired(t *testing.T) {
	_, err := load("DATABASE_URL", "")
	wantProblems(t, err, "DATABASE_URL is required")
	_, err = load("DATABASE_URL", "mysql://db/shop")
	wantProblems(t, err, "DATABASE_URL must be a postgres:// or postgresql:// URL")
	if got := mustLoad(t, "DATABASE_URL", "postgresql://db/shop").DatabaseURL; got != "postgresql://db/shop" {
		t.Errorf("database URL %q", got)
	}
}

func TestABadPortIsAProblem(t *testing.T) {
	for _, port := range []string{"0", "65536", "http", "80.5"} {
		_, err := load("PORT", port)
		wantProblems(t, err, fmt.Sprintf("PORT must be a number from 1 to 65535, got %q", port))
	}
}

func TestTheLimitsAreValid(t *testing.T) {
	if low, high := mustLoad(t, "PORT", "1").Port, mustLoad(t, "PORT", "65535").Port; low != 1 || high != 65535 {
		t.Errorf("ports %d and %d, want 1 and 65535", low, high)
	}
	if grace := mustLoad(t, "SHUTDOWN_GRACE_SECONDS", "0").ShutdownGrace; grace != 0 {
		t.Errorf("grace %v, want 0", grace)
	}
}

func TestEveryProblemIsReportedAtOnceInOrder(t *testing.T) {
	_, err := load("DATABASE_URL", "", "PORT", "-1", "LOG_LEVEL", "verbose",
		"TRUSTED_PROXIES", "10.0.0.0/8, lb, 300.1.1.1", "SHUTDOWN_GRACE_SECONDS", "600")
	wantProblems(t, err,
		`PORT must be a number from 1 to 65535, got "-1"`,
		"DATABASE_URL is required",
		`LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got "verbose"`,
		`TRUSTED_PROXIES has an invalid entry "lb"`,
		`TRUSTED_PROXIES has an invalid entry "300.1.1.1"`,
		`SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got "600"`)
}

func TestTheDescriptionHidesThePassword(t *testing.T) {
	for _, password := range []string{"s3cret", "s3@cret"} {
		settings := mustLoad(t, "DATABASE_URL", strings.Replace(db, "s3cret", password, 1))
		for _, text := range []string{fmt.Sprint(settings), fmt.Sprintf("%+v", &settings)} {
			if !strings.Contains(text, "postgres://shop:***@db.internal:5432/shop") || strings.Contains(text, "cret") {
				t.Errorf("the description is %s", text)
			}
		}
	}
}

func TestAURLWithoutAPasswordIsShownAsItIs(t *testing.T) {
	url := "postgres://shop@db:5432/shop"
	if text := fmt.Sprint(mustLoad(t, "DATABASE_URL", url)); !strings.Contains(text, url) {
		t.Errorf("the description is %s", text)
	}
}

// resolve asks for the client of a request with these header names and values.
func resolve(t *testing.T, remote, host string, headers ...string) proxy.ClientInfo {
	t.Helper()
	r := httptest.NewRequest("GET", "/", nil)
	r.RemoteAddr = remote + ":49152"
	r.Host = host
	for pair := range slices.Chunk(headers, 2) {
		r.Header.Add(pair[0], pair[1])
	}
	return proxy.Resolve(r, []netip.Prefix{network(t, "10.0.0.0/8"), network(t, "192.168.1.10")})
}

func wantClient(t *testing.T, got proxy.ClientInfo, ip, scheme, host string) {
	t.Helper()
	if want := (proxy.ClientInfo{IP: ip, Scheme: scheme, Host: host}); got != want {
		t.Errorf("client %+v, want %+v", got, want)
	}
}

func TestADirectClientCannotFakeItsAddress(t *testing.T) {
	got := resolve(t, "198.51.100.4", "shop.example.com", "X-Forwarded-For", "1.2.3.4",
		"X-Forwarded-Proto", "https", "X-Forwarded-Host", "evil.example")
	wantClient(t, got, "198.51.100.4", "http", "shop.example.com")
}

func TestTheChainIsWalkedFromTheRight(t *testing.T) {
	for forwarded, want := range map[string]string{
		"1.2.3.4, 203.0.113.9, 192.168.1.10, 10.4.4.4": "203.0.113.9", // several proxies
		"10.9.9.9, 203.0.113.9":                        "203.0.113.9", // a spoofed entry on the left
		"10.3.3.3, 192.168.1.10":                       "10.3.3.3",    // all trusted
		"":                                             "10.0.0.2",
	} {
		if got := resolve(t, "10.0.0.2", "", "X-Forwarded-For", forwarded).IP; got != want {
			t.Errorf("X-Forwarded-For %q: %s, want %s", forwarded, got, want)
		}
	}
}

func TestSeveralHeaderLines(t *testing.T) {
	got := resolve(t, "10.0.0.2", "api.shop.example.com",
		"X-Forwarded-For", "198.51.100.1", "X-Forwarded-For", " 10.1.1.1 ,")
	wantClient(t, got, "198.51.100.1", "http", "api.shop.example.com")
}

func TestTheSchemeAndTheHostComeFromTheNearestProxy(t *testing.T) {
	got := resolve(t, "10.0.0.2", "internal:8080", "X-Forwarded-For", "203.0.113.9",
		"X-Forwarded-Proto", "http, HTTPS", "X-Forwarded-Host", "old.example, shop.example.com")
	wantClient(t, got, "203.0.113.9", "https", "shop.example.com")
}

func TestAnOddSchemeFallsBackToHTTP(t *testing.T) {
	got := resolve(t, "10.0.0.2", "", "X-Forwarded-For", "203.0.113.9", "X-Forwarded-Proto", "gopher")
	wantClient(t, got, "203.0.113.9", "http", "")
}

func TestWithoutTrustedProxiesNothingIsForwarded(t *testing.T) {
	r := httptest.NewRequest("GET", "/", nil)
	r.RemoteAddr = "10.0.0.2:49152"
	r.Header.Set("X-Forwarded-For", "203.0.113.9")
	if got := proxy.Resolve(r, nil).IP; got != "10.0.0.2" {
		t.Errorf("client %s, want 10.0.0.2", got)
	}
}
