#include <gtest/gtest.h>

#include <chrono>
#include <format>
#include <string>
#include <string_view>

#include "bus.hpp"

using namespace std::chrono_literals;
using dojo::ClockTime;
using dojo::TimeError;

namespace {
std::string with(std::string_view pattern, ClockTime time) {
    return std::vformat(pattern, std::make_format_args(time));
}
}  // namespace

TEST(ParseClock, TheWholeDay) {
    EXPECT_EQ(dojo::parse_clock("00:00"), ClockTime{0min});
    EXPECT_EQ(dojo::parse_clock("23:59"), ClockTime{23h + 59min});
}

TEST(ParseClock, AnotherShapeIsABadFormat) {
    for (const auto* text :
         {"", "7:45", "07:4", "07-45", "07:455", " 7:45", "+7:45", "0a:00", "07:4b"}) {
        const auto time = dojo::parse_clock(text);
        ASSERT_FALSE(time.has_value()) << text;
        EXPECT_EQ(time.error(), TimeError::BadFormat) << text;
    }
}

TEST(ParseClock, ATimeThatDoesNotExist) {
    for (const auto* text : {"24:00", "12:60", "99:99"}) {
        const auto time = dojo::parse_clock(text);
        ASSERT_FALSE(time.has_value()) << text;
        EXPECT_EQ(time.error(), TimeError::BadTime) << text;
    }
}

TEST(ClockText, TwelveHours) {
    EXPECT_EQ(dojo::clock_text({0min}, true), "12:00 am");
    EXPECT_EQ(dojo::clock_text({7h + 5min}, true), "7:05 am");
    EXPECT_EQ(dojo::clock_text({12h}, true), "12:00 pm");
    EXPECT_EQ(dojo::clock_text({23h + 59min}, true), "11:59 pm");
}

TEST(Format, HasTheOption12) {
    EXPECT_EQ(with("bus at {:12}!", {19h + 5min}), "bus at 7:05 pm!");
    EXPECT_EQ(with("bus at {}!", {19h + 5min}), "bus at 19:05!");
    EXPECT_EQ(with("{:}", {5min}), "00:05");
}

TEST(Format, RefusesOtherOptions) {
    for (const auto* pattern : {"{:24}", "{:1}", "{:123}", "{:x}"}) {
        EXPECT_THROW(with(pattern, {5min}), std::format_error) << pattern;
    }
}

TEST(Waiting, GoesPastMidnight) {
    EXPECT_EQ(dojo::waiting({8h}, {8h + 12min}), 12min);
    EXPECT_EQ(dojo::waiting({23h + 50min}, {10min}), 20min);
    EXPECT_EQ(dojo::waiting({8h}, {8h}), 0min);
    EXPECT_EQ(dojo::waiting({8h + 1min}, {8h}), 23h + 59min);
}

TEST(NextDay, IsStrictlyAfter) {
    using namespace std::chrono;
    EXPECT_EQ(dojo::next_day(2026y / 12 / 31, Monday), 2027y / 1 / 4);
    EXPECT_EQ(dojo::next_day(2026y / 12 / 31, Friday), 2027y / 1 / 1);
    EXPECT_EQ(dojo::next_day(2026y / 12 / 31, Thursday), 2027y / 1 / 7);
    EXPECT_EQ(dojo::next_day(2028y / 2 / 28, Tuesday), 2028y / 2 / 29);
}

TEST(NextDay, NeedsARealDate) {
    using namespace std::chrono;
    EXPECT_EQ(dojo::next_day(2026y / 2 / 30, Monday), std::nullopt);
}
