Put it together. Add to `logconv.hpp`:

```cpp
enum class Format { Logfmt, Json, Short };

struct Options {
    LevelMask levels = parse_levels("*");
    std::optional<Millis> from;  // included
    std::optional<Millis> to;    // excluded
    Format format = Format::Logfmt;
    bool dedupe = true;
};

struct Stats {
    std::size_t read = 0;        // records and bad lines
    std::size_t bad = 0;         // lines that did not parse
    std::size_t filtered = 0;    // records outside the levels or the window
    std::size_t duplicates = 0;  // records whose logfmt line was already written
    std::size_t written = 0;

    bool operator==(const Stats&) const = default;
};

// Merges dir's logs, filters them, and writes `out` atomically.
std::expected<Stats, std::error_code> convert(const std::filesystem::path& dir,
                                              std::string_view stem,
                                              const std::filesystem::path& out,
                                              const Options& options);
```

- Records go out in the order `merge_dir` gives, one per line ending in `\n`, in the chosen
  style. A record outside `levels`, before `from` or at or after `to` is filtered.
- With `dedupe`, a record whose logfmt line was already written is skipped. Use your `crc32`
  as the hash of a set of the written lines (`std::unordered_set<std::string, LineHash>`,
  with a `LineHash` that calls it). A set of checksums alone is not enough: two different
  lines share a CRC-32 far sooner than you would think (even odds after about 77,000
  distinct lines), and one record would vanish. The set compares the lines when their
  hashes collide.
- `out` is replaced **atomically**: write `out` plus `.tmp`, flush and check the stream, then
  `std::filesystem::rename` it over `out`. On any error the old `out` is untouched and no
  temporary file stays behind.
- Errors from `merge_dir` come back as they are; an output that cannot be written is an error
  too.
