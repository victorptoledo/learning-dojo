#include <gtest/gtest.h>

#include "quiz.hpp"

TEST(Visible, SplitsALine) {
    const std::vector<std::string> expected{"owls", "5"};
    EXPECT_EQ(dojo::split("owls, 5", ','), expected);
}
