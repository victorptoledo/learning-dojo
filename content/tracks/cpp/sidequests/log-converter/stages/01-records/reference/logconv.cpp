#include "logconv.hpp"

#include <algorithm>
#include <optional>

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

std::optional<Level> level_named(std::string_view name) {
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

}  // namespace dojo
