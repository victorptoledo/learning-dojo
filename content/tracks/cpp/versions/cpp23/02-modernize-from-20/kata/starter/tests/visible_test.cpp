#include <gtest/gtest.h>

#include "report.hpp"

TEST(Visible, NumbersLinesFromOne) {
    EXPECT_EQ(dojo::numbered({"first", "second"}), "1. first\n2. second\n");
}
