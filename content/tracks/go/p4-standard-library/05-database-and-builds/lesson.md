# database/sql, Variadic Functions and Build Configuration

Three pieces of the standard toolkit that every Go service uses and that the earlier lessons only
touched: talking to SQL databases with `database/sql`, writing functions that take a variable
number of arguments (and the functional options pattern built on them), and shaping a build with
build constraints and linker flags.

## database/sql

`database/sql` is a generic interface; a **driver** speaks the database's protocol. You import
the driver for its side effect and open a handle:

```go
import (
	"database/sql"

	_ "github.com/jackc/pgx/v5/stdlib" // registers the "pgx" driver
)

db, err := sql.Open("pgx", os.Getenv("DATABASE_URL")) // does not connect yet
if err != nil { ... }
defer db.Close()
if err := db.PingContext(ctx); err != nil { ... } // now it has connected
```

`*sql.DB` is **not one connection**: it is a pool, safe for concurrent use, meant to live as long
as the program. Tune it with `SetMaxOpenConns`, `SetMaxIdleConns` and `SetConnMaxLifetime` to
match the database's limits.

### Reading

```go
var o Order
var note sql.NullString // the column can be NULL
err := db.QueryRowContext(ctx,
	"SELECT id, customer, note FROM orders WHERE id = $1", id).
	Scan(&o.ID, &o.Customer, &note)
if errors.Is(err, sql.ErrNoRows) {
	return Order{}, fmt.Errorf("order %d: %w", id, ErrNotFound)
}
o.Note = note.String // "" when NULL
```

```go
rows, err := db.QueryContext(ctx, "SELECT id, customer FROM orders WHERE status = $1", status)
if err != nil { return nil, err }
defer rows.Close()          // returns the connection to the pool
for rows.Next() {
	var o Order
	if err := rows.Scan(&o.ID, &o.Customer); err != nil { return nil, err }
	out = append(out, o)
}
return out, rows.Err()      // errors that ended the loop early
```

- Always use the `...Context` methods, so a cancelled request stops its query.
- Scanning `NULL` into a `string` fails: use `sql.NullString`, `sql.Null[T]` (generic), or a
  pointer.
- A forgotten `rows.Close()` holds a connection until the pool runs dry.
- **Placeholders** are driver-specific: `$1` for PostgreSQL, `?` for MySQL and SQLite. Arguments
  are sent separately from the SQL, which prevents SQL injection; never build SQL with values
  pasted in. For `IN` lists, generate one placeholder per value.

### Writing and transactions

```go
res, err := db.ExecContext(ctx, "UPDATE orders SET status = $1 WHERE id = $2", "paid", id)
n, _ := res.RowsAffected()
```

```go
tx, err := db.BeginTx(ctx, nil)
if err != nil { return err }
defer tx.Rollback() // a no-op after a successful Commit
if _, err := tx.ExecContext(ctx, ...); err != nil { return err }
if _, err := tx.ExecContext(ctx, ...); err != nil { return err }
return tx.Commit()
```

A `Tx` is pinned to one connection: run every statement of the transaction on `tx`, not on `db`.
`PrepareContext` gives a reusable statement. `RETURNING id` (PostgreSQL) or
`res.LastInsertId()` (MySQL, SQLite) reads generated keys.

### Beyond the standard library

`pgx` used directly (its own API, faster, PostgreSQL types), **sqlc** (generates type-safe Go
from SQL queries), **sqlx** (scanning into structs) and ORMs like GORM. Migrations are separate
tools (goose, golang-migrate, Atlas). Test against a real database with containers
(testcontainers-go), or behind an interface with a fake, as the kata does.

## Variadic functions

The last parameter may be `...T`; inside the function it is a `[]T`:

```go
func Sum(nums ...int) int {
	total := 0
	for _, n := range nums { total += n }
	return total
}

Sum()            // 0
Sum(1, 2, 3)     // 6
xs := []int{4, 5}
Sum(xs...)       // spread a slice: the function receives xs itself, not a copy
```

`fmt.Println(a ...any)`, `append(s, items...)` and `errors.Join(errs ...error)` are variadic.

### Functional options

Variadic functions of type `func(*T)` give constructors optional, named, extensible settings:

```go
type Option func(*Server)

func WithTimeout(d time.Duration) Option { return func(s *Server) { s.timeout = d } }
func WithLogger(l *slog.Logger) Option   { return func(s *Server) { s.log = l } }

func New(addr string, opts ...Option) *Server {
	s := &Server{addr: addr, timeout: 5 * time.Second, log: slog.Default()}
	for _, opt := range opts {
		opt(s)
	}
	return s
}

srv := New(":8080", WithTimeout(time.Second))
```

The alternative is a config struct (`New(Config{...})`), simpler when every caller sets many
fields. Options shine for libraries with good defaults.

## Build constraints

A `//go:build` line at the top of a file decides whether the file is part of a build:

```go
//go:build linux && amd64

package sys
```

- **OS and architecture** come from `GOOS` and `GOARCH`; file names do the same
  (`poll_linux.go`, `asm_arm64.s`).
- **Custom tags** are set with `-tags`: `//go:build integration` keeps slow tests out of
  `go test ./...`, and `go test -tags integration ./...` runs them.
- `//go:build ignore` keeps helper programs out of the package.
- `cgo` and Go versions (`go1.27`) are tags too.

## Linker flags and build information

`-ldflags` passes flags to the linker; `-X` sets a **string** variable at link time:

```go
package main

var version = "dev"
```

```text
go build -ldflags="-s -w -X main.version=1.4.2" -o app ./cmd/app
```

`-s -w` strip symbol tables and DWARF (smaller, but no debugger). Since Go 1.18 the binary also
embeds module and VCS information, readable at run time without any flag:

```go
if info, ok := debug.ReadBuildInfo(); ok {
	fmt.Println(info.Main.Version) // the module version, such as v1.4.2 or (devel)
	for _, s := range info.Settings {
		if s.Key == "vcs.revision" { fmt.Println(s.Value) }
	}
}
```

`go version -m ./app` prints the same from outside. Combine `-trimpath`, `CGO_ENABLED=0` and
cross-compiling with `GOOS`/`GOARCH` for reproducible release builds.

## Summary

- `*sql.DB` is a pool: open it once, use `...Context` methods, close rows, check `rows.Err()`.
- Scan nullable columns into `sql.Null*` types; wrap `sql.ErrNoRows` into a domain error.
- Use placeholders for every value, one per element of an `IN` list.
- Run a transaction's statements on the `Tx` and roll back on any error.
- `...T` parameters take any number of arguments, and `xs...` spreads a slice; functional options
  build on them.
- `//go:build` and `-tags` select files; `-ldflags -X` stamps versions, and `debug.ReadBuildInfo`
  reads the embedded build information.

## Further reading

- Go documentation, "Accessing relational databases": <https://go.dev/doc/database/>
- Package `database/sql`: <https://pkg.go.dev/database/sql>
- The Go specification, "Passing arguments to ... parameters": <https://go.dev/ref/spec#Passing_arguments_to_..._parameters>
- Dave Cheney, "Functional options for friendly APIs": <https://dave.cheney.net/2014/10/17/functional-options-for-friendly-apis>
- `go help buildconstraint`: <https://pkg.go.dev/cmd/go#hdr-Build_constraints>
- Package `runtime/debug`, `ReadBuildInfo`: <https://pkg.go.dev/runtime/debug#ReadBuildInfo>
