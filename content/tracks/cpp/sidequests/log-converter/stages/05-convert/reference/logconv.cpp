#include "logconv.hpp"

#include <algorithm>
#include <fstream>
#include <optional>
#include <string>
#include <unordered_set>

namespace dojo {

namespace {

using std::chrono::days;
using std::chrono::hours;
using std::chrono::milliseconds;
using std::chrono::minutes;
using std::chrono::seconds;

// Reads exactly `width` digits at `pos` of `text`.
std::optional<int> digits(std::string_view text, std::size_t pos, std::size_t width) {
    if (pos + width > text.size()) {
        return std::nullopt;
    }
    int value = 0;
    for (const char c : text.substr(pos, width)) {
        if (c < '0' || c > '9') {
            return std::nullopt;
        }
        value = value * 10 + (c - '0');
    }
    return value;
}

bool at_char(std::string_view text, std::size_t pos, char expected) {
    return pos < text.size() && text[pos] == expected;
}

// YYYY-MM-DDTHH:MM:SS[.mmm](Z|+HH:MM|-HH:MM) at the start of text; the length read.
std::optional<std::pair<Millis, std::size_t>> parse_time(std::string_view text) {
    const auto year = digits(text, 0, 4);
    const auto month = digits(text, 5, 2);
    const auto day = digits(text, 8, 2);
    const auto hour = digits(text, 11, 2);
    const auto minute = digits(text, 14, 2);
    const auto second = digits(text, 17, 2);
    if (!year || !month || !day || !hour || !minute || !second || !at_char(text, 4, '-') ||
        !at_char(text, 7, '-') || !at_char(text, 10, 'T') || !at_char(text, 13, ':') ||
        !at_char(text, 16, ':')) {
        return std::nullopt;
    }
    const std::chrono::year_month_day date{std::chrono::year{*year},
                                           std::chrono::month{static_cast<unsigned>(*month)},
                                           std::chrono::day{static_cast<unsigned>(*day)}};
    if (!date.ok() || *hour > 23 || *minute > 59 || *second > 59) {
        return std::nullopt;
    }
    std::size_t pos = 19;
    int millis = 0;
    if (at_char(text, pos, '.')) {
        const auto fraction = digits(text, pos + 1, 3);
        if (!fraction) {
            return std::nullopt;
        }
        millis = *fraction;
        pos += 4;
    }
    minutes offset{0};
    if (at_char(text, pos, 'Z')) {
        pos += 1;
    } else if (at_char(text, pos, '+') || at_char(text, pos, '-')) {
        const auto off_h = digits(text, pos + 1, 2);
        const auto off_m = digits(text, pos + 4, 2);
        if (!off_h || !off_m || !at_char(text, pos + 3, ':') || *off_h > 23 || *off_m > 59) {
            return std::nullopt;
        }
        offset = hours{*off_h} + minutes{*off_m};
        if (text[pos] == '-') {
            offset = -offset;
        }
        pos += 6;
    } else {
        return std::nullopt;
    }
    const Millis at = std::chrono::sys_days{date} + hours{*hour} + minutes{*minute} +
                      seconds{*second} + milliseconds{millis} - offset;
    return std::pair{at, pos};
}

// A quoted string at `pos` (which holds the opening quote); its text and the position after it.
std::expected<std::pair<std::string, std::size_t>, ParseError> quoted(std::string_view line,
                                                                      std::size_t pos) {
    std::string out;
    for (std::size_t i = pos + 1; i < line.size(); ++i) {
        const char c = line[i];
        if (c == '"') {
            return std::pair{out, i + 1};
        }
        if (c != '\\') {
            out += c;
            continue;
        }
        if (i + 1 == line.size()) {
            break;
        }
        switch (line[++i]) {
            case '"':
                out += '"';
                break;
            case '\\':
                out += '\\';
                break;
            case 'n':
                out += '\n';
                break;
            case 't':
                out += '\t';
                break;
            default:
                return std::unexpected(ParseError{i, ParseErrorKind::Unterminated});
        }
    }
    return std::unexpected(ParseError{pos + 1, ParseErrorKind::Unterminated});
}

bool key_char(char c) {
    return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_' || c == '.';
}

}  // namespace

std::expected<Record, ParseError> parse_line(std::string_view line) {
    Record record;
    const auto time = parse_time(line);
    if (!time || !at_char(line, time->second, ' ')) {
        return std::unexpected(ParseError{1, ParseErrorKind::BadTime});
    }
    record.at = time->first;
    std::size_t pos = time->second + 1;
    const auto level_end = std::min(line.find(' ', pos), line.size());
    const auto level = level_named(line.substr(pos, level_end - pos));
    if (!level || level_end == line.size()) {
        return std::unexpected(ParseError{pos + 1, ParseErrorKind::BadLevel});
    }
    record.level = *level;
    pos = level_end + 1;
    if (!at_char(line, pos, '"')) {
        return std::unexpected(ParseError{pos + 1, ParseErrorKind::BadMessage});
    }
    auto message = quoted(line, pos);
    if (!message) {
        return std::unexpected(message.error());
    }
    record.message = std::move(message->first);
    pos = message->second;
    while (pos < line.size()) {
        if (line[pos] != ' ' || pos + 1 == line.size()) {
            return std::unexpected(ParseError{pos + 1, ParseErrorKind::BadField});
        }
        const std::size_t start = ++pos;
        while (pos < line.size() && key_char(line[pos])) {
            ++pos;
        }
        if (pos == start || !at_char(line, pos, '=')) {
            return std::unexpected(ParseError{start + 1, ParseErrorKind::BadField});
        }
        std::string key(line.substr(start, pos - start));
        ++pos;
        if (at_char(line, pos, '"')) {
            auto value = quoted(line, pos);
            if (!value) {
                return std::unexpected(value.error());
            }
            record.fields.emplace_back(std::move(key), std::move(value->first));
            pos = value->second;
            continue;
        }
        const std::size_t value_start = pos;
        while (pos < line.size() && line[pos] != ' ' && line[pos] != '"' && line[pos] != '=') {
            ++pos;
        }
        if (pos == value_start || (pos < line.size() && line[pos] != ' ')) {
            return std::unexpected(ParseError{start + 1, ParseErrorKind::BadField});
        }
        record.fields.emplace_back(std::move(key),
                                   std::string(line.substr(value_start, pos - value_start)));
    }
    return record;
}

std::expected<Merged, std::error_code> merge_dir(const std::filesystem::path& dir,
                                                 std::string_view stem) {
    namespace fs = std::filesystem;
    std::error_code error;
    const auto status = fs::status(dir, error);
    if (!fs::exists(status)) {
        return std::unexpected(std::make_error_code(std::errc::no_such_file_or_directory));
    }
    if (!fs::is_directory(status)) {
        return std::unexpected(std::make_error_code(std::errc::not_a_directory));
    }
    // Oldest first: the highest rotation number, down to the live file.
    const std::string live = std::string(stem) + ".log";
    std::vector<std::string> files;
    for (int n = 1; fs::exists(dir / (live + "." + std::to_string(n)), error); ++n) {
        files.insert(files.begin(), live + "." + std::to_string(n));
    }
    if (fs::exists(dir / live, error)) {
        files.push_back(live);
    }

    std::vector<Record> records;
    Merged merged;
    for (const auto& name : files) {
        std::ifstream in(dir / name, std::ios::binary);
        if (!in) {
            return std::unexpected(std::make_error_code(std::errc::permission_denied));
        }
        std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        const bool live_file = name == live;
        std::size_t number = 0;
        std::size_t start = 0;
        while (start < text.size()) {
            const auto newline = text.find('\n', start);
            if (newline == std::string::npos && live_file) {
                break;  // still being written: the next run reads it whole
            }
            const auto end = newline == std::string::npos ? text.size() : newline;
            std::string_view line(text.data() + start, end - start);
            start = end + 1;
            ++number;
            if (line.ends_with('\r')) {
                line.remove_suffix(1);
            }
            if (line.empty()) {
                continue;
            }
            auto record = parse_line(line);
            if (record) {
                records.push_back(std::move(*record));
            } else {
                merged.bad.push_back({name, number, record.error()});
            }
        }
    }
    // Stable: records of the same millisecond keep their file and line order.
    std::ranges::stable_sort(records, {}, &Record::at);
    merged.records = std::move(records);
    return merged;
}

namespace {

// The written lines hashed by their CRC-32: the set compares the lines themselves when two
// checksums collide, so a collision never drops a record.
struct LineHash {
    std::size_t operator()(const std::string& line) const noexcept { return crc32(line); }
};

}  // namespace

std::expected<Stats, std::error_code> convert(const std::filesystem::path& dir,
                                              std::string_view stem,
                                              const std::filesystem::path& out,
                                              const Options& options) {
    namespace fs = std::filesystem;
    auto merged = merge_dir(dir, stem);
    if (!merged) {
        return std::unexpected(merged.error());
    }
    Stats stats;
    stats.bad = merged->bad.size();
    stats.read = merged->records.size() + stats.bad;
    fs::path temporary = out;
    temporary += ".tmp";
    {
        std::ofstream file(temporary, std::ios::binary | std::ios::trunc);
        if (!file) {
            return std::unexpected(std::make_error_code(std::errc::no_such_file_or_directory));
        }
        std::unordered_set<std::string, LineHash> seen;
        for (const auto& record : merged->records) {
            if (!options.levels.contains(record.level) ||
                (options.from && record.at < *options.from) ||
                (options.to && record.at >= *options.to)) {
                ++stats.filtered;
                continue;
            }
            const std::string line = std::format("{}", record);
            if (options.dedupe && !seen.insert(line).second) {
                ++stats.duplicates;
                continue;
            }
            switch (options.format) {
                case Format::Logfmt:
                    file << line << '\n';
                    break;
                case Format::Json:
                    file << std::format("{:json}", record) << '\n';
                    break;
                case Format::Short:
                    file << std::format("{:short}", record) << '\n';
                    break;
            }
            ++stats.written;
        }
        file.flush();
        if (!file) {
            std::error_code ignored;
            fs::remove(temporary, ignored);
            return std::unexpected(std::make_error_code(std::errc::io_error));
        }
    }
    std::error_code error;
    fs::rename(temporary, out, error);
    if (error) {
        std::error_code ignored;
        fs::remove(temporary, ignored);
        return std::unexpected(error);
    }
    return stats;
}

}  // namespace dojo

