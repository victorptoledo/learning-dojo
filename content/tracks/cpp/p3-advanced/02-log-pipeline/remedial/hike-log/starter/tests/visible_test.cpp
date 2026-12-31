#include <gtest/gtest.h>

#include <ranges>
#include <vector>

#include "hike.hpp"

TEST(Visible, ReadsTheHeights) {
    const auto all = dojo::heights("120 340 lost 210") | std::ranges::to<std::vector>();
    EXPECT_EQ(all, (std::vector{120, 340, 210}));
}
