#include <gtest/gtest.h>

#include <array>
#include <string>
#include <utility>
#include <vector>

#include "count.hpp"
#include "rotate.hpp"
#include "zoo.hpp"

namespace pond {
class Mallard : public dojo::Duck {};
class Bat : public dojo::Flyer {};

// Can be exchanged only with its own swap.
struct Nest {
    explicit Nest(int e) : eggs(e) {}
    Nest(const Nest&) = delete;
    Nest& operator=(const Nest&) = delete;
    int eggs;
    int swaps = 0;
};
void swap(Nest& a, Nest& b) noexcept {
    std::swap(a.eggs, b.eggs);
    ++a.swaps;
}
}  // namespace pond

TEST(Flyers, KeepsTheOrderAndSkipsNull) {
    const dojo::Duck duck;
    const dojo::Penguin penguin;
    const pond::Bat bat;
    const auto found = dojo::flyers({&bat, &penguin, nullptr, &duck});
    ASSERT_EQ(found.size(), 2U);
    EXPECT_EQ(found[0], &bat);
    EXPECT_EQ(found[1], static_cast<const dojo::Flyer*>(&duck));
}

TEST(CanAlsoFly, CrossCastsBetweenBases) {
    EXPECT_TRUE(dojo::can_also_fly(pond::Mallard{}));
    EXPECT_FALSE(dojo::can_also_fly(dojo::Penguin{}));
}

TEST(Badge, IsTheExactType) {
    EXPECT_EQ(dojo::badge(dojo::Duck{}), "duck");
    EXPECT_EQ(dojo::badge(dojo::Penguin{}), "penguin");
    EXPECT_EQ(dojo::badge(pond::Mallard{}), "visitor");
    EXPECT_EQ(dojo::badge(pond::Bat{}), "visitor");
}

TEST(CountOf, SimpleTypes) {
    EXPECT_EQ(dojo::count_of<std::string>, 1U);
    EXPECT_EQ(dojo::count_of<const double>, 1U);
    EXPECT_EQ(dojo::count_of<void>, 0U);
    EXPECT_EQ(dojo::count_of<const void>, 0U);
}

TEST(CountOf, Containers) {
    EXPECT_EQ((dojo::count_of<std::array<int, 4>>), 4U);
    EXPECT_EQ((dojo::count_of<std::array<int, 0>>), 0U);
    EXPECT_EQ((dojo::count_of<const int[2][3]>), 6U);
    EXPECT_EQ((dojo::count_of<std::pair<int, std::string>>), 2U);
}

TEST(CountOf, Composes) {
    EXPECT_EQ((dojo::count_of<std::pair<int[3], std::array<bool, 2>>>), 5U);
    EXPECT_EQ((dojo::count_of<std::array<const std::pair<int, int>, 3>>), 6U);
}

TEST(RotateLeft, UsesTheOwnSwapOfAType) {
    pond::Nest a(1);
    pond::Nest b(2);
    pond::Nest c(3);
    dojo::rotate_left(a, b, c);
    EXPECT_EQ((std::vector{a.eggs, b.eggs, c.eggs}), (std::vector{2, 3, 1}));
    EXPECT_EQ(a.swaps + b.swaps + c.swaps, 2);
}

TEST(RotateLeft, WorksOnStandardTypes) {
    std::string a = "a";
    std::string b = "b";
    std::string c = "c";
    dojo::rotate_left(a, b, c);
    EXPECT_EQ(a + b + c, "bca");
}
