#include <gtest/gtest.h>

#include "key.hpp"

TEST(Visible, AKeyGivesItsLockerBack) {
    {
        const dojo::Key key;
        EXPECT_EQ(key.number(), 1);
        EXPECT_EQ(lockers::in_use(), 1);
    }
    EXPECT_EQ(lockers::in_use(), 0);
}
