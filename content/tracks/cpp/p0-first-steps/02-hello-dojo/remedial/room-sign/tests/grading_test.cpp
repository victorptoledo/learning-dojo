#include <gtest/gtest.h>

#include "sign.hpp"

TEST(Squeeze, RemovesSpaceAtBothEnds) {
    EXPECT_EQ(dojo::squeeze("  Lab\n"), "Lab");
    EXPECT_EQ(dojo::squeeze("Lab"), "Lab");
}

TEST(Squeeze, KeepsOneSpaceBetweenWords) {
    EXPECT_EQ(dojo::squeeze("The  Big \t\n Lab"), "The Big Lab");
}

TEST(Squeeze, BlankTextIsEmpty) {
    EXPECT_EQ(dojo::squeeze(""), "");
    EXPECT_EQ(dojo::squeeze(" \t "), "");
}

TEST(Squeeze, KeepsOtherCharacters) {
    EXPECT_EQ(dojo::squeeze("caf\u00e9  -  bar"), "caf\u00e9 - bar");
}

TEST(Sign, NumbersHaveAtLeastTwoDigits) {
    EXPECT_EQ(dojo::sign(0, "Hall"), "[00] Hall");
    EXPECT_EQ(dojo::sign(12, "Hall"), "[12] Hall");
    EXPECT_EQ(dojo::sign(112, "Hall"), "[112] Hall");
}

TEST(Sign, CleansTheName) {
    EXPECT_EQ(dojo::sign(3, "  Music   Room "), "[03] Music Room");
}

TEST(Sign, ABlankNameIsRoom) {
    EXPECT_EQ(dojo::sign(4, ""), "[04] Room");
    EXPECT_EQ(dojo::sign(4, "   "), "[04] Room");
}
