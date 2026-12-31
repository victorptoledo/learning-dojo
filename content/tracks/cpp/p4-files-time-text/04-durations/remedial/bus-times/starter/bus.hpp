#pragma once

#include <chrono>
#include <expected>
#include <format>
#include <optional>
#include <string>
#include <string_view>

namespace dojo {

enum class TimeError { BadFormat, BadTime };

// A time of day.
struct ClockTime {
    std::chrono::minutes since_midnight{0};

    bool operator==(const ClockTime&) const = default;
};

// Reads "07:45", and nothing else.
std::expected<ClockTime, TimeError> parse_clock(std::string_view text);

// "07:45", or "7:45 am".
std::string clock_text(ClockTime time, bool twelve_hours);

// The minutes until the clock shows bus.
std::chrono::minutes waiting(ClockTime now, ClockTime bus);

// The first such weekday after the date.
std::optional<std::chrono::year_month_day> next_day(std::chrono::year_month_day date,
                                                    std::chrono::weekday weekday);

}  // namespace dojo

template <>
struct std::formatter<dojo::ClockTime> {
    bool twelve_hours = false;

    // Reads the option: nothing, or "12".
    constexpr auto parse(std::format_parse_context& context) {
        return context.begin();  // todo: accept "12", and throw std::format_error for the rest
    }

    auto format(dojo::ClockTime time, std::format_context& context) const {
        return std::format_to(context.out(), "{}", dojo::clock_text(time, twelve_hours));
    }
};
