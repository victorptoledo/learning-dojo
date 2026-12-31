#include <gtest/gtest.h>

#include "garage.hpp"

TEST(Visible, ACarGoesInAndOut) {
    dojo::Garage garage(1);
    EXPECT_TRUE(garage.enter("ab-12", 10));
    EXPECT_EQ(garage.free_places(), 0);
    EXPECT_EQ(garage.leave("AB 12", 30), 50);
    EXPECT_EQ(garage.free_places(), 1);
}
