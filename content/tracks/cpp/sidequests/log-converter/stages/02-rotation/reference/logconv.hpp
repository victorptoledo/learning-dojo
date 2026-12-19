#pragma once

#include <chrono>
#include <cstddef>
#include <expected>
#include <filesystem>
#include <string>
#include <string_view>
#include <system_error>
#include <utility>
#include <vector>

namespace dojo {

using Millis = std::chrono::sys_time<std::chrono::milliseconds>;

enum class Level { Debug, Info, Warn, Error };

struct Record {
    Millis at{};
    Level level = Level::Info;
    std::string message;
    std::vector<std::pair<std::string, std::string>> fields;

    bool operator==(const Record&) const = default;
};

enum class ParseErrorKind {
    BadTime,       // the timestamp is missing, malformed or not a real date and time
    BadLevel,      // not DEBUG, INFO, WARN or ERROR
    BadMessage,    // the message is not a quoted string
    Unterminated,  // a quoted string without its closing quote, or a bad escape
    BadField,      // a field that is not key=value
};

struct ParseError {
    std::size_t column = 0;  // counting from 1
    ParseErrorKind kind{};

    bool operator==(const ParseError&) const = default;
};

// One line: timestamp, level, quoted message, then key=value fields.
std::expected<Record, ParseError> parse_line(std::string_view line);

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

}  // namespace dojo
