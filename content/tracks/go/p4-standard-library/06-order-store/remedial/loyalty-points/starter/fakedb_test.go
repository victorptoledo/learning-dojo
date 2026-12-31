package points_test

// An in-memory database/sql driver that understands exactly the three statements in README.md.
// It checks that result sets are closed and that no transaction is left open.

import (
	"context"
	"database/sql"
	"database/sql/driver"
	"errors"
	"fmt"
	"io"
	"slices"
	"sync"
	"testing"

	"dojo/points"
)

var errNegative = errors.New("CHECK constraint failed: points >= 0")

type fakeDB struct {
	mu       sync.Mutex
	members  []points.Member
	before   []points.Member // the members when the open transaction began
	inTx     bool
	openRows int
	log      []string
	readErr  error // returned by a result set after its first row
}

func newFakeDB(t *testing.T, members ...points.Member) (*sql.DB, *fakeDB) {
	t.Helper()
	f := &fakeDB{members: members}
	db := sql.OpenDB(f)
	t.Cleanup(func() {
		f.mu.Lock()
		defer f.mu.Unlock()
		if f.openRows != 0 {
			t.Errorf("%d result sets were never closed: defer rows.Close()", f.openRows)
		}
		if f.inTx {
			t.Error("a transaction was left open: Commit or Rollback every transaction")
		}
	})
	return db, f
}

func (f *fakeDB) balances() []int64 {
	f.mu.Lock()
	defer f.mu.Unlock()
	var out []int64
	for _, m := range f.members {
		out = append(out, m.Points)
	}
	return out
}

func (f *fakeDB) events() []string {
	f.mu.Lock()
	defer f.mu.Unlock()
	return slices.Clone(f.log)
}

// fakeDB is its own driver.Connector and driver.Driver.
func (f *fakeDB) Connect(context.Context) (driver.Conn, error) { return &fakeConn{f}, nil }
func (f *fakeDB) Driver() driver.Driver                        { return f }
func (f *fakeDB) Open(string) (driver.Conn, error)             { return &fakeConn{f}, nil }

type fakeConn struct{ f *fakeDB }

func (c *fakeConn) Close() error { return nil }
func (c *fakeConn) Prepare(string) (driver.Stmt, error) {
	return nil, errors.New("fakedb: use QueryContext and ExecContext directly")
}
func (c *fakeConn) Begin() (driver.Tx, error) {
	return c.BeginTx(context.Background(), driver.TxOptions{})
}

func (c *fakeConn) BeginTx(context.Context, driver.TxOptions) (driver.Tx, error) {
	c.f.mu.Lock()
	defer c.f.mu.Unlock()
	c.f.inTx = true
	c.f.before = slices.Clone(c.f.members)
	c.f.log = append(c.f.log, "BEGIN")
	return c, nil
}

func (c *fakeConn) end(event string, undo bool) error {
	c.f.mu.Lock()
	defer c.f.mu.Unlock()
	if undo {
		c.f.members = c.f.before
	}
	c.f.inTx = false
	c.f.log = append(c.f.log, event)
	return nil
}

func (c *fakeConn) Commit() error   { return c.end("COMMIT", false) }
func (c *fakeConn) Rollback() error { return c.end("ROLLBACK", true) }

func numbers(args []driver.NamedValue, count int) ([]int64, error) {
	if len(args) != count {
		return nil, fmt.Errorf("fakedb: want %d arguments, got %d", count, len(args))
	}
	var out []int64
	for _, arg := range args {
		n, ok := arg.Value.(int64)
		if !ok {
			return nil, fmt.Errorf("fakedb: argument %d must be an integer, got %T", arg.Ordinal, arg.Value)
		}
		out = append(out, n)
	}
	return out, nil
}

func (c *fakeConn) QueryContext(_ context.Context, query string, args []driver.NamedValue) (driver.Rows, error) {
	c.f.mu.Lock()
	defer c.f.mu.Unlock()
	var keep func(m points.Member, n int64) bool
	switch query {
	case "SELECT id, name, points FROM members WHERE id = $1":
		keep = func(m points.Member, n int64) bool { return m.ID == n }
	case "SELECT id, name, points FROM members WHERE points >= $1 ORDER BY id":
		keep = func(m points.Member, n int64) bool { return m.Points >= n }
	default:
		return nil, fmt.Errorf("fakedb: unsupported query %q (see README.md)", query)
	}
	n, err := numbers(args, 1)
	if err != nil {
		return nil, err
	}
	rows := &fakeRows{f: c.f, err: c.f.readErr}
	for _, m := range c.f.members {
		if keep(m, n[0]) {
			rows.members = append(rows.members, m)
		}
	}
	c.f.openRows++
	return rows, nil
}

func (c *fakeConn) ExecContext(_ context.Context, query string, args []driver.NamedValue) (driver.Result, error) {
	c.f.mu.Lock()
	defer c.f.mu.Unlock()
	if query != "UPDATE members SET points = points + $1 WHERE id = $2" {
		return nil, fmt.Errorf("fakedb: unsupported statement %q (see README.md)", query)
	}
	n, err := numbers(args, 2)
	if err != nil {
		return nil, err
	}
	c.f.log = append(c.f.log, "UPDATE")
	for i, m := range c.f.members {
		if m.ID == n[1] {
			if m.Points+n[0] < 0 {
				return nil, errNegative
			}
			c.f.members[i].Points += n[0]
			return driver.RowsAffected(1), nil
		}
	}
	return driver.RowsAffected(0), nil
}

type fakeRows struct {
	f       *fakeDB
	members []points.Member
	next    int
	err     error
	closed  bool
}

func (r *fakeRows) Columns() []string { return []string{"id", "name", "points"} }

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
	if r.next > 0 && r.err != nil {
		return r.err
	}
	if r.next >= len(r.members) {
		return io.EOF
	}
	m := r.members[r.next]
	dest[0], dest[1], dest[2] = m.ID, m.Name, m.Points
	r.next++
	return nil
}
