# Photo Sorter

Practice for *Checkpoint 4*. A phone names its photos `IMG_YYYYMMDD_<anything>.jpg`. Write the three
functions in `photos.cpp`. None of them throws when the file system says no.

| Function | Does |
| --- | --- |
| `photo_date(name)` | The date in the name, or `std::nullopt`. The name is `IMG_`, eight digits, `_`, at least one character and `.jpg`; the date must exist |
| `sort_photos(inbox, album)` | Moves each photo that is **directly** in `inbox` to `album/2026-03/<same name>`, and creates the folders it needs. Returns how many files it `moved` and `skipped` |
| `write_index(album)` | Writes `album/index.txt` with one line for each folder of the album, in name order: `2026-03: 2` (the number of regular files directly in it) |

The rules of `sort_photos`:

- A regular file that is not a photo is skipped and stays where it is.
- When the album already has a file with that name in that folder, the photo is **skipped**: never
  replace a file.
- Sub-folders of the inbox are ignored, and not counted.
- When the inbox is not a folder, or an operation fails, it stops and returns the
  `std::error_code`.

List the inbox into a vector **before** you move anything: a directory that changes while you walk it
gives unspecified results.

`write_index` writes a temporary file in the album and renames it over the old index, so nobody ever
reads half of it. It leaves no temporary file behind, and returns an error code that is empty on
success.

Tools: the `std::error_code` overloads of `std::filesystem`, `std::from_chars`, `year_month_day::ok()`,
`std::format("{:%Y-%m}", date)`, `std::ofstream`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
