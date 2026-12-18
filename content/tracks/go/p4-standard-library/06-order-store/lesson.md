# Order Store

The lesson covered `database/sql`, variadic functions and the functional options pattern, and
how builds are shaped with build tags and linker flags. This kata puts the first two to work: a
repository that scans nullable columns, turns a variadic list into placeholders, wraps
`sql.ErrNoRows` in its own error, and places an order and its items in one transaction that rolls
back when any statement fails. Press **Enter** to create the kata folder and open it.
