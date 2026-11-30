# Sidequest: Document tree

The classic Visitor needs an `accept` method on every class and a visitor interface with one
method per class. Java 25 does it with a sealed hierarchy and a `switch` the compiler checks
for you. You build a small document model and the operations around it, in four stages:

1. **Composite:** a sealed `Node` tree of records whose compact constructors refuse broken
   nodes, and statistics computed with one exhaustive switch.
2. **Interpreters:** the same tree rendered as Markdown and as a numbered table of contents.
3. **Rewrites:** immutable transformations that rebuild only the path to what changed and share
   every other subtree.
4. **Builder:** a fluent builder that writes a nested document top to bottom.

How it is checked:

- The starter declares `Node` with its five records and `Stats`; each later stage names the
  classes and methods it adds. The tests compare whole trees with `assertEquals` (records
  compare by value) and use `assertSame` to prove what a rewrite did not copy.
- Plain Java 25, no libraries. `src/test` is yours.

When you are done, `[A]` copies a review prompt: ask an AI what adding a sixth node type (a
table) costs in your design, compared with the classic Visitor.
