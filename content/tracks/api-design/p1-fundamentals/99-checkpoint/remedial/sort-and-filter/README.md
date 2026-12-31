# Sort and Filter

Practice for *Checkpoint 1*. Clients want `GET /books?genre=crime,sf&sort=-year,title&fields=title,year`. Whoever puts such words directly into a query lets strangers choose any column. Write `BookQuery.parse(String query)` with **lists of what is allowed**.

| Parameter | Meaning |
| --- | --- |
| `genre` | one or more genres with commas; without it, all genres |
| `sort` | fields with commas, a `-` in front means from large to small. Allowed: `title`, `year`, `price`. Without it: `title` |
| `fields` | what the answer has. Allowed: `id`, `title`, `year`, `price`, `genre`. Without it, all of them in this order |

It returns a `BookQuery(genres, sort, fields)`. `sort` is a list of `Sort(field, descending)`.

- **The id is always the last sort field** (not descending), so that two books of the same year have the same order on every page. A client cannot ask for `id` in `sort`.
- Values are percent-decoded, and `+` is a space: `genre=science+fiction`. Decode **after** you cut the string at `&`, `=` and `,`: then `rock%2C+pop` is one genre with a comma.
- Collect all mistakes and throw one `BadQuery` with the list, in the order of the query string:

| Mistake | Text |
| --- | --- |
| a parameter that does not exist | `unknown parameter: colour` |
| a parameter that is there twice | `sort is there twice` |
| a field that is not allowed | `cannot sort by secret`, `unknown field: secret` |
| the same field twice in one list | `sort has year twice`, `fields has year twice` |
| an empty value or an empty part of a list | `genre has an empty value` |

`null` and `""` are the query without parameters.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
