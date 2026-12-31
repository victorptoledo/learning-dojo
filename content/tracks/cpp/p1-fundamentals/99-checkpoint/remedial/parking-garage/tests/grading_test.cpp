#include <gtest/gtest.h>

#include <optional>
#include <string>
#include <vector>

#include "garage.hpp"

using Strings = std::vector<std::string>;

TEST(CleanPlate, UpperCaseWithoutSpacesAndDashes) {
    EXPECT_EQ(dojo::clean_plate("ab-12 cd"), "AB12CD");
    EXPECT_EQ(dojo::clean_plate(" 7x "), "7X");
}

TEST(CleanPlate, RefusesWhatIsNotAPlate) {
    for (const auto* text : {"", "-", "a", "abc123456", "ab.12", "ab_12", "\u00e912"}) {
        EXPECT_EQ(dojo::clean_plate(text), std::nullopt) << text;
    }
    EXPECT_EQ(dojo::clean_plate("abcd-1234"), "ABCD1234");
}

TEST(Garage, StartsEmpty) {
    EXPECT_EQ(dojo::Garage(3).free_places(), 3);
    EXPECT_TRUE(dojo::Garage(3).plates().empty());
}

TEST(Garage, ANegativeCapacityIsZero) {
    dojo::Garage garage(-4);
    EXPECT_EQ(garage.free_places(), 0);
    EXPECT_FALSE(garage.enter("AB12", 0));
}

TEST(Garage, RefusesTheSameCarTwice) {
    dojo::Garage garage(3);
    EXPECT_TRUE(garage.enter("ab-12", 0));
    EXPECT_FALSE(garage.enter("AB12", 40));
    EXPECT_EQ(garage.free_places(), 2);
    EXPECT_EQ(garage.leave("ab12", 30), 50) << "the refused entry must not change the time";
}

TEST(Garage, RefusesWhenFullOrWithBadInput) {
    dojo::Garage garage(1);
    EXPECT_FALSE(garage.enter("?", 0));
    EXPECT_FALSE(garage.enter("AB12", -1));
    EXPECT_EQ(garage.free_places(), 1);
    EXPECT_TRUE(garage.enter("AB12", 0));
    EXPECT_FALSE(garage.enter("CD34", 0));
    EXPECT_EQ(garage.plates(), (Strings{"AB12"}));
}

TEST(Garage, ChargesEachStartedHalfHour) {
    const std::vector<std::pair<int, int>> prices{{0, 0}, {1, 50}, {30, 50}, {31, 100}, {60, 100}};
    for (const auto& [stayed, cents] : prices) {
        dojo::Garage garage(1);
        ASSERT_TRUE(garage.enter("AB12", 100));
        EXPECT_EQ(garage.leave("AB12", 100 + stayed), cents) << stayed << " minutes";
    }
}

TEST(Garage, ARefusedExitChangesNothing) {
    dojo::Garage garage(2);
    ASSERT_TRUE(garage.enter("AB12", 100));
    EXPECT_EQ(garage.leave("AB12", 99), std::nullopt);
    EXPECT_EQ(garage.leave("CD34", 200), std::nullopt);
    EXPECT_EQ(garage.leave("", 200), std::nullopt);
    EXPECT_TRUE(garage.contains("AB12"));
}

TEST(Garage, ContainsCleansThePlate) {
    dojo::Garage garage(2);
    ASSERT_TRUE(garage.enter("ab 12", 0));
    const dojo::Garage& view = garage;
    EXPECT_TRUE(view.contains("AB-12"));
    EXPECT_FALSE(view.contains("AB13"));
    EXPECT_FALSE(view.contains("!"));
}

TEST(Garage, PlatesAreSorted) {
    dojo::Garage garage(3);
    garage.enter("zz9", 0);
    garage.enter("aa-1", 0);
    garage.enter("mm5", 0);
    EXPECT_EQ(garage.plates(), (Strings{"AA1", "MM5", "ZZ9"}));
}
