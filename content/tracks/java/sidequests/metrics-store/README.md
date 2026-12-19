# Sidequest: Time-series store

A monitoring agent keeps the last hours of thousands of metrics in memory: one point every
few seconds, per metric. Stored as `long` plus `double`, that is 16 bytes a point; Facebook's
Gorilla paper showed that real metrics compress to under 2 bytes a point, because times come
at regular intervals and values change little. Build that store in the package `dojo.tsdb`.

It grows in five stages: a compressed chunk, series with queries, a store that many virtual
threads write at once, a snapshot on disk that detects damage, and the operations a service
needs: Flight Recorder events for every query and retention.

- The classes and methods the tests call are fixed by each stage's statement; the helpers
  (a bit writer and reader, for example) are yours.
- `mvn test` runs your own tests in `src/test/java`. The checks run with JUnit only, offline.
- No extra libraries: the JDK has everything (`java.util.zip.CRC32`, `jdk.jfr`).

When you are done, `[A]` copies a review prompt: ask an AI about your design.
