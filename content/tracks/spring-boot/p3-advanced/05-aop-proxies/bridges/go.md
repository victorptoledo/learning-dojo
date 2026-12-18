---
from: go
status: draft
concept: "Aspects and proxies"
from_way: "Explicit wrappers: HTTP middleware, decorator structs that embed an interface, and code generation."
native_way: "Implicit wrapping: the container generates proxies and applies advice selected by pointcuts."
sensei_tip: "A Go decorator struct that embeds an interface and overrides one method is a hand-made JDK proxy; Spring writes that struct for you, which is convenient and also why the behaviour is invisible in the code."
---

| Go | Spring AOP |
| --- | --- |
| `func Logging(next http.Handler) http.Handler` | an `@Around` advice |
| a struct wrapping an interface | a JDK dynamic proxy |
| the order of middleware in the chain | `@Order` |
| `db.BeginTx` / `tx.Commit` written out | `@Transactional` |
| go generate for wrappers | proxies generated at startup |
