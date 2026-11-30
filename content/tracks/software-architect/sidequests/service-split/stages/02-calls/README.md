Add `calls(calls, chattyAt) -> CallReport(remoteCallsPerRequest, remoteEdges, chatty)`. `Call.java`
and `CallReport.java` are added for you. A `Call(from, to, perRequest)` says that module `from`
calls module `to` that many times per user request, on average.

- A call between two modules of the **same** service stays in process and costs nothing here.
- A call between two services is remote. `remoteCallsPerRequest` adds up the `perRequest` of every
  remote call.
- `remoteEdges` has one line per pair of services, `FROM -> TO xN`, where `N` adds up every
  module call between them in that direction, sorted alphabetically.
- `chatty` lists the pairs (`FROM -> TO`, same order) with `N` at least `chattyAt`: candidates to
  merge, or to give a coarser API.

A call that names a module the split does not know is an `IllegalArgumentException`.

> [!TIP]
> Merging module calls into service pairs is where a split shows its real shape: two modules
> that talk a lot are cheap together and expensive apart.
