package store_test

// An in-memory database/sql driver, enough for the store: it understands exactly the four
// statements in README.md, keeps a log, and checks that rows and transactions are closed.

import (
	"context"
	"database/sql"
	"database/sql/driver"
	"errors"
	"fmt"
	"io"
	"maps"
	"regexp"
	"slices"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"
)

const (
	selectByID  = "SELECT id, customer, status, note FROM orders WHERE id = $1"
	insertOrder = "INSERT INTO orders (customer, status, note) VALUES ($1, 'new', $2) RETURNING id"
	insertItem  = "INSERT INTO order_items (order_id, sku, qty) VALUES ($1, $2, $3)"
)

var selectByStatus = regexp.MustCompile(`^SELECT id, customer, status, note FROM orders WHERE status IN \((\$\d+(?:, \$\d+)*)\) ORDER BY id$`)

var errCheck = errors.New("CHECK constraint failed: qty > 0")

type fakeOrder struct {
	customer, status string
	note             any // nil or string
}

type fakeItem struct {
	orderID int64
	sku     string
	qty     int64
}

type fakeState struct {
	orders map[int64]fakeOrder
	items  []fakeItem
	nextID int64
}

type fakeDB struct {
	mu        sync.Mutex
	state     fakeState
	snapshot  *fakeState
	log       []string
	queries   int
	openRows  int
	deadlines []time.Duration // time left on the context of each statement; -1 without a deadline
}

var (
	fakeDBs   sync.Map
	fakeCount atomic.Int64
)

func init() { sql.Register("fakedb", fakeDriver{}) }

func newFakeDB(t *testing.T) (*sql.DB, *fakeDB) {
	t.Helper()
	f := &fakeDB{state: fakeState{orders: map[int64]fakeOrder{}}}
	name := fmt.Sprintf("db%d", fakeCount.Add(1))
	fakeDBs.Store(name, f)
	db, err := sql.Open("fakedb", name)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() {
		f.mu.Lock()
		defer f.mu.Unlock()
		if f.openRows != 0 {
			t.Errorf("%d result sets were never closed: defer rows.Close()", f.openRows)
		}
		if f.snapshot != nil {
			t.Errorf("a transaction was left open: Commit or Rollback every transaction")
		}
		_ = db.Close()
	})
	return db, f
}

func (f *fakeDB) seed(customer, status string, note any) int64 {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.state.nextID++
	f.state.orders[f.state.nextID] = fakeOrder{customer, status, note}
	return f.state.nextID
}

func (f *fakeDB) events() []string {
	f.mu.Lock()
	defer f.mu.Unlock()
	return slices.Clone(f.log)
}

func (f *fakeDB) itemsOf(id int64) []fakeItem {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []fakeItem
	for _, item := range f.state.items {
		if item.orderID == id {
			out = append(out, item)
		}
	}
	return out
}

func (f *fakeDB) order(id int64) (fakeOrder, bool) {
	f.mu.Lock()
	defer f.mu.Unlock()
	o, ok := f.state.orders[id]
	return o, ok
}

func (f *fakeDB) lastDeadline() time.Duration {
	f.mu.Lock()
	defer f.mu.Unlock()
	if len(f.deadlines) == 0 {
		return 0
	}
	return f.deadlines[len(f.deadlines)-1]
}

func (f *fakeDB) queryCount() int {
	f.mu.Lock()
	defer f.mu.Unlock()
	return f.queries
}

func (f *fakeDB) noteContext(ctx context.Context) {
	f.queries++
	if deadline, ok := ctx.Deadline(); ok {
		f.deadlines = append(f.deadlines, time.Until(deadline))
	} else {
		f.deadlines = append(f.deadlines, -1)
	}
}

func (f *fakeDB) rows(columns []string, data [][]driver.Value) driver.Rows {
	f.openRows++
	return &fakeRows{f: f, columns: columns, data: data}
}

