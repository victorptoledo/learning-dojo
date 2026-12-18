# Sidequest: Architecture guard

An architecture that lives only in a slide drifts away from the code within months. What holds
it in place is what runs: rules checked on every build, a migration that measures itself,
diagrams and decisions kept next to the code and checked like code. You build that toolkit in
package `dojo.guard`, in five stages:

1. **Rules:** dependency rules as fitness functions, adopted through a ratchet.
2. **Strangler:** a facade that moves traffic path by path, and a parallel run that says when
   the new system is ready.
3. **C4:** a model checked against the notation rules and drawn as views.
4. **ADRs:** decision records parsed, checked for a consistent lifecycle and indexed.
5. **Evaluation:** a utility tree, risks, tradeoff points and sensitivity points.

`Dependency`, `Rule` and `Violation` are given in the starter. How it is checked: JUnit tests
call what each stage README names. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: describe a system you know and ask an AI which
of these five would have caught its last architectural surprise first.
