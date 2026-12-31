#include <gtest/gtest.h>

#include <memory>
#include <ranges>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

#include "trays.hpp"

namespace {

struct Guest {
    std::string name;
    int table = 0;
};

struct ChangingSize {
    std::size_t size() { return 1; }  // not const
};

struct TextSize {
    std::string size() const { return "big"; }
};

template <typename R>
concept CanTotal = requires(R r) { dojo::total_size(r); };

}  // namespace

TEST(Sized, NeedsAConstSizeThatIsANumber) {
    EXPECT_TRUE(dojo::Sized<std::string>);
    EXPECT_TRUE(dojo::Sized<std::vector<int>>);
    EXPECT_FALSE(dojo::Sized<int>);
    EXPECT_FALSE(dojo::Sized<ChangingSize>);
    EXPECT_FALSE(dojo::Sized<TextSize>);
}

TEST(TotalSize, IsConstrained) {
    EXPECT_TRUE(CanTotal<std::vector<std::string>>);
    EXPECT_FALSE(CanTotal<std::vector<int>>);
    EXPECT_FALSE(CanTotal<std::string>);
}

TEST(TotalSize, WorksOnAnyRange) {
    const std::vector<std::vector<int>> lists{{1, 2}, {}, {3}};
    EXPECT_EQ(dojo::total_size(lists), 3U);
    EXPECT_EQ(dojo::total_size(std::vector<std::string>{}), 0U);
    auto words = std::views::split(std::string_view("a bc def"), ' ') |
                 std::views::transform([](auto part) { return std::string_view(part); });
    EXPECT_EQ(dojo::total_size(words), 6U);
}

TEST(AllEqual, ComparesEveryElement) {
    EXPECT_TRUE(dojo::all_equal(std::vector{4, 4, 4}));
    EXPECT_FALSE(dojo::all_equal(std::vector{4, 4, 5}));
    EXPECT_FALSE(dojo::all_equal(std::vector{5, 4, 4}));
    EXPECT_TRUE(dojo::all_equal(std::vector<int>{}));
    EXPECT_TRUE(dojo::all_equal(std::vector{1}));
}

TEST(AllEqual, UsesTheProjection) {
    const std::vector<Guest> guests{{"Ada", 3}, {"Alan", 3}};
    EXPECT_TRUE(dojo::all_equal(guests, &Guest::table));
    EXPECT_FALSE(dojo::all_equal(guests, &Guest::name));
    EXPECT_TRUE(dojo::all_equal(guests, [](const Guest& g) { return g.name.front(); }));
}

TEST(AllEqual, ReadsAnInputRangeOnce) {
    std::istringstream numbers("7 7 8");
    EXPECT_FALSE(dojo::all_equal(std::views::istream<int>(numbers)));
}

TEST(FixedStack, RefusesWhenFull) {
    static_assert(dojo::FixedStack<int, 2>::capacity() == 2);
    dojo::FixedStack<int, 2> trays;
    EXPECT_TRUE(trays.push(1));
    EXPECT_TRUE(trays.push(2));
    EXPECT_FALSE(trays.push(3));
    EXPECT_EQ(trays.size(), 2U);
    EXPECT_EQ(trays.top(), 2);
}

TEST(FixedStack, IsEmptyAfterTheLastPop) {
    dojo::FixedStack<int, 2> trays;
    EXPECT_EQ(trays.pop(), std::nullopt);
    EXPECT_THROW(trays.top(), std::out_of_range);
    trays.push(1);
    EXPECT_EQ(trays.pop(), 1);
    EXPECT_EQ(trays.size(), 0U);
    EXPECT_EQ(trays.pop(), std::nullopt);
    EXPECT_TRUE(trays.push(5));
    EXPECT_EQ(trays.top(), 5);
}

TEST(FixedStack, TopCanBeChanged) {
    dojo::FixedStack<std::string, 3> trays;
    trays.push("tea");
    trays.top() += "pot";
    EXPECT_EQ(trays.pop(), "teapot");
}

TEST(FixedStack, HoldsMoveOnlyValues) {
    dojo::FixedStack<std::unique_ptr<int>, 2> trays;
    EXPECT_TRUE(trays.push(std::make_unique<int>(9)));
    const auto value = trays.pop();
    ASSERT_TRUE(value.has_value());
    EXPECT_EQ(**value, 9);
}

TEST(FixedStack, PopKeepsNothingAlive) {
    const auto shared = std::make_shared<int>(1);
    dojo::FixedStack<std::shared_ptr<int>, 2> trays;
    trays.push(shared);
    EXPECT_EQ(shared.use_count(), 2);
    trays.pop();
    EXPECT_EQ(shared.use_count(), 1);
}
