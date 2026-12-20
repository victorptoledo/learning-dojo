---
from: python
status: draft
concept: "Aspects and proxies"
from_way: "Decorators such as @functools.cache, @retry from tenacity or @transaction.atomic in Django."
native_way: "Annotations that mark methods, and aspects that a proxy applies at runtime; the annotation itself does nothing."
sensei_tip: "A Python decorator wraps the function itself, so a call from inside the class is wrapped too; a Spring annotation is applied by a proxy around the bean, so a call on this is not."
---

| Python | Spring AOP |
| --- | --- |
| `@decorator` wrapping a function | `@annotation(...)` pointcut plus an `@Around` advice |
| `functools.wraps` | `ProceedingJoinPoint.getSignature()` |
| stacking decorators (bottom one innermost) | `@Order` (lowest value outermost) |
| `@transaction.atomic` | `@Transactional` |
| tenacity `@retry` | `@Retryable` or your own retry aspect |
