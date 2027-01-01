// Package kernel is the core of a microkernel architecture.
package kernel

// Plugin is an extension the kernel loads. Plugins share services, never references to each other.
type Plugin interface {
	ID() string
	// Requires lists the ids of the plugins that must start before this one.
	Requires() []string
	Start(*Context) error
}

// State says what became of a plugin.
type State string

const (
	Started State = "started" // Start returned nil
	Failed  State = "failed"  // Start returned an error
	Skipped State = "skipped" // never started: a plugin it requires is missing, failed or was skipped
)

// Result is the state of one plugin.
type Result struct {
	ID    string
	State State
}
