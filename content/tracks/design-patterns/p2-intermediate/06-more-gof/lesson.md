# Bridge, Flyweight, Mediator, Memento, Iterator and Interpreter

Earlier lessons named these six in passing. Each solves a narrower problem than strategy or
observer, but when that problem appears, nothing else fits as well. This lesson gives each one
its problem, its shape in modern Java, how it looks in other languages, and the sign that you
are overusing it. The kata after it builds a spreadsheet that needs all six.

## Bridge: two dimensions that vary apart

**Problem.** Reports come in several kinds (sales, stock) and several formats (CSV, PDF). With
inheritance you get `CsvSalesReport`, `PdfSalesReport`, `CsvStockReport`... one class per
combination, and each new format multiplies the count.

**Shape.** Split the two dimensions into two hierarchies and connect them by composition: the
**abstraction** (what) holds a reference to the **implementor** (how).

```java
interface Format { String table(List<String> header, List<List<String>> rows); }

abstract class Report {                       // abstraction
    private final Format format;              // the bridge
    protected Report(Format format) { this.format = format; }
    public final String render(Data data) { return format.table(header(data), rows(data)); }
    protected abstract List<String> header(Data data);
    protected abstract List<List<String>> rows(Data data);
}
```

`n` reports and `m` formats are now `n + m` classes. JDBC is a bridge (your code against
`java.sql`, drivers implement it), and so is SLF4J over Logback or Log4j.

**Versus adapter.** An adapter fixes a mismatch after the fact; a bridge is designed up front so
both sides can grow. **Overuse:** if only one dimension really varies, a strategy (one
interface, one field) is enough.

## Flyweight: share what is the same

**Problem.** A document with a million characters, a map with a hundred thousand trees, a
spreadsheet with styled cells: most objects carry the same font, sprite or colour. One object
per instance wastes memory.

**Shape.** Split state into **intrinsic** (shared, immutable: the font, the sprite) and
**extrinsic** (per instance, passed in or kept outside: the position). A factory hands out one
shared object per distinct intrinsic value.

```java
record Style(boolean bold, String color) {}          // immutable, safe to share

final class Styles {
    private final Map<Style, Style> pool = new HashMap<>();
    Style of(boolean bold, String color) {
        return pool.computeIfAbsent(new Style(bold, color), key -> key);
    }
}
```

The JDK does this already: `Integer.valueOf` caches -128..127, string literals are interned,
`enum` constants and `Boolean.TRUE` are flyweights. **Rule:** a flyweight must be immutable,
or a change to one cell's style changes thousands. **Overuse:** measure first; for a few
hundred objects, sharing adds complexity for nothing.

## Mediator: many-to-many becomes many-to-one

**Problem.** Objects that react to each other in all directions: a form where the country
changes the postcode rule, which enables the submit button, which... Every object knows every
other, and a change ripples unpredictably.

**Shape.** The colleagues talk only to a **mediator**, which knows the rules of the
conversation. In a spreadsheet the cells are colleagues: a cell never holds the cells that
depend on it; the sheet keeps the dependency graph, recalculates dependents in topological
order and refuses cycles.

```java
final class Sheet {                                   // the mediator
    private final Map<String, Cell> cells = new HashMap<>();
    List<String> set(String name, String input) {
        // parse, refuse cycles, find dependents, recalculate them in order
    }
}
final class Cell { String input; Expr formula; double value; }   // knows no other cell
```

Other mediators: an air traffic controller, a chat room, a UI dialog that coordinates its
widgets, an MVC controller, Spring's `ApplicationEventPublisher` used as a hub. **Versus
observer:** observer broadcasts "this happened" to whoever listens; a mediator holds the
coordination logic. **Overuse:** a mediator that knows everything becomes a god object; keep
it to coordination.

## Memento: save state without exposing it

**Problem.** Undo, checkpoints, "cancel changes": you need to put an object back as it was,
but copying its fields from outside breaks encapsulation.

**Shape.** The **originator** creates an opaque **memento** with what it needs to restore
itself; the **caretaker** (an undo stack) keeps mementos without reading them.

