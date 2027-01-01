package proxy

import (
	"cmp"
	"fmt"
	"net/netip"
	"regexp"
	"slices"
	"strconv"
	"strings"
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

var (
	levels = []string{"DEBUG", "INFO", "WARN", "ERROR"}
	// password matches up to the last @ before the path: [^/]* is greedy.
	password = regexp.MustCompile(`(://[^:/@]*:)[^/]*@`)
)

// String shows the settings without the database password, so that they are safe to log.
func (s Settings) String() string {
	url := password.ReplaceAllString(s.DatabaseURL, "${1}***@")
	return fmt.Sprintf("{port=%d database=%s level=%s grace=%s}", s.Port, url, s.LogLevel, s.ShutdownGrace)
}

// LoadSettings reads the variables with a function such as os.Getenv. The error is one *ConfigError
// with every problem.
func LoadSettings(getenv func(string) string) (Settings, error) {
	var problems []string
	report := func(format string, args ...any) { problems = append(problems, fmt.Sprintf(format, args...)) }
	read := func(name string) string { return strings.TrimSpace(getenv(name)) }
	number := func(name string, fallback, low, high int) int {
		text := read(name)
		if text == "" {
			return fallback
		}
		value, err := strconv.Atoi(text)
		if err != nil || value < low || value > high {
			report(`%s must be a number from %d to %d, got "%s"`, name, low, high, text)
		}
		return value
	}

	settings := Settings{Port: number("PORT", 8080, 1, 65535), DatabaseURL: read("DATABASE_URL")}
	if settings.DatabaseURL == "" {
		report("DATABASE_URL is required")
	} else if !strings.HasPrefix(settings.DatabaseURL, "postgres://") &&
		!strings.HasPrefix(settings.DatabaseURL, "postgresql://") {
		report("DATABASE_URL must be a postgres:// or postgresql:// URL")
	}
	level := cmp.Or(read("LOG_LEVEL"), "INFO")
	settings.LogLevel = strings.ToUpper(level)
	if !slices.Contains(levels, settings.LogLevel) {
		report(`LOG_LEVEL must be one of %s, got "%s"`, strings.Join(levels, ", "), level)
	}
	for _, entry := range splitValues(read("TRUSTED_PROXIES")) {
		network, err := ParseNetwork(entry)
		if err != nil {
			report(`TRUSTED_PROXIES has an invalid entry "%s"`, entry)
			continue
		}
		settings.TrustedProxies = append(settings.TrustedProxies, network)
	}
	settings.ShutdownGrace = time.Duration(number("SHUTDOWN_GRACE_SECONDS", 20, 0, 300)) * time.Second
	if len(problems) > 0 {
		return Settings{}, &ConfigError{problems}
	}
	return settings, nil
}
