# Sidequest: Log converter

A service writes its log into `api.log` and rotates it into `api.log.1`, `api.log.2`, ...
Build the tool that reads them back, in `logconv.hpp` and `logconv.cpp`:

```text
2026-05-01T10:00:01.250-03:00 WARN "disk almost full" disk=sda1 used=91 path="/var/lib a"
```

It grows in five stages: a strict parser, merging the rotated files, a `std::formatter` that
writes three styles, level filters and a checksum computed by the compiler, and the converter
that filters, removes duplicates and replaces its output file atomically.

- The interface the tests call is fixed by each stage's statement; the helpers are yours.
- Expected failures are values: `std::expected` with an error that says what and where.
- Times are `std::chrono::sys_time<std::chrono::milliseconds>` (UTC), never strings.
- `cmake -B build && cmake --build build && ctest --test-dir build` builds and runs your own
  tests in `tests/`. The checks run offline with the standard library and GoogleTest only.

The dojo also checks the compiler warnings, clang-format and clang-tidy on your files. When
you are done, `[A]` copies a review prompt: ask an AI about your design.
