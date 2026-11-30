A team keeps dozens of prompts, in versions, and repeats the same rules in many of them.
Add three things to `promptkit.py`.

## Partials

`{{> name}}` (optional spaces) inside a section is replaced, **when the file loads**, by the
stripped text of `partials/name.md` next to the template file. A partial may include other
partials, and its placeholders count as the template's own (they must be declared, and they
make a variable "used"). Problems, added to the others of `load`:

- `no partial 'NAME'` when the file does not exist;
- `partial cycle: a -> b -> a` when a partial includes itself through others (the chain from
  the first partial the section included).

## The `xml` filter

`{{ name | xml }}` inserts the value with `&`, `<` and `>` escaped (`html.escape(value,
quote=False)`), so user text cannot close the `<document>` tag the prompt put around it.
Any other filter name is a load problem: `unknown filter 'NAME'`. Without a filter the value
still goes in as it is.

## `Library(folder)`

Loads every `*.prompt` file of the folder (not its subfolders), in name order. When any file
fails, it raises one `TemplateError` with every problem of every file, each prefixed by the
file name: `broken.prompt: no user section`. Two files with the same name and version are a
problem of the second one: `b.prompt: duplicate prompt 'summarize' version 2`.

| Method | Returns |
|---|---|
| `names()` | the prompt names, sorted, each once |
| `get(name)` | the highest version of that prompt |
| `get(name, version)` | that version; `TemplateError(["no prompt 'NAME' version N"])` when it is missing, `TemplateError(["no prompt 'NAME'"])` when the name is |

> [!TIP]
> Expand the partials before you look for placeholders, and carry the chain of names you are
> inside of down the recursion: that one tuple finds the cycles and prints them.
