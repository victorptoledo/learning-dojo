#include <gtest/gtest.h>

#include <chrono>
#include <cstdint>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "logconv.hpp"

using dojo::crc32;
using dojo::Level;
using dojo::LevelMask;
using dojo::parse_levels;
using dojo::to_field;

// Everything here must be usable in a constant expression.
static_assert(crc32("") == 0);
static_assert(crc32("123456789") == 0xCBF43926U);
static_assert(dojo::kCrcTable[1] == 0x77073096U);
static_assert(parse_levels("*") == LevelMask{0b1111U});
static_assert(parse_levels("WARN|ERROR").contains(Level::Error));
static_assert(!parse_levels("WARN|ERROR").contains(Level::Info));
static_assert(parse_levels("INFO+") == LevelMask{0b1110U});
static_assert(parse_levels("DEBUG") == LevelMask{0b0001U});

namespace {

constexpr LevelMask kAlerts = parse_levels("ERROR+");

template <class T>
concept FieldType = requires(const T& value) { to_field(value); };

}  // namespace

TEST(Stage4CompileTime, Crc32MatchesTheStandardCheckValues) {
    EXPECT_EQ(crc32("The quick brown fox jumps over the lazy dog"), 0x414FA339U);
    const std::string runtime = "a";
    EXPECT_EQ(crc32(runtime), 0xE8B7BE43U);
}

TEST(Stage4CompileTime, LevelMasks) {
    EXPECT_EQ(kAlerts.bits(), 0b1000U);
    EXPECT_EQ(parse_levels("ERROR|DEBUG|ERROR").bits(), 0b1001U);
    EXPECT_EQ(parse_levels("WARN+").bits(), 0b1100U);
    EXPECT_FALSE(LevelMask{}.contains(Level::Debug));
}

TEST(Stage4CompileTime, BadLevelTextsThrowAtRunTime) {
    for (const std::string_view text : {"", "NOTICE", "WARN|", "|WARN", "+", "info+", "WARN++"}) {
        EXPECT_THROW((void)parse_levels(text), std::invalid_argument) << text;
    }
}

TEST(Stage4CompileTime, FieldTextsByType) {
    using namespace std::chrono_literals;
    EXPECT_EQ(to_field(true), "true");
    EXPECT_EQ(to_field(false), "false");
    EXPECT_EQ(to_field(-42), "-42");
    EXPECT_EQ(to_field(std::uint64_t{18446744073709551615ULL}), "18446744073709551615");
    EXPECT_EQ(to_field(0.25), "0.25");
    EXPECT_EQ(to_field(3s), "3s");
    EXPECT_EQ(to_field(250ms), "250ms");
    EXPECT_EQ(to_field(2min), "120000ms");
    EXPECT_EQ(to_field(std::string("text")), "text");
    EXPECT_EQ(to_field("literal"), "literal");
    EXPECT_EQ(to_field(std::string_view("view")), "view");
}

TEST(Stage4CompileTime, OtherTypesAreRefusedAtCompileTime) {
    EXPECT_TRUE(FieldType<int>);
    EXPECT_TRUE(FieldType<std::chrono::seconds>);
    EXPECT_TRUE(FieldType<const char*>);
    EXPECT_FALSE(FieldType<std::vector<int>>);
    EXPECT_FALSE(FieldType<Level>);
    EXPECT_FALSE(FieldType<void*>);
}