func orderRow(id int64, o fakeOrder) []driver.Value {
	return []driver.Value{id, o.customer, o.status, o.note}
}

var orderColumns = []string{"id", "customer", "status", "note"}

func wantArgs(query string, args []driver.NamedValue, n int) error {
	if len(args) != n {
		return fmt.Errorf("fakedb: %q takes %d arguments, got %d", query, n, len(args))
	}
	return nil
}

func (f *fakeDB) query(ctx context.Context, query string, args []driver.NamedValue) (driver.Rows, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.noteContext(ctx)
	switch {
	case query == selectByID:
		if err := wantArgs(query, args, 1); err != nil {
			return nil, err
		}
		id, ok := args[0].Value.(int64)
		if !ok {
			return nil, fmt.Errorf("fakedb: id must be an integer, got %T", args[0].Value)
		}
		var data [][]driver.Value
		if o, found := f.state.orders[id]; found {
			data = append(data, orderRow(id, o))
		}
		return f.rows(orderColumns, data), nil
	case selectByStatus.MatchString(query):
		placeholders := strings.Split(selectByStatus.FindStringSubmatch(query)[1], ", ")
		for i, p := range placeholders {
			if p != fmt.Sprintf("$%d", i+1) {
				return nil, fmt.Errorf("fakedb: placeholder %d is %s, want $%d", i+1, p, i+1)
			}
		}
		if err := wantArgs(query, args, len(placeholders)); err != nil {
			return nil, err
		}
		wanted := map[any]bool{}
		for _, arg := range args {
			wanted[arg.Value] = true
		}
		var data [][]driver.Value
		for _, id := range slices.Sorted(maps.Keys(f.state.orders)) {
			if o := f.state.orders[id]; wanted[o.status] {
				data = append(data, orderRow(id, o))
			}
		}
		return f.rows(orderColumns, data), nil
	case query == insertOrder:
		if err := wantArgs(query, args, 2); err != nil {
			return nil, err
		}
		customer, ok := args[0].Value.(string)
		if !ok {
			return nil, fmt.Errorf("fakedb: customer must be a string, got %T", args[0].Value)
		}
		note := args[1].Value
		if note != nil {
			if _, isString := note.(string); !isString {
				return nil, fmt.Errorf("fakedb: note must be a string or NULL, got %T", note)
			}
		}
		f.state.nextID++
		f.state.orders[f.state.nextID] = fakeOrder{customer, "new", note}
		f.log = append(f.log, "INSERT orders")
		return f.rows([]string{"id"}, [][]driver.Value{{f.state.nextID}}), nil
	}
	return nil, fmt.Errorf("fakedb: unsupported query %q (see README.md for the exact statements)", query)
}

func (f *fakeDB) exec(ctx context.Context, query string, args []driver.NamedValue) (driver.Result, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	f.noteContext(ctx)
	if query != insertItem {
		return nil, fmt.Errorf("fakedb: unsupported statement %q (see README.md for the exact statements)", query)
	}
	if err := wantArgs(query, args, 3); err != nil {
		return nil, err
	}
	orderID, ok1 := args[0].Value.(int64)
	sku, ok2 := args[1].Value.(string)
	qty, ok3 := args[2].Value.(int64)
	if !ok1 || !ok2 || !ok3 {
		return nil, fmt.Errorf("fakedb: order_items takes (int64, string, int64), got (%T, %T, %T)", args[0].Value, args[1].Value, args[2].Value)
	}
	if _, found := f.state.orders[orderID]; !found {
		return nil, errors.New("FOREIGN KEY constraint failed")
	}
	if qty <= 0 {
		return nil, errCheck
	}
	f.state.items = append(f.state.items, fakeItem{orderID, sku, qty})
	f.log = append(f.log, "INSERT order_items")
	return driver.RowsAffected(1), nil
}

type fakeDriver struct{}

