#include <gtest/gtest.h>

#include "lights.hpp"

TEST(Visible, ALampGoesOn) {
    dojo::Panel panel;
    panel.apply(dojo::On{"hall"});
    EXPECT_EQ(panel.levels().at("hall"), 100);
}
