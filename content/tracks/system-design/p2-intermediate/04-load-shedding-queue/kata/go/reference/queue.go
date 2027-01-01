package shedding

import (
	"errors"
	"sync"
	"time"
)

// Queue is a bounded work queue that sheds low-priority work and drops jobs past their
// deadline. It is safe for concurrent use.
type Queue struct {
	mu                       sync.Mutex
	capacity, sheddableLimit int
	maxWait                  time.Duration
	now                      func() time.Time
	critical, sheddable      []job
	stats                    Stats
}

type job struct {
	id        string
	offeredAt time.Time
}

// NewQueue returns an empty queue.
func NewQueue(capacity, sheddableLimit int, maxWait time.Duration, now func() time.Time) (*Queue, error) {
	if capacity < 1 || sheddableLimit < 0 || sheddableLimit > capacity {
		return nil, errors.New("need capacity >= 1 and 0 <= sheddableLimit <= capacity")
	}
	if maxWait <= 0 {
		return nil, errors.New("maxWait must be positive")
	}
	return &Queue{capacity: capacity, sheddableLimit: sheddableLimit, maxWait: maxWait, now: now}, nil
}

// Offer tells whether the job was queued.
func (q *Queue) Offer(id string, priority Priority) bool {
	q.mu.Lock()
	defer q.mu.Unlock()
	now := q.now()
	q.dropExpired(now)
	queue, limit := &q.sheddable, q.sheddableLimit
	if priority == Critical {
		queue, limit = &q.critical, q.capacity
		if newest := len(q.sheddable) - 1; q.queued() >= q.capacity && newest >= 0 {
			q.sheddable = q.sheddable[:newest]
			q.stats.Shed++
		}
	}
	if q.queued() >= limit {
		q.stats.Rejected++
		return false
	}
	*queue = append(*queue, job{id, now})
	q.stats.Accepted++
	return true
}

// Poll returns the next live job: critical first, oldest first.
func (q *Queue) Poll() (id string, ok bool) {
	q.mu.Lock()
	defer q.mu.Unlock()
	q.dropExpired(q.now())
	queue := &q.critical
	if len(*queue) == 0 {
		queue = &q.sheddable
	}
	if len(*queue) == 0 {
		return "", false
	}
	id = (*queue)[0].id
	*queue = (*queue)[1:]
	q.stats.Served++
	return id, true
}

// Len counts the live jobs queued.
func (q *Queue) Len() int {
	q.mu.Lock()
	defer q.mu.Unlock()
	q.dropExpired(q.now())
	return q.queued()
}

// Stats returns the counters so far.
func (q *Queue) Stats() Stats {
	q.mu.Lock()
	defer q.mu.Unlock()
	return q.stats
}

// queued and dropExpired expect the lock to be held.
func (q *Queue) queued() int { return len(q.critical) + len(q.sheddable) }

func (q *Queue) dropExpired(now time.Time) {
	for _, queue := range []*[]job{&q.critical, &q.sheddable} {
		for len(*queue) > 0 && now.Sub((*queue)[0].offeredAt) >= q.maxWait {
			*queue = (*queue)[1:]
			q.stats.Expired++
		}
	}
}
