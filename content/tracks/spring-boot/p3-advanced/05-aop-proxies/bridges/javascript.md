---
from: javascript
status: draft
concept: "Aspects and proxies"
from_way: "Higher-order functions, the JavaScript Proxy object and TypeScript decorators in NestJS."
native_way: "Spring AOP proxies created by the container, with advice selected by pointcut expressions."
sensei_tip: "NestJS interceptors are the closest relative: an interceptor around a handler is an @Around advice; its order in the module is the advice order."
---

| JavaScript / TypeScript | Spring AOP |
| --- | --- |
| `new Proxy(target, { apply })` | a JDK dynamic proxy |
| a function that wraps another (`withRetry(fn)`) | an `@Around` advice |
| NestJS interceptors and guards | advice and `@PreAuthorize` |
| TypeScript method decorators | annotations plus aspects |
| `this.method()` inside a class | self-invocation that bypasses the proxy |
