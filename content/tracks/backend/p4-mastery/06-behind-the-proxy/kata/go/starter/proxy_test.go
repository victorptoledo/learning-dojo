package proxy_test

import (
	"net/http/httptest"
	"net/netip"
	"testing"

	"dojo/proxy"
)

func TestDefaultsApplyWhenOnlyTheDatabaseIsSet(t *testing.T) {
	env := map[string]string{"DATABASE_URL": "postgres://shop@db:5432/shop"}
	settings, err := proxy.LoadSettings(func(name string) string { return env[name] })
	if err != nil || settings.Port != 8080 || settings.LogLevel != "INFO" {
		t.Errorf("LoadSettings = %v, %v, want port 8080 and level INFO", settings, err)
	}
}

func TestTheClientIsTheAddressBeforeTheTrustedProxy(t *testing.T) {
	network, err := proxy.ParseNetwork("10.0.0.0/8")
	if err != nil {
		t.Fatal(err)
	}
	r := httptest.NewRequest("GET", "http://internal:8080/", nil)
	r.RemoteAddr = "10.0.0.5:49152"
	r.Header.Set("X-Forwarded-For", "203.0.113.7")
	r.Header.Set("X-Forwarded-Proto", "https")
	r.Header.Set("X-Forwarded-Host", "shop.example.com")
	want := proxy.ClientInfo{IP: "203.0.113.7", Scheme: "https", Host: "shop.example.com"}
	if got := proxy.Resolve(r, []netip.Prefix{network}); got != want {
		t.Errorf("Resolve = %+v, want %+v", got, want)
	}
}
