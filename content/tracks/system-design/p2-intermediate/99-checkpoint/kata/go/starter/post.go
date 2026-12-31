package timeline

import (
	"time"
)

// Post has an id that grows with every post and the time of the service's clock.
type Post struct {
	ID     int
	Author string
	At     time.Time
}
