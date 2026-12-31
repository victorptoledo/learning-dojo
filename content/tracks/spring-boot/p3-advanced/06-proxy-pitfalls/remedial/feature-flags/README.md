# Feature Flags

Practice for *Proxy Pitfalls*. New features ship switched off. `@Feature("export")` on a method, or on a whole class, says which flag it needs. `Flags` knows which flags are on. Write **`FeatureAspect`**.

- Before a method that belongs to a feature runs, check its flag. Off: throw `FeatureOffException` with the name of the flag, and the method does not run.
- An annotation on the **class** counts for all its public methods.
- With an annotation on both, the one on the **method** wins.
- Methods without a feature are left alone.

Use one `@Before` with a pointcut for both places:

```java
@Before("within(dojo..*) && (@annotation(dojo.Feature) || @within(dojo.Feature))")
```

In the advice, find the annotation yourself: the method is `((MethodSignature) joinPoint.getSignature()).getMethod()` and the class is `joinPoint.getTarget().getClass()`.
`AnnotationUtils.findAnnotation(…)` works for both.

**Then fix `Reports.weekly()`.** It calls `export()` of the same object, and the flag of `export` is not checked: the call never passes through the proxy. Move `export` to its own class
`Exporter` (a `@Component`, with the same `@Feature("export")` and the same result), and let `Reports.export` and `Reports.weekly` call it.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
