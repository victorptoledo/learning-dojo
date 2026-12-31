#include <gtest/gtest.h>

#include <chrono>
#include <cstddef>
#include <ranges>
#include <string>
#include <vector>

#include "hike.hpp"

namespace {
std::vector<int> all(std::string_view text) {
    return dojo::heights(text) | std::ranges::to<std::vector>();
}
using Ints = std::vector<int>;
}  // namespace

TEST(Heights, SplitsOnAnyWhiteSpace) {
    EXPECT_EQ(all("\n 1\t2  3\r\n-4\n"), (Ints{1, 2, 3, -4}));
}

TEST(Heights, SkipsWhatIsNotAnInt) {
    EXPECT_EQ(all("12m 3.5 x7 99999999999 - 8"), (Ints{8}));
    EXPECT_TRUE(all("").empty());
    EXPECT_TRUE(all("  \n").empty());
}

TEST(Heights, IsLazy) {
    std::string text;
    for (int i = 0; i < 3'000'000; ++i) {
        text += "7 ";
    }
    const auto start = std::chrono::steady_clock::now();
    int sum = 0;
    for (int round = 0; round < 2000; ++round) {
        for (const int h : dojo::heights(text) | std::views::take(2)) {
            sum += h;
        }
    }
    EXPECT_EQ(sum, 28000);
    EXPECT_LT(std::chrono::steady_clock::now() - start, std::chrono::seconds(4))
        << "read a word only when the loop asks for it";
}

TEST(DayTotals, TheLastGroupMayBeShorter) {
    EXPECT_EQ(dojo::day_totals(Ints{5, 7, 3, 9, 1}, 2), (Ints{12, 12, 1}));
    EXPECT_EQ(dojo::day_totals(Ints{5, 7}, 1), (Ints{5, 7}));
}

TEST(DayTotals, OddSizes) {
    EXPECT_TRUE(dojo::day_totals(Ints{5, 7}, 0).empty());
    EXPECT_TRUE(dojo::day_totals(Ints{}, 3).empty());
    EXPECT_EQ(dojo::day_totals(Ints{5, 7}, static_cast<std::size_t>(-1)), (Ints{12}));
}

TEST(Climbs, KeepsRunsOfTwoOrMore) {
    const std::vector<Ints> expected{{1, 4, 9}, {2, 6}};
    EXPECT_EQ(dojo::climbs(Ints{1, 4, 9, 2, 2, 6, 5}), expected);
}

TEST(Climbs, NoneInAFlatOrFallingHike) {
    EXPECT_TRUE(dojo::climbs(Ints{5, 5, 4, 3}).empty());
    EXPECT_TRUE(dojo::climbs(Ints{5}).empty());
    EXPECT_TRUE(dojo::climbs(Ints{}).empty());
}

TEST(NamesAbove, SortedWithoutRepeats) {
    const std::vector<dojo::Peak> peaks{
        {"Torre", 1993}, {"Pico", 2351}, {"Larouco", 1535}, {"Pico", 2350}, {"Aneto", 3404}};
    EXPECT_EQ(dojo::names_above(peaks, 1993), (std::vector<std::string>{"Aneto", "Pico"}));
    EXPECT_TRUE(dojo::names_above(peaks, 9000).empty());
}