func (fakeDriver) Open(name string) (driver.Conn, error) {
	f, ok := fakeDBs.Load(name)
	if !ok {
		return nil, fmt.Errorf("fakedb: no database %q", name)
	}
	return &fakeConn{f: f.(*fakeDB)}, nil
}

type fakeConn struct{ f *fakeDB }

func (c *fakeConn) Prepare(query string) (driver.Stmt, error) { return &fakeStmt{c, query}, nil }
func (c *fakeConn) Close() error                              { return nil }
func (c *fakeConn) Begin() (driver.Tx, error) {
	return c.BeginTx(context.Background(), driver.TxOptions{})
}

func (c *fakeConn) BeginTx(ctx context.Context, _ driver.TxOptions) (driver.Tx, error) {
	f := c.f
	f.mu.Lock()
	defer f.mu.Unlock()
	if f.snapshot != nil {
		return nil, errors.New("fakedb: a transaction is already open")
	}
	f.noteContext(ctx)
	snapshot := fakeState{orders: maps.Clone(f.state.orders), items: slices.Clone(f.state.items), nextID: f.state.nextID}
	f.snapshot = &snapshot
	f.log = append(f.log, "BEGIN")
	return &fakeTx{f}, nil
}

func (c *fakeConn) QueryContext(ctx context.Context, query string, args []driver.NamedValue) (driver.Rows, error) {
	return c.f.query(ctx, query, args)
}

func (c *fakeConn) ExecContext(ctx context.Context, query string, args []driver.NamedValue) (driver.Result, error) {
	return c.f.exec(ctx, query, args)
}

type fakeTx struct{ f *fakeDB }

func (tx *fakeTx) Commit() error {
	tx.f.mu.Lock()
	defer tx.f.mu.Unlock()
	tx.f.snapshot = nil
	tx.f.log = append(tx.f.log, "COMMIT")
	return nil
}

func (tx *fakeTx) Rollback() error {
	tx.f.mu.Lock()
	defer tx.f.mu.Unlock()
	if tx.f.snapshot != nil {
		tx.f.state = *tx.f.snapshot
		tx.f.snapshot = nil
	}
	tx.f.log = append(tx.f.log, "ROLLBACK")
	return nil
}

type fakeStmt struct {
	c     *fakeConn
	query string
}

func (s *fakeStmt) Close() error  { return nil }
func (s *fakeStmt) NumInput() int { return -1 }

func named(args []driver.Value) []driver.NamedValue {
	out := make([]driver.NamedValue, len(args))
	for i, arg := range args {
		out[i] = driver.NamedValue{Ordinal: i + 1, Value: arg}
	}
	return out
}

func (s *fakeStmt) Exec(args []driver.Value) (driver.Result, error) {
	return s.c.f.exec(context.Background(), s.query, named(args))
}

func (s *fakeStmt) Query(args []driver.Value) (driver.Rows, error) {
	return s.c.f.query(context.Background(), s.query, named(args))
}

func (s *fakeStmt) ExecContext(ctx context.Context, args []driver.NamedValue) (driver.Result, error) {
	return s.c.f.exec(ctx, s.query, args)
}

func (s *fakeStmt) QueryContext(ctx context.Context, args []driver.NamedValue) (driver.Rows, error) {
	return s.c.f.query(ctx, s.query, args)
}

type fakeRows struct {
	f       *fakeDB
	columns []string
	data    [][]driver.Value
	next    int
	closed  bool
}

func (r *fakeRows) Columns() []string { return r.columns }

func (r *fakeRows) Close() error {
	r.f.mu.Lock()
	defer r.f.mu.Unlock()
	if !r.closed {
		r.closed = true
		r.f.openRows--
	}
	return nil
}

func (r *fakeRows) Next(dest []driver.Value) error {
	if r.next >= len(r.data) {
		return io.EOF
	}
	copy(dest, r.data[r.next])
	r.next++
	return nil
}
