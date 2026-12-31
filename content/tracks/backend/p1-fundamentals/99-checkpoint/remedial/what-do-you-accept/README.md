# What Do You Accept?

Practice for *Checkpoint 1*. A report can be JSON, CSV or HTML. The client says in the `Accept` header what it wants: `text/html, application/json;q=0.9, */*;q=0.1`. Write `Accept.choose(String header, List<String> offered)`: it returns the best type that you can offer, or empty (then you answer `406`).

The header is a list with commas. Each part has a type and maybe `;q=` with a weight from 0 to 1. Without a weight it is `1`.

1. For each offered type find its weight. The **most exact** part of the header counts, not the best one: `text/csv` is more exact than `text/*`, and that is more exact than `*/*`. A type without any fitting part has the weight 0.
2. The type with the highest weight wins. With the same weight, the one that comes first in `offered` wins: the server lists its favourite first.
3. The weight 0 means "not this one": `text/html;q=0, */*`.

- No header (`null` or only spaces): everything is fine, so the first offered type.
- Types have no case, and spaces around `,` `;` `=` do not matter. Other parameters such as `;charset=utf-8` or `;version=1` are ignored.
- A part that makes no sense (`json`, `text/`, `*/json`, `q=high`, a weight above 1) is ignored alone. The others still count. If then nothing is left, nothing fits.
- When the most exact type is there twice, its highest weight counts.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
