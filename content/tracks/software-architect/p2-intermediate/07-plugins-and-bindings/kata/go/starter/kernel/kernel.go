package kernel

// Kernel registers plugins and starts them.
type Kernel struct {
	// TODO: the plugins in registration order, and the services by type (reflect.Type)
}

func New() *Kernel {
	return &Kernel{}
}

func (k *Kernel) Register(plugin Plugin) error {
	panic("todo register the plugin")
}

func (k *Kernel) Start() ([]Result, error) {
	panic("todo start the plugins in dependency order")
}

// Context is what the kernel offers a starting plugin: a registry of services.
type Context struct {
	// TODO: what the plugin has provided so far, and the kernel's services
}

// Provide registers a service under the type T.
func Provide[T any](context *Context, service T) error {
	panic("todo provide the service")
}

// Lookup finds the service of type T.
func Lookup[T any](context *Context) (T, bool) {
	panic("todo look the service up")
}

// Service finds the service of type T from outside the plugins.
func Service[T any](k *Kernel) (T, bool) {
	panic("todo look the service up")
}
