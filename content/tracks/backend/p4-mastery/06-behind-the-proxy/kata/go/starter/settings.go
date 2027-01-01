package proxy

import (
	"net/netip"
	"time"
)

// Settings is the configuration of the service, read once from the environment.
type Settings struct {
	Port           int
	DatabaseURL    string
	LogLevel       string
	TrustedProxies []netip.Prefix
	ShutdownGrace  time.Duration
}

// TODO: fmt.Sprint(settings) must not show the database password.

// LoadSettings reads the variables with a function such as os.Getenv. The error is one *ConfigError
// with every problem.
func LoadSettings(getenv func(string) string) (Settings, error) {
	panic("todo read and check every variable")
}
