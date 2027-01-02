# Expression Parser (C#)

Write the front end of a tiny language and a tree-walking interpreter for it, in `Expr.cs`: a
**lexer**, a **recursive-descent parser** that builds an **AST**, a printer for the tree and an
**evaluator**. The token and node types, the two exceptions and `Builtins` are already written.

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

`IReadOnlyList<Token> Tokenize(string source)`. A `Token` has a `Kind`, its `Text` and the
`Pos` of its first character:

| Kind | Matches |
| --- | --- |
| `Number` | ASCII digits, optionally followed by `.` and more digits: `7`, `2.5` (not `3.` or `.5`) |
| `Ident` | an ASCII letter or `_`, then letters, digits or `_` |
| `Op` | one of `+ - * / % ^ ( ) ,` |
| `Eof` | always the last token, with an empty text and the length of the source as its position |

Whitespace separates tokens. Any other character throws a `ParseException` with its position.

## The parser

`Node Parse(string source)` returns the tree of the **whole** input, built from the records
`Num`, `Var`, `Neg`, `Binary` and `Call`. On bad input it throws a `ParseException` whose `Pos`
is the position of the **token where the problem was found** (the last token for a premature
end), and whose message ends with `at position N` (the constructor already does that).

`string ToSexpr(Node node)` prints a tree as nested parentheses. Numbers are `double` values,
and a whole number is printed without a decimal point:

| Source | `ToSexpr(Parse(source))` |
| --- | --- |
| `a - b - c * 2 ^ 3 ^ 2` | `(- (- a b) (* c (^ 2 (^ 3 2))))` |
| `-max(x, 2.5)` | `(neg (call max x 2.5))` |
| `f()` | `(call f)` |

## The evaluator

`double Evaluate(Node node, IReadOnlyDictionary<string, double>? env = null)` computes the
value with `double` arithmetic: `/` is the real division, `%` the remainder with the sign of
the left operand (`%` in C#) and `^` the power (`Math.Pow`). Variables come from `env` and
functions from `Builtins` (`abs`, `min`, `max`, `sqrt`), which also says how many arguments
each one takes.

Floating-point arithmetic never complains: a division by zero gives infinity and the square
root of −1 gives NaN. Your evaluator must: it throws `EvalException` for an unknown variable or
function, a division or remainder by zero, `0 ^` a negative number, the wrong number of
arguments, and `sqrt` of a negative number.

## What the hidden tests check

Token positions, number and character rules, about twenty trees covering precedence,
associativity, unary minus, calls and nesting, the position of eleven kinds of syntax error,
evaluation and its errors, and 1,500 random trees: each is printed with as few parentheses as
possible, and parsing that text must give the same tree and the same value.

Run the visible tests with `dotnet test`.
