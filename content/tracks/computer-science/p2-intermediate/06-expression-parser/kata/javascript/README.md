# Expression Parser (TypeScript)

Write the front end of a tiny language and a tree-walking interpreter for it, in `expr.ts`: a
**lexer**, a **recursive-descent parser** that builds an **AST**, a printer for the tree and an
**evaluator**. The token and node types, the two error classes and `BUILTINS` are already
written.

## The language

```text
expr   := term   (("+" | "-") term)*
term   := unary  (("*" | "/" | "%") unary)*
unary  := "-" unary | power
power  := atom ("^" unary)?
atom   := NUMBER | IDENT | IDENT "(" [expr ("," expr)*] ")" | "(" expr ")"
```

So `+ - * / %` are left-associative, `^` is right-associative and binds tighter than unary
minus on its left (`-2 ^ 2` is −4) while allowing one on its right (`2 ^ -1` is 0.5).

## The lexer

`tokenize(source): Token[]`. A `Token` has a `kind`, its `text` and the `pos` of its first
character:

| Kind | Matches |
| --- | --- |
| `"number"` | ASCII digits, optionally followed by `.` and more digits: `7`, `2.5` (not `3.` or `.5`) |
| `"ident"` | an ASCII letter or `_`, then letters, digits or `_` |
| `"op"` | one of `+ - * / % ^ ( ) ,` |
| `"eof"` | always the last token, with an empty text and the length of the source as its position |

Whitespace separates tokens. Any other character throws a `ParseError` with its position.

## The parser

`parse(source): Node` returns the tree of the **whole** input, built from nodes of the kinds
`"num"`, `"var"`, `"neg"`, `"binary"` and `"call"`. On bad input it throws a `ParseError` whose
`pos` is the position of the **token where the problem was found** (the last token for a
premature end), and whose message ends with `at position N` (the constructor already does
that).

`toSexpr(node): string` prints a tree as nested parentheses. Numbers are `number` values, and a
whole number is printed without a decimal point:

| Source | `toSexpr(parse(source))` |
| --- | --- |
| `a - b - c * 2 ^ 3 ^ 2` | `(- (- a b) (* c (^ 2 (^ 3 2))))` |
| `-max(x, 2.5)` | `(neg (call max x 2.5))` |
| `f()` | `(call f)` |

## The evaluator

`evaluate(node, env = {}): number` computes the value with `number` arithmetic: `/` is the real
division, `%` the remainder with the sign of the left operand (`%` in JavaScript) and `^` the
power (`**`). Variables come from `env` and functions from `BUILTINS` (`abs`, `min`, `max`,
`sqrt`), which also says how many arguments each one takes.

Floating-point arithmetic never complains: a division by zero gives infinity and the square
root of −1 gives NaN. Your evaluator must: it throws `EvalError` for an unknown variable or
function, a division or remainder by zero, `0 ^` a negative number, the wrong number of
arguments, and `sqrt` of a negative number.

## What the hidden tests check

Token positions, number and character rules, about twenty trees covering precedence,
associativity, unary minus, calls and nesting, the position of eleven kinds of syntax error,
evaluation and its errors, and 1,500 random trees: each is printed with as few parentheses as
possible, and parsing that text must give the same tree and the same value.

Run the visible tests with `npm test`.
