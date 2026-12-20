#pragma once

#include <array>
#include <charconv>
#include <chrono>
#include <concepts>
#include <cstddef>
#include <cstdint>
#include <expected>
#include <filesystem>
#include <format>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <system_error>
#include <type_traits>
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

// CRC-32 (IEEE, reflected, 0xEDB88320) with a table built at compile time.
constexpr std::array<std::uint32_t, 256> make_crc_table() {
    std::array<std::uint32_t, 256> table{};
    for (std::uint32_t i = 0; i < 256; ++i) {
        std::uint32_t c = i;
        for (int bit = 0; bit < 8; ++bit) {
            c = (c & 1U) != 0 ? 0xEDB88320U ^ (c >> 1U) : c >> 1U;
        }
        table[i] = c;
    }
    return table;
}

inline constexpr std::array<std::uint32_t, 256> kCrcTable = make_crc_table();

constexpr std::uint32_t crc32(std::string_view text) {
    std::uint32_t crc = 0xFFFFFFFFU;
    for (const char ch : text) {
        const auto byte = static_cast<std::uint8_t>(ch);
        crc = kCrcTable[(crc ^ byte) & 0xFFU] ^ (crc >> 8U);
    }
    return crc ^ 0xFFFFFFFFU;
}

class LevelMask {
public:
    constexpr LevelMask() = default;
    constexpr explicit LevelMask(unsigned bits) : bits_(bits) {}
    constexpr bool contains(Level level) const {
        return (bits_ & (1U << static_cast<unsigned>(level))) != 0;
    }
    constexpr unsigned bits() const { return bits_; }
    constexpr bool operator==(const LevelMask&) const = default;

private:
    unsigned bits_ = 0;
};

constexpr std::optional<Level> level_named(std::string_view name) {
    if (name == "DEBUG") {
        return Level::Debug;
    }
    if (name == "INFO") {
        return Level::Info;
    }
    if (name == "WARN") {
        return Level::Warn;
    }
    if (name == "ERROR") {
        return Level::Error;
    }
    return std::nullopt;
}

// "*", "WARN|ERROR" or "INFO+" (INFO and above). Anything else throws, which in a constant
// expression is a compile error.
constexpr LevelMask parse_levels(std::string_view text) {
    if (text == "*") {
        return LevelMask{0b1111U};
    }
    if (text.ends_with('+')) {
        const auto level = level_named(text.substr(0, text.size() - 1));
        if (!level) {
            throw std::invalid_argument("unknown level");
        }
        unsigned bits = 0;
        for (auto i = static_cast<unsigned>(*level); i < 4; ++i) {
            bits |= 1U << i;
        }
        return LevelMask{bits};
    }
    unsigned bits = 0;
    while (true) {
        const auto bar = text.find('|');
        const auto level = level_named(text.substr(0, bar));
        if (!level) {
            throw std::invalid_argument("unknown level");
        }
        bits |= 1U << static_cast<unsigned>(*level);
        if (bar == std::string_view::npos) {
            break;
        }
        text.remove_prefix(bar + 1);
    }
    return LevelMask{bits};
}

template <class T>
struct is_duration : std::false_type {};
template <class Rep, class Period>
struct is_duration<std::chrono::duration<Rep, Period>> : std::true_type {};

// The types a field value can have.
template <class T>
concept Loggable = std::integral<T> || std::floating_point<T> || is_duration<T>::value ||
                   std::convertible_to<const T&, std::string_view>;

// The text of a field value, chosen at compile time from the type.
template <Loggable T>
std::string to_field(const T& value) {
    if constexpr (std::same_as<T, bool>) {
        return value ? "true" : "false";
    } else if constexpr (std::integral<T>) {
        std::array<char, 24> buffer{};
        const auto result = std::to_chars(buffer.data(), buffer.data() + buffer.size(), value);
        return std::string(buffer.data(), result.ptr);
    } else if constexpr (std::floating_point<T>) {
        return std::format("{}", value);
    } else if constexpr (is_duration<T>::value) {
        if constexpr (std::same_as<typename T::period, std::ratio<1>>) {
            return std::format("{}s", value.count());
        } else {
            return std::format(
                "{}ms", std::chrono::duration_cast<std::chrono::milliseconds>(value).count());
        }
    } else {
        return std::string(std::string_view(value));
    }
}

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

// Merges dir's logs, filters them, and writes `out` atomically (a temporary file, then rename).
std::expected<Stats, std::error_code> convert(const std::filesystem::path& dir,
                                              std::string_view stem,
                                              const std::filesystem::path& out,
                                              const Options& options);

}  // namespace dojo

// "{}" is the logfmt line parse_line reads back, "{:json}" one JSON object, "{:short}" the time
// of day, the level's letter and the message.
template <>
struct std::formatter<dojo::Record> {
    enum class Style { Logfmt, Json, Short };
    Style style = Style::Logfmt;

    constexpr auto parse(std::format_parse_context& ctx) {
        auto it = ctx.begin();
        const auto end = ctx.end();
        const auto rest = std::string_view(it, end);
        if (rest.starts_with("json")) {
            style = Style::Json;
            it += 4;
        } else if (rest.starts_with("short")) {
            style = Style::Short;
            it += 5;
        }
        if (it != end && *it != '}') {
            throw std::format_error("record format: {}, {:json} or {:short}");
        }
        return it;
    }

    std::format_context::iterator format(const dojo::Record& record,
                                         std::format_context& ctx) const;
};
