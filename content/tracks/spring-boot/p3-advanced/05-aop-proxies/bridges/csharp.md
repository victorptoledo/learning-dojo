---
from: csharp
status: draft
concept: "Aspects and proxies"
from_way: "ASP.NET Core filters and middleware, Castle DynamicProxy interceptors, or Scrutor decorators in the DI container."
native_way: "Spring AOP aspects applied by proxies the container creates around beans."
sensei_tip: "Castle DynamicProxy class proxies have the same rule as CGLIB: only virtual methods are intercepted, which is why calls on this and non-virtual methods escape."
---

| C# / .NET | Spring AOP |
| --- | --- |
| Castle `IInterceptor.Intercept(invocation)` | `@Around` with `proceed()` |
| `invocation.Proceed()` | `ProceedingJoinPoint.proceed()` |
| action filters (`IAsyncActionFilter`) | advice on controller methods |
| `TransactionScope` | `@Transactional` |
| filter `Order` | `@Order` |
