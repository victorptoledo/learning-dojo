# Movie Night

Practice for *Customer Specs*. Friends want to choose a movie: "not longer than two hours, and a comedy or an animation, but nothing scary". Write these wishes as **specifications**: small rules that can be combined. `Movie` is done.

A `Wish` is an interface with two methods to implement, `boolean fits(Movie movie)` and `String text()`, and three ways to combine that you write once in the interface:

| Method | Fits when | `text()` |
| --- | --- | --- |
| `a.and(b)` | both fit | `(a and b)` |
| `a.or(b)` | one of them or both fit | `(a or b)` |
| `a.not()` | it does not fit | `not a` |

**`Wishes`** has the simple rules: `genre(String genre)` with the text `genre comedy`, and `shorterThan(int minutes)`, which fits below that number, with the text `under 120 min`.

```java
Wish tonight = Wishes.shorterThan(120).and(Wishes.genre("comedy").or(Wishes.genre("animation")));
tonight.text();   // "(under 120 min and (genre comedy or genre animation))"
```

**`Wish.missing(Movie movie)`** says why a movie does not fit: a list of texts, empty when it fits. For an `and`, it is what is missing on both sides, the left side first. For all other wishes that do not fit, it is their own `text()`.

So an `and` answers `missing` in its own way, and everybody else uses the `default` method. A small record `And(Wish left, Wish right)` is a good place for that.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
