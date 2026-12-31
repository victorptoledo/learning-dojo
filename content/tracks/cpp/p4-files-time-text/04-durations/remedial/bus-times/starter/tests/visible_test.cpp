#include <gtest/gtest.h>

#include "bus.hpp"

using namespace std::chrono_literals;

TEST(Visible, ReadsAndPrintsATime) {
    const auto time = dojo::parse_clock("07:45");
    ASSERT_TRUE(time.has_value());
    EXPECT_EQ(time->since_midnight, 7h + 45min);
    EXPECT_EQ(std::format("{}", *time), "07:45");
}
