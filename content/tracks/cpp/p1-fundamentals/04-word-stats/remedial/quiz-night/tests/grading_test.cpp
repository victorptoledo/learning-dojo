#include <gtest/gtest.h>

#include <map>
#include <string>
#include <vector>

#include "quiz.hpp"

using Strings = std::vector<std::string>;

namespace {
const std::vector<dojo::Answer> kAnswers{
    {"owls", 5}, {"foxes", 7}, {"owls", 2}, {"bats", 1}, {"newts", 9}};
}

TEST(Split, KeepsEmptyParts) {
    EXPECT_EQ(dojo::split("a,,b", ','), (Strings{"a", "", "b"}));
    EXPECT_EQ(dojo::split(",", ','), (Strings{"", ""}));
    EXPECT_EQ(dojo::split("", ','), (Strings{""}));
}

TEST(Split, TrimsEachPartOnly) {
    EXPECT_EQ(dojo::split("  red foxes ;  7", ';'), (Strings{"red foxes", "7"}));
}

TEST(Split, UsesTheGivenSeparator) {
    EXPECT_EQ(dojo::split("a,b;c", ';'), (Strings{"a,b", "c"}));
}

TEST(Totals, AddsThePointsOfATeam) {
    const std::map<std::string, int> expected{{"bats", 1}, {"foxes", 7}, {"newts", 9}, {"owls", 7}};
    EXPECT_EQ(dojo::totals(kAnswers), expected);
    EXPECT_TRUE(dojo::totals({}).empty());
}

TEST(Totals, PointsCanBeNegative) {
    EXPECT_EQ(dojo::totals({{"owls", 2}, {"owls", -3}}).at("owls"), -1);
}

TEST(Podium, BestFirstThenAlphabetical) {
    EXPECT_EQ(dojo::podium(kAnswers, 3), (Strings{"newts", "foxes", "owls"}));
}

TEST(Podium, FewerTeamsThanAsked) {
    EXPECT_EQ(dojo::podium({{"owls", 1}}, 3), (Strings{"owls"}));
    EXPECT_TRUE(dojo::podium(kAnswers, 0).empty());
}

TEST(Repeated, OrderOfTheSecondAppearance) {
    EXPECT_EQ(dojo::repeated({"a", "b", "b", "a", "b"}), (Strings{"b", "a"}));
    EXPECT_TRUE(dojo::repeated({"a", "b", "c"}).empty());
}
