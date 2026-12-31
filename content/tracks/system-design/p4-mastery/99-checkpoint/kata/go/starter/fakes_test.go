package cells_test

import (
	"errors"
	"strings"

	"dojo/cells"
)

// fakeCell can be down, fail its health check, or crash on a poison request.
type fakeCell struct {
	name            string
	down, failsPing bool
	pings, handled  int
}

func (c *fakeCell) Handle(request cells.Request) (string, error) {
	c.handled++
	c.down = c.down || strings.Contains(request.Body, "poison")
	if c.down {
		return "", errors.New(c.name + " cannot serve")
	}
	return c.name + ":" + request.Body, nil
}

func (c *fakeCell) Ping() error {
	c.pings++
	if c.down || c.failsPing {
		return errors.New(c.name + " is not healthy")
	}
	return nil
}

// fakeControlPlane publishes whatever the test sets, and counts the calls. Without a map, it is
// down.
type fakeControlPlane struct {
	next  *cells.CellMap
	calls int
}

func (c *fakeControlPlane) Latest() (cells.CellMap, error) {
	c.calls++
	if c.next == nil {
		return cells.CellMap{}, errors.New("the control plane is down")
	}
	return *c.next, nil
}
