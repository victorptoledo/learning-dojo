# AOP and Proxies: How Spring's Annotations Really Work

`@Transactional`, `@Cacheable`, `@Async`, `@PreAuthorize`, `@Retryable`: none of these
annotations does anything by itself. Spring wraps your bean in a **proxy**, and the proxy runs
extra code (an **advice**) before and after calling your method. This is **aspect-oriented
programming (AOP)**: code for a concern that cuts across many classes (transactions, security,
logging, metrics, retries) lives in one place instead of being copied into every method.
Knowing how the proxy works explains the most common Spring bugs, and lets you write your own
aspects.

## The vocabulary

| Term | Meaning | Example |
| --- | --- | --- |
| Aspect | a class holding a cross-cutting concern | `AuditAspect` |
| Join point | a point where advice can run; in Spring AOP, always a **method call** on a bean | `InventoryService.reserve(..)` |
| Pointcut | an expression that selects join points | `@annotation(dojo.audit.Audited)` |
| Advice | the code that runs at the selected join points | an `@Around` method |
| Weaving | linking aspects to the code | Spring: at runtime, with proxies |

## Writing an aspect

Spring Boot 4 enables AspectJ-style aspects when `spring-boot-starter-aspectj` is on the
classpath. An aspect is a bean annotated with `@Aspect`:

```java
@Aspect
@Component
public class TimingAspect {
    private final MeterRegistry meters;

    public TimingAspect(MeterRegistry meters) { this.meters = meters; }

    @Around("@annotation(timed)")                       // binds the annotation to a parameter
    public Object time(ProceedingJoinPoint call, Timed timed) throws Throwable {
        long start = System.nanoTime();
        try {
            return call.proceed();                      // call the real method (or the next advice)
        } finally {
            meters.timer(timed.value()).record(System.nanoTime() - start, TimeUnit.NANOSECONDS);
        }
    }
}
```

| Advice | Runs | Typical use |
| --- | --- | --- |
| `@Before` | before the method | argument checks, security |
| `@AfterReturning(returning = "r")` | after a normal return | auditing results |
| `@AfterThrowing(throwing = "e")` | after an exception | translating or logging errors |
| `@After` | after either (like `finally`) | releasing resources |
| `@Around` | around the call; you decide whether and how often to `proceed()` | timing, retries, caching, transactions |

`@Around` is the most powerful and the easiest to get wrong: forget to return
`call.proceed()`'s result and the caller gets `null`; swallow the exception and failures
disappear.

### Pointcut expressions

| Expression | Selects |
| --- | --- |
| `execution(* com.shop.orders..*Service.*(..))` | methods of classes ending in `Service` under a package |
| `within(com.shop.orders..*)` | every method of every bean in a package |
| `@annotation(com.shop.Audited)` | methods annotated with `@Audited` |
| `@within(org.springframework.stereotype.Repository)` | methods of classes annotated with `@Repository` |
| `bean(*Client)` | beans whose name ends with `Client` (Spring-specific) |
| `args(java.util.UUID, ..)` | methods whose first argument is a `UUID` |

Combine them with `&&`, `||` and `!`, and name reusable ones with `@Pointcut`. Annotation-driven
pointcuts are the clearest: the method says it is audited, the aspect does the auditing.

## Proxies: JDK and CGLIB

At startup, for each bean matched by some advice, Spring creates a proxy and injects the proxy
instead of the bean:

```text
caller ──▶ proxy ──▶ advice 1 ──▶ advice 2 ──▶ ... ──▶ your bean's method
```

- A **JDK dynamic proxy** implements the bean's interfaces; it can only be injected as an
  interface type.
- A **CGLIB proxy** is a generated subclass of the bean's class. Spring Boot uses it by default
  (`spring.aop.proxy-target-class=true`), so you can inject the class itself.

Consequences: `final` classes and `final` methods cannot be proxied by subclassing; `private`
methods are never advised; and only calls that **go through the proxy** are advised.

## The self-invocation trap

```java
@Service
public class InventoryService {
    @Transactional
    public void reserveAll(Map<String, Integer> items) {
        items.forEach(this::reserveOne);          // `this` is the bean, not the proxy
    }

    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void reserveOne(String sku, int quantity) { ... }   // REQUIRES_NEW is ignored here
}
```

The call from `reserveAll` to `reserveOne` happens inside the bean, so no advice runs: no new
transaction, no cache, no `@Async` thread, no security check. The code compiles, the tests of
`reserveOne` alone pass, and the bug appears in production. Fixes, best first:

1. Move the method to **another bean** and inject it (usually also the better design).
2. Inject the bean into itself (`@Lazy` self-injection) or use a `TransactionTemplate` for
   programmatic control.
3. Use AspectJ **compile-time or load-time weaving**, which changes the bytecode instead of
   using proxies, so internal calls are advised too (rarely worth the build complexity).

## Ordering advice

When several advices apply to one method, their order matters. A **retry** around a
transaction gives every attempt a fresh transaction; a retry **inside** the transaction retries
within one doomed transaction. Order with `@Order` (or `Ordered`): **lower values run first, on
the outside**. Spring's transaction advice has the lowest precedence by default
(`@EnableTransactionManagement(order = ...)` changes it), so an aspect with any explicit
`@Order` value runs outside it. Two aspects without an order have an undefined order between
them: never rely on it.

## Built on AOP

| Feature | Advice |
| --- | --- |
| `@Transactional` | begin, commit or roll back around the call |
| `@Cacheable`, `@CacheEvict` | look up or evict before calling |
| `@Async` | submit the call to an executor and return at once |
| `@PreAuthorize` | evaluate the expression before the call |
| `@Retryable`, `@ConcurrencyLimit` (Spring Framework 7, `@EnableResilientMethods`) | retry on failure, limit parallel calls |
| Micrometer `@Timed`, `@Observed` | record metrics and traces |

## When not to use AOP

AOP hides behaviour: a reader of `reserve()` does not see the retry. Keep aspects for truly
cross-cutting, technical concerns that are the same everywhere, keep their pointcuts explicit
(annotations rather than broad `execution(* *(..))` patterns), and keep business rules in
ordinary code.

## Testing aspects

Test an aspect through the proxy: either a `@SpringBootTest` that calls the advised bean, or,
without Spring, `AspectJProxyFactory`:

```java
AspectJProxyFactory factory = new AspectJProxyFactory(new InventoryService(...));
factory.addAspect(new AuditAspect(log));
InventoryService proxy = factory.getProxy();
```

## Summary

- Spring AOP weaves aspects at runtime with proxies; the join points are method calls on beans.
- `@Around` advice wraps the call; always return `proceed()`'s result and rethrow failures.
- Only calls through the proxy are advised: self-invocation, `private` and `final` methods are
  not.
- Order aspects explicitly; a retry must run outside the transaction.
- Transactions, caching, async, method security and resilience annotations are all AOP.

## Further reading

- Spring Framework reference, "Aspect Oriented Programming with Spring": <https://docs.spring.io/spring-framework/reference/core/aop.html>
- Spring Framework reference, "Understanding AOP Proxies": <https://docs.spring.io/spring-framework/reference/core/aop/proxying.html>
- Spring Boot reference, "Aspect-Oriented Programming": <https://docs.spring.io/spring-boot/reference/features/aop.html>
- Spring Framework reference, "Resilience Features": <https://docs.spring.io/spring-framework/reference/core/resilience.html>
