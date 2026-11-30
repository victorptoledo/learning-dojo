Write `promptkit.py` with `load(path) -> Template` and the `TemplateError` the starter
declares (its `.problems` is a list of strings).

## The file format

```text
---
name: summarize
version: 3
variables: text, audience=engineers
---
## system
You write short summaries for {{audience}}.

## user
<text>
{{ text }}
</text>
```

- **Header:** the first line is `---`, then `key: value` lines, then `---`. `name` (lowercase
  letters, digits and `-`, starting with a letter) and `version` (a whole number from 1) are
  required; `variables` is optional: comma-separated names (`a-z`, digits, `_`, not starting
  with a digit), each either required (`text`) or optional with a default after `=`
  (`audience=engineers`; `tone=` is a default of `""`).
- **Sections:** a line `## system`, `## user` or `## assistant` starts a section, which becomes
  one message with that role, in file order (`assistant` sections are few-shot answers). Its
  content is the text up to the next section, stripped.
- **Placeholders:** `{{name}}`, with optional spaces inside the braces.

## `load` finds every problem at once

It raises `TemplateError` with all the problems it found, in this order and with these exact
texts:

| Problem | When |
|---|---|
| `no such file: PATH` | the file does not exist (alone) |
| `the file must start with a --- header`, `the header has no closing ---` | header shape |
| `unknown header key 'KEY'` | any key other than the three above |
| `the header needs a name (lowercase letters, digits and -)`, `the header needs a version (a whole number from 1)` | missing or malformed |
| `bad variable name 'NAME'` | a declared name that breaks the rule |
| `text before the first section` | non-blank text between the header and the first `##` |
| `unknown section 'ROLE'`, `system must be the first section` | per section, in file order |
| `no user section` | there is none |
| `undeclared variable 'NAME'` | a placeholder whose name is not declared, in order of first use |
| `unused variable 'NAME'` | a declared variable no placeholder uses, in declaration order |

A template that is not used the way it was declared is a bug waiting in production: catch it
when the file loads, not when a customer's request renders it.

## `Template`

`name`, `version` (an `int`), `variables` (a dict from name to default, `None` when required,
in declaration order) and `render(values: dict) -> list[dict]`, which returns
`[{"role": ..., "content": ...}, ...]`. Before rendering it raises `TemplateError` with every
problem: `missing variable 'NAME'` (required and not given, declaration order), `unexpected
variable 'NAME'` (given but not declared, sorted) and `variable 'NAME' must be a string`.
Defaults fill what is not given. Values go in **literally**: a value holding `{{text}}` is
not expanded again.

> [!TIP]
> One regular expression for the placeholders serves both `load` (which names are used) and
> `render` (`re.sub` with a function, which makes the single pass for you).
