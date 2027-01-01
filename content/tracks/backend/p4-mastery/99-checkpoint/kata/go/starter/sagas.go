package checkout

import (
	"crypto/rand"
	"fmt"
	"maps"
	"slices"
	"sync"
)

// SagaStep is where a saga is.
//
// Reserving, Charging and Shipping mean "this step is next (or was running when the process died)".
// Compensating means that a step failed and the earlier ones are being undone.
type SagaStep string

const (
	Reserving    SagaStep = "RESERVING"
	Charging     SagaStep = "CHARGING"
	Shipping     SagaStep = "SHIPPING"
	Done         SagaStep = "DONE"
	Compensating SagaStep = "COMPENSATING"
	Compensated  SagaStep = "COMPENSATED"
)

// Saga is the state of one checkout.
type Saga struct {
	// ID is also the idempotency key for every remote service.
	ID      string
	OrderID int64
	Request CheckoutRequest
	Step    SagaStep
	// FailedAt is the step that failed, once the saga is compensating.
	FailedAt SagaStep
	Reason   string
}

func NewSaga(orderID int64, request CheckoutRequest) Saga {
	return Saga{ID: rand.Text(), OrderID: orderID, Request: request, Step: Reserving}
}

func (s Saga) Finished() bool { return s.Step == Done || s.Step == Compensated }

func (s Saga) MoveTo(step SagaStep) Saga {
	s.Step = step
	return s
}

// Fail says that the current step failed for a business reason: undo the steps before it.
func (s Saga) Fail(reason string) Saga {
	s.FailedAt, s.Reason, s.Step = s.Step, reason, Compensating
	return s
}

// SagaStore stands for the table of sagas: every method is one short transaction.
type SagaStore struct {
	mu    sync.Mutex
	sagas map[string]Saga
}

func NewSagaStore() *SagaStore { return &SagaStore{sagas: map[string]Saga{}} }

// Save inserts the saga, or replaces the one with the same id.
func (s *SagaStore) Save(saga Saga) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.sagas[saga.ID] = saga
}

// Get returns the saga, or an error when there is none.
func (s *SagaStore) Get(id string) (Saga, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	saga, ok := s.sagas[id]
	if !ok {
		return Saga{}, fmt.Errorf("no saga %s", id)
	}
	return saga, nil
}

func (s *SagaStore) All() []Saga {
	s.mu.Lock()
	defer s.mu.Unlock()
	return slices.Collect(maps.Values(s.sagas))
}
