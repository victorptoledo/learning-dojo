package payments

import (
	"maps"
	"strings"
	"sync"
	"time"
)

const (
	keptFor  = 24 * time.Hour
	replayed = "Idempotent-Replayed"
)

// slotID is a key of one client: keys of different clients never clash.
type slotID struct{ client, key string }

type fingerprint struct {
	operation string
	request   any
}

// slot is one key: the fingerprint of its request, when it was first used, and its reply once done.
type slot struct {
	fingerprint fingerprint
	firstUsed   time.Time
	reply       *Reply
}

// Idempotency makes a non-idempotent operation safe to retry: the first request with a key runs,
// later requests with the same key get the first answer again.
type Idempotency struct {
	ticker *Ticker
	mu     sync.Mutex
	slots  map[slotID]*slot
}

func NewIdempotency(ticker *Ticker) *Idempotency {
	return &Idempotency{ticker: ticker, slots: map[slotID]*slot{}}
}

// Execute runs action at most once per client and key.
//
// client is who is calling (X-Api-Key), and key the Idempotency-Key header, empty when the client
// sent none. operation is the method and path, such as "POST /payments", and request the body: a
// struct that can be compared with ==.
func (i *Idempotency) Execute(client, key, operation string, request any, action func() (Reply, error)) (Reply, error) {
	if strings.TrimSpace(key) == "" {
		return Reply{}, ErrKeyMissing
	}
	id := slotID{client, key}
	mine := &slot{fingerprint: fingerprint{operation, request}, firstUsed: i.ticker.Now()}
	existing, stored := i.claim(id, mine)
	switch {
	case existing == mine:
		return i.run(id, mine, action)
	case existing.fingerprint != mine.fingerprint:
		return Reply{}, KeyReusedError{key}
	case stored == nil:
		return Reply{}, InProgressError{key}
	}
	reply := *stored
	reply.Headers = maps.Clone(reply.Headers)
	if reply.Headers == nil {
		reply.Headers = map[string]string{}
	}
	reply.Headers[replayed] = "true"
	return reply, nil
}

// claim puts mine, unless the key is taken, and returns the slot that has the key, with its reply.
func (i *Idempotency) claim(id slotID, mine *slot) (*slot, *Reply) {
	i.mu.Lock()
	defer i.mu.Unlock()
	existing, ok := i.slots[id]
	if !ok || !mine.firstUsed.Before(existing.firstUsed.Add(keptFor)) {
		i.slots[id] = mine
		return mine, nil
	}
	return existing, existing.reply
}

func (i *Idempotency) run(id slotID, mine *slot, action func() (Reply, error)) (reply Reply, err error) {
	happened := false
	defer func() { // also when the action panics
		i.mu.Lock()
		defer i.mu.Unlock()
		if happened {
			mine.reply = &reply
		} else if i.slots[id] == mine {
			delete(i.slots, id) // nothing happened: let the client retry
		}
	}()
	reply, err = action()
	happened = err == nil && reply.Status < 500
	return reply, err
}
