#include <gtest/gtest.h>

#include "sign.hpp"

TEST(Visible, SignOfARoom) {
    EXPECT_EQ(dojo::sign(7, "Blue Room"), "[07] Blue Room");
}
