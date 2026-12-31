#include "bus.hpp"

#include <stdexcept>

namespace dojo {

std::expected<ClockTime, TimeError> parse_clock(std::string_view text) {
    (void)text;
    throw std::logic_error("todo: write parse_clock");
}

std::string clock_text(ClockTime time, bool twelve_hours) {
    (void)time;
    (void)twelve_hours;
    throw std::logic_error("todo: write clock_text");
}

std::chrono::minutes waiting(ClockTime now, ClockTime bus) {
    (void)now;
    (void)bus;
    throw std::logic_error("todo: write waiting");
}

std::optional<std::chrono::year_month_day> next_day(std::chrono::year_month_day date,
                                                    std::chrono::weekday weekday) {
    (void)date;
    (void)weekday;
    throw std::logic_error("todo: write next_day");
}

}  // namespace dojo
