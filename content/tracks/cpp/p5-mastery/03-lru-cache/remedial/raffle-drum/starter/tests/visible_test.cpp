#include <gtest/gtest.h>

#include <string>

#include "drum.hpp"

TEST(Visible, EnterAndWithdraw) {
    dojo::RaffleDrum<std::string> drum;
    EXPECT_TRUE(drum.enter("Ada"));
    EXPECT_FALSE(drum.enter("Ada"));
    EXPECT_TRUE(drum.withdraw("Ada"));
    EXPECT_EQ(drum.size(), 0U);
}
