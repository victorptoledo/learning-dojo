Write `RefactoringPlan.plan(classes, commits, smells, top)`: a list of `Hotspot(type,
complexity, churn, score, smells, refactorings)`.

- `complexity` is the class's WMC, `churn` its number of commits (`History.churn`), and `score`
  their product. Classes with a score of 0 are left out: code nobody changes can wait, however
  ugly.
- `smells` are the distinct kinds, sorted, of the smells about the class: `where` is the class,
  starts with `Class.`, or is a pair `A<->B` that names it.
- `refactorings` are the moves of `REFACTORINGS` (given order: god-class and large-class → Extract
  Class, long-method and duplicated-code → Extract Method, long-parameter-list → Introduce
  Parameter Object, feature-envy → Move Method, inappropriate-intimacy → Move Field,
  message-chain → Hide Delegate) whose smell is present, in that order, without repeats.

Sort by score, highest first, then by class name, and keep the first `top`.

> [!TIP]
> Complexity × churn is Adam Tornhill's hotspot analysis: most of a codebase's maintenance cost
> sits in a few files that are both hard and busy. That is where a refactoring pays back.
