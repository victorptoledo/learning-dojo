# Pipes and Filters

Practice for *Plugins and Bindings*. A third style is even older: `cat log | grep error | sort | uniq -c`. Every step does one thing, and the pipe between them always looks the same. So you can put them together in any order. Write `Pipe<A, B>`: values of the type `A` go in, and values of the type `B` come out.

The core is given: a `Step<A, B>` gets each value and a `Consumer<B>` for what comes out, and at the end it is told `finish`. You write the methods of `Pipe`:

| Method | What the pipe does |
| --- | --- |
| `static <A> Pipe<A, A> start()` | gives everything on |
| `map(Function<B, C> f)` | changes each value |
| `filter(Predicate<B> p)` | lets some values through |
| `split(Function<B, List<C>> f)` | makes any number of values from one |
| `batch(int size)` | collects lists of `size` values. At the end, the rest comes as a shorter list, if there is one |
| `then(Pipe<B, C> next)` | connects two pipes |
| `List<B> run(Iterable<A> values)` | sends the values through and returns what comes out |

- A pipe never changes: `map` and the others return a **new** pipe. One pipe can run many times, and be a part of two others. So the list of `batch` must be new in each run.
- The values go through **one by one**: the first one reaches the end before the second one starts. So a pipe with a million values needs no memory for them, and the tests see the order.
- `batch` with a size below 1 is an `IllegalArgumentException`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
