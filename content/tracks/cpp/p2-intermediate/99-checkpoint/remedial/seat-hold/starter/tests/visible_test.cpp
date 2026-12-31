#include <gtest/gtest.h>

#include "theatre.hpp"

TEST(Visible, AForgottenHoldGivesTheSeatsBack) {
    dojo::Theatre theatre(10);
    {
        const auto hold = theatre.hold(4);
        ASSERT_TRUE(hold.has_value());
        EXPECT_EQ(theatre.available(), 6);
    }
    EXPECT_EQ(theatre.available(), 10);
}
