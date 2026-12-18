# Sidequest: Smell radar

"This code is a mess" starts no refactoring. "These three classes are complex, change every
week, and their smells call for these moves" does. You build the radar that says it, in package
`dojo.smells`, from what a parser and `git log` would give you, in five stages:

1. **Size:** long methods, long parameter lists, large classes, and the god-class rule from
   cohesion, complexity and foreign data access.
2. **Coupling:** feature envy, message chains and inappropriate intimacy.
3. **History:** churn, shotgun-surgery commits and classes that always change together.
4. **Duplication:** copied code, found even when it was reformatted.
5. **Plan:** hotspots ranked by complexity × churn, with the refactorings their smells call for.

`MethodInfo`, `ClassInfo`, `Smell` and `Commit` are given in the starter. How it is checked:
JUnit tests call what each stage README names. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: run your radar's ideas over a project you know
and ask an AI which hotspot it flags that you would still leave alone, and why.
