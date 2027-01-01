package links

// Shortener has the rules of short links, with the links in memory.
type Shortener struct {
	// TODO: the links, and what protects them from concurrent requests.
}

func NewShortener() *Shortener {
	return &Shortener{}
}

// Create stores a new link, with a random code when none is given.
func (s *Shortener) Create(request NewLink) (Link, error) {
	panic("TODO: check the url and the code, and store the link")
}

// Follow counts one click and returns the target url.
func (s *Shortener) Follow(code string) (string, error) {
	panic("TODO: count the click without losing any")
}

func (s *Shortener) Find(code string) (Link, error) {
	panic("TODO: the link, or ErrNotFound")
}

// Top returns the most clicked links first; ties by code.
func (s *Shortener) Top(limit int) []Link {
	panic("TODO: sort the links")
}
