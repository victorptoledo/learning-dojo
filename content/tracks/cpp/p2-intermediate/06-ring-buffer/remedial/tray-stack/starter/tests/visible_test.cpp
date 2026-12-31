#include <gtest/gtest.h>

#include <string>
#include <vector>

#include "trays.hpp"

TEST(Visible, AddsUpTheSizes) {
    EXPECT_EQ(dojo::total_size(std::vector<std::string>{"tea", "cake"}), 7U);
}

TEST(Visible, LastInFirstOut) {
    dojo::FixedStack<int, 2> trays;
    EXPECT_TRUE(trays.push(1));
    EXPECT_TRUE(trays.push(2));
    EXPECT_EQ(trays.pop(), 2);
}
