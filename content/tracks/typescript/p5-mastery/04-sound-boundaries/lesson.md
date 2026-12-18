# Sound Boundaries

The soundness lesson listed where TypeScript lets a wrong program type-check: method parameters
checked both ways, `any` coming out of `JSON.parse`, casts with `as`, missing cases in a union
and array access that pretends an element is there. This kata is a small library with each of
those holes. You close them and prove it with type-level tests, where a line must fail to
compile, next to ordinary runtime tests. Press **Enter** to create the kata folder and open it.
