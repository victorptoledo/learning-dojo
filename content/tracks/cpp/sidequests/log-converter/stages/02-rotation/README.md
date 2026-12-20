Merge a folder of rotated logs. Add to `logconv.hpp`:

```cpp
struct BadLine {
    std::string file;  // the file name, without its folder
    std::size_t line = 0;
    ParseError error;

    bool operator==(const BadLine&) const = default;
};

struct Merged {
    std::vector<Record> records;
    std::vector<BadLine> bad;
};

// stem.log and its rotations stem.log.1, stem.log.2, ... merged in time order.
std::expected<Merged, std::error_code> merge_dir(const std::filesystem::path& dir,
                                                 std::string_view stem);
```

- The files are `stem.log.1`, `stem.log.2`, ... up to the first number that does not exist,
  then `stem.log`, the live one. A higher number is older. None at all is an empty result.
- Lines end in `\n` or `\r\n`; empty lines are skipped. Line numbers count from 1 in each file
  and include the empty ones.
- The live file may be half written: a last line without its `\n` is left for the next run.
  In a rotated file it is a normal line.
- `records` is in time order. Records with the same time keep the order of the files (oldest
  first) and of their lines: a **stable** sort. `bad` keeps the order the lines were read.
- `dir` missing is `std::errc::no_such_file_or_directory`; not a folder is
  `std::errc::not_a_directory`.

Times from different offsets now sort correctly because you stored them in UTC. Ask
`std::filesystem::status` once and test the result, instead of asking the disk twice.