namespace {

char level_letter(dojo::Level level) {
    switch (level) {
        case dojo::Level::Debug:
            return 'D';
        case dojo::Level::Info:
            return 'I';
        case dojo::Level::Warn:
            return 'W';
        case dojo::Level::Error:
            return 'E';
    }
    return '?';
}

std::string_view level_word(dojo::Level level) {
    switch (level) {
        case dojo::Level::Debug:
            return "DEBUG";
        case dojo::Level::Info:
            return "INFO";
        case dojo::Level::Warn:
            return "WARN";
        case dojo::Level::Error:
            return "ERROR";
    }
    return "?";
}

std::string logfmt_quoted(std::string_view text) {
    std::string out = "\"";
    for (const char c : text) {
        switch (c) {
            case '"':
                out += "\\\"";
                break;
            case '\\':
                out += "\\\\";
                break;
            case '\n':
                out += "\\n";
                break;
            case '\t':
                out += "\\t";
                break;
            default:
                out += c;
        }
    }
    return out + '"';
}

bool needs_quotes(std::string_view value) {
    return value.empty() || value.find_first_of(" \"=\\\n\t") != std::string_view::npos;
}

std::string json_string(std::string_view text) {
    std::string out = "\"";
    for (const char c : text) {
        const auto byte = static_cast<unsigned char>(c);
        if (c == '"') {
            out += "\\\"";
        } else if (c == '\\') {
            out += "\\\\";
        } else if (c == '\n') {
            out += "\\n";
        } else if (c == '\t') {
            out += "\\t";
        } else if (byte < 0x20) {
            out += std::format("\\u{:04x}", byte);
        } else {
            out += c;
        }
    }
    return out + '"';
}

}  // namespace

std::format_context::iterator std::formatter<dojo::Record>::format(const dojo::Record& record,
                                                                   std::format_context& ctx) const {
    const auto at = std::format("{:%FT%T}Z", record.at);
    std::string out;
    if (style == Style::Short) {
        out = std::format("{:%T} {} {}", std::chrono::floor<std::chrono::seconds>(record.at),
                          level_letter(record.level), record.message);
    } else if (style == Style::Json) {
        std::string level(level_word(record.level));
        std::ranges::transform(level, level.begin(),
                               [](char c) { return static_cast<char>(c + 32); });
        out = std::format(R"({{"at":"{}","level":"{}","message":{},"fields":{{)", at, level,
                          json_string(record.message));
        bool first = true;
        for (const auto& [key, value] : record.fields) {
            out += std::format("{}{}:{}", first ? "" : ",", json_string(key), json_string(value));
            first = false;
        }
        out += "}}";
    } else {
        out = std::format("{} {} {}", at, level_word(record.level), logfmt_quoted(record.message));
        for (const auto& [key, value] : record.fields) {
            out += std::format(" {}={}", key, needs_quotes(value) ? logfmt_quoted(value) : value);
        }
    }
    return std::ranges::copy(out, ctx.out()).out;
}
