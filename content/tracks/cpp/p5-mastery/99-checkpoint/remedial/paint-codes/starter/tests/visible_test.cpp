#include <gtest/gtest.h>

#include "paint.hpp"

TEST(Visible, ReadsAColor) {
    EXPECT_EQ(dojo::parse_color("#ff8000"), (dojo::Color{255, 128, 0}));
}
