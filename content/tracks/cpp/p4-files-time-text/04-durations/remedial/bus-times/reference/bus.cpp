#include "bus.hpp"

namespace dojo {

namespace {

bool is_digit(char c) {
    return c >= '0' && c <= '9';
}

int two_digits(std::string_view text) {
    return (text[0] - '0') * 10 + (text[1] - '0');
}

}  // namespace

std::expected<ClockTime, TimeError> parse_clock(std::string_view text) {
    if (text.size() != 5 || text[2] != ':' || !is_digit(text[0]) || !is_digit(text[1]) ||
        !is_digit(text[3]) || !is_digit(text[4])) {
        return std::unexpected(TimeError::BadFormat);
    }
    const int hour = two_digits(text.substr(0, 2));
    const int minute = two_digits(text.substr(3, 2));
    if (hour > 23 || minute > 59) {
        return std::unexpected(TimeError::BadTime);
    }
    return ClockTime{std::chrono::hours(hour) + std::chrono::minutes(minute)};
}

std::string clock_text(ClockTime time, bool twelve_hours) {
    const auto total = time.since_midnight.count();
    const auto hour = total / 60;
    const auto minute = total % 60;
    if (!twelve_hours) {
        return std::format("{:02}:{:02}", hour, minute);
    }
    return std::format("{}:{:02} {}", hour % 12 == 0 ? 12 : hour % 12, minute,
                       hour < 12 ? "am" : "pm");
}

std::chrono::minutes waiting(ClockTime now, ClockTime bus) {
    const auto left = bus.since_midnight - now.since_midnight;
    return left < std::chrono::minutes(0) ? left + std::chrono::days(1) : left;
}

std::optional<std::chrono::year_month_day> next_day(std::chrono::year_month_day date,
                                                    std::chrono::weekday weekday) {
    if (!date.ok()) {
        return std::nullopt;
    }
    const std::chrono::sys_days tomorrow = std::chrono::sys_days(date) + std::chrono::days(1);
    // The difference of two weekdays is always 0 to 6 days.
    return tomorrow + (weekday - std::chrono::weekday(tomorrow));
}

}  // namespace dojo
