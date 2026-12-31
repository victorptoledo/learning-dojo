#include <gtest/gtest.h>

#include "photos.hpp"

TEST(Visible, ReadsTheDate) {
    using namespace std::chrono;
    EXPECT_EQ(dojo::photo_date("IMG_20260329_101500.jpg"), 2026y / 3 / 29);
    EXPECT_EQ(dojo::photo_date("notes.txt"), std::nullopt);
}
