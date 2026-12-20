---
from: java
status: draft
concept: "Aspects and proxies"
from_way: "Decorators written by hand, java.lang.reflect.Proxy and InvocationHandler, or the same logging and try/catch copied into every method."
native_way: "Spring AOP: @Aspect beans with pointcuts and advice, applied through JDK or CGLIB proxies created by the container."
sensei_tip: "java.lang.reflect.Proxy is what Spring uses for interface-based proxies; writing one InvocationHandler by hand once makes the self-invocation trap obvious."
---

| Plain Java | Spring AOP |
| --- | --- |
| a hand-written decorator class | an `@Aspect` with `@Around` |
| `Proxy.newProxyInstance(..., handler)` | a JDK dynamic proxy |
| a generated subclass (ByteBuddy, CGLIB) | Spring Boot's default class proxy |
| `method.invoke(target, args)` | `ProceedingJoinPoint.proceed()` |
| a list of decorators in a fixed order | `@Order` on aspects |
