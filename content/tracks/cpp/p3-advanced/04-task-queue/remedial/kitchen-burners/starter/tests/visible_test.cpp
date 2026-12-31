#include <gtest/gtest.h>

#include "burners.hpp"

TEST(Visible, AFlameHoldsABurner) {
    dojo::Burners burners(2);
    {
        const dojo::Flame flame(burners);
        EXPECT_EQ(burners.free(), 1);
    }
    EXPECT_EQ(burners.free(), 2);
}
