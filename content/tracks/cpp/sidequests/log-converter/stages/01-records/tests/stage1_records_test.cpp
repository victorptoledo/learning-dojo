#include <gtest/gtest.h>

#include <chrono>
#include <string>
#include <utility>
#include <vector>

#include "logconv.hpp"
#include "logconv_testing.hpp"

using dojo::Level;
using dojo::parse_line;
using dojo::ParseError;
using dojo::ParseErrorKind;
using dojo_testing::utc;
using Fields = std::vector<std::pair<std::string, std::string>>;

namespace {

ParseError error_of(std::string_view line) {
    const auto record = parse_line(line);
    EXPECT_FALSE(record.has_value()) << line;
    return record ? ParseError{} : record.error();
}

}  // namespace

TEST(Stage1Records, ReadsTimeLevelMessageAndFields) {
    const auto record = parse_line(
        R"(2026-03-29T01:30:00.250+01:00 WARN "disk almost full" disk=sda1 used=91 path="/var/lib a")");
    ASSERT_TRUE(record.has_value());
    EXPECT_EQ(record->at, utc(2026, 3, 29, 0, 30, 0, 250));
    EXPECT_EQ(record->level, Level::Warn);
    EXPECT_EQ(record->message, "disk almost full");
    EXPECT_EQ(record->fields, (Fields{{"disk", "sda1"}, {"used", "91"}, {"path", "/var/lib a"}}));
}

TEST(Stage1Records, OffsetsMoveTheTimeToUtc) {
    EXPECT_EQ(parse_line(R"(2026-01-01T00:00:00Z INFO "x")")->at, utc(2026, 1, 1, 0, 0, 0));
    EXPECT_EQ(parse_line(R"(2025-12-31T21:30:00-03:00 INFO "x")")->at, utc(2026, 1, 1, 0, 30, 0));
    EXPECT_EQ(parse_line(R"(2024-02-29T23:59:59.999+00:00 DEBUG "x")")->at,
              utc(2024, 2, 29, 23, 59, 59, 999));
}

TEST(Stage1Records, EscapesInQuotedText) {
    const auto record =
        parse_line(R"(2026-01-01T00:00:00Z ERROR "say \"hi\"\n\tback\\slash" note="a \"b\"")");
    ASSERT_TRUE(record.has_value());
    EXPECT_EQ(record->level, Level::Error);
    EXPECT_EQ(record->message, "say \"hi\"\n\tback\\slash");
    EXPECT_EQ(record->fields, (Fields{{"note", "a \"b\""}}));
}

TEST(Stage1Records, NoFieldsIsFine) {
    const auto record = parse_line(R"(2026-01-01T00:00:00Z INFO "")");
    ASSERT_TRUE(record.has_value());
    EXPECT_EQ(record->message, "");
    EXPECT_TRUE(record->fields.empty());
}

TEST(Stage1Records, BadTimesAreReportedAtColumnOne) {
    for (const auto* line :
         {R"(2026-02-30T00:00:00Z INFO "x")", R"(2026-01-01T24:00:00Z INFO "x")",
          R"(2026-01-01 00:00:00Z INFO "x")", R"(2026-01-01T00:00:00 INFO "x")",
          R"(2026-01-01T00:00:00.5Z INFO "x")", R"(26-01-01T00:00:00Z INFO "x")", ""}) {
        EXPECT_EQ(error_of(line), (ParseError{1, ParseErrorKind::BadTime})) << line;
    }
}

TEST(Stage1Records, OtherErrorsSayWhere) {
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z NOTICE "x")"),
              (ParseError{22, ParseErrorKind::BadLevel}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO)"), (ParseError{22, ParseErrorKind::BadLevel}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO oops)"),
              (ParseError{27, ParseErrorKind::BadMessage}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "never ends)"),
              (ParseError{27, ParseErrorKind::Unterminated}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "a\q")"),
              (ParseError{29, ParseErrorKind::Unterminated}));
}

TEST(Stage1Records, FieldErrorsPointAtTheField) {
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m" =x)"),
              (ParseError{31, ParseErrorKind::BadField}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m" ok=1 Up=2)"),
              (ParseError{36, ParseErrorKind::BadField}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m" k=)"),
              (ParseError{31, ParseErrorKind::BadField}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m" k=1 )"),
              (ParseError{34, ParseErrorKind::BadField}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m"x=1)"),
              (ParseError{30, ParseErrorKind::BadField}));
    EXPECT_EQ(error_of(R"(2026-03-29T01:30:00Z INFO "m" k="open)"),
              (ParseError{33, ParseErrorKind::Unterminated}));
}
