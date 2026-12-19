// Your own tests: add as many as you like. The dojo adds its contract tests to this folder
// when it checks a stage.
#include <gtest/gtest.h>

#include "logconv.hpp"

TEST(MyLogconv, ReadsTheLevel) {
    const auto record = dojo::parse_line(R"(2026-05-01T10:00:00Z WARN "disk almost full")");
    ASSERT_TRUE(record.has_value());
    EXPECT_EQ(record->level, dojo::Level::Warn);
}