```java
public final class Snapshot {                     // no public methods: only Sheet reads it
    final Map<String, String> inputs;
    Snapshot(Map<String, String> inputs) { this.inputs = Map.copyOf(inputs); }
}
public Snapshot save() { ... }
public void restore(Snapshot snapshot) { ... }
```

Package-private fields (Java), `internal` (C#), unexported fields (Go) or `#private` fields
(JavaScript) keep it opaque. **Versus command:** commands undo by reversing each step
(cheap, but every command needs an inverse); mementos restore a whole state (simple, but
memory grows with each snapshot). Editors often mix them: commands for small edits,
snapshots every N steps. Immutable data structures make mementos nearly free.

## Iterator: walk without exposing the structure

**Problem.** Callers need every element of a tree, a range or a page of results, without
knowing how it is stored, and sometimes without building the whole list.

**Shape.** An object with `hasNext`/`next` (Java `Iterator`), produced by `iterator()`
(`Iterable`, so `for-each` works). Modern languages write it as a **generator**: Python and
JavaScript `yield`, C# `yield return`, Go 1.23 range-over-func `iter.Seq`. Java uses an
inner class, or `Stream.iterate` and `Spliterator`.

```java
public Iterator<String> iterator() {
    return new Iterator<>() {
        private int row = firstRow; private char column = firstColumn;
        public boolean hasNext() { return row <= lastRow; }
        public String next() { /* compute the name, then move one cell */ }
    };
}
```

Iterators are **lazy**: the range `A1:Z99` yields 2,574 names without storing them, and a
caller that stops early pays only for what it read. Each call to `iterator()` starts a fresh
walk. **Pitfalls:** changing a collection while iterating it (`ConcurrentModificationException`),
and iterators over external resources that must be closed.

## Interpreter: a small language as objects

**Problem.** A small language appears in your domain: spreadsheet formulas, search filters,
pricing rules, feature-flag conditions. Strings with `if`/`switch` on operators grow wild.

**Shape.** One class per grammar rule; a sentence becomes a tree (an abstract syntax tree) of
those objects, and each node evaluates itself, given a **context** (the cell values).

```java
sealed interface Expr permits Num, Ref, Binary, Sum { double eval(ToDoubleFunction<String> cells); }
record Num(double value) implements Expr { public double eval(ToDoubleFunction<String> c) { return value; } }
record Ref(String name) implements Expr { public double eval(ToDoubleFunction<String> c) { return c.applyAsDouble(name); } }
record Binary(char op, Expr left, Expr right) implements Expr { ... }
```

A **recursive-descent parser** builds the tree: one method per rule, the lower rules binding
tighter (`expr` → `term` → `factor`), loops for left-associative operators. With sealed types
and pattern matching, you can also keep the nodes as data and write several interpreters
(evaluate, print, list references), as the Specification lesson does. **Overuse:** for a large
language use a parser generator (ANTLR) or an existing expression engine (SpEL, CEL), and
never invent a language when a few configuration values would do.

## Summary

| Pattern | Use it when | Sign of overuse |
| --- | --- | --- |
| Bridge | two dimensions vary independently | only one dimension varies |
| Flyweight | many objects share immutable state | few objects, or mutable state |
| Mediator | many objects coordinate in all directions | the mediator knows everything |
| Memento | you restore state without exposing it | snapshots of huge states with no limit |
| Iterator | callers walk a structure, maybe lazily | a plain list was fine |
| Interpreter | a small, stable language in the domain | a big language, or no language needed |

## Further reading

- Gamma, Helm, Johnson and Vlissides, "Design Patterns" (1994): the six chapters
- Refactoring.Guru, "Bridge": <https://refactoring.guru/design-patterns/bridge>
- Refactoring.Guru, "Flyweight": <https://refactoring.guru/design-patterns/flyweight>
- Refactoring.Guru, "Mediator": <https://refactoring.guru/design-patterns/mediator>
- Refactoring.Guru, "Memento": <https://refactoring.guru/design-patterns/memento>
- Refactoring.Guru, "Iterator": <https://refactoring.guru/design-patterns/iterator>
- Robert Nystrom, "Crafting Interpreters", chapters "Representing Code" and "Parsing Expressions": <https://craftinginterpreters.com/>
