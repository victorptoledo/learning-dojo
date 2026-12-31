#include <gtest/gtest.h>

#include "count.hpp"
#include "rotate.hpp"
#include "zoo.hpp"

TEST(Visible, ADuckCanFly) {
    EXPECT_TRUE(dojo::can_also_fly(dojo::Duck{}));
}

TEST(Visible, AnArrayHasManyValues) {
    EXPECT_EQ(dojo::count_of<int[3]>, 3U);
}

TEST(Visible, RotatesNumbers) {
    int a = 1;
    int b = 2;
    int c = 3;
    dojo::rotate_left(a, b, c);
    EXPECT_EQ(a * 100 + b * 10 + c, 231);
}
