package notify

// Channel is one way of reaching people: the strategy the notifier picks by name. Deliver
// returns an error wrapping ErrDelivery when it fails.
type Channel interface {
	Deliver(message Message) error
}

// ChannelFunc lets a plain function be a Channel.
type ChannelFunc func(message Message) error

// Deliver calls f.
func (f ChannelFunc) Deliver(message Message) error {
	return f(message)
}
