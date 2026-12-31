#include <gtest/gtest.h>

#include <expected>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <utility>
#include <vector>

#include "theatre.hpp"

using dojo::SeatError;

static_assert(std::is_nothrow_move_constructible_v<dojo::Hold>);

namespace {
template <typename T>
concept CanFilter =
    requires(std::vector<std::expected<T, int>> r) { dojo::successes<T, int>(std::move(r)); };
}  // namespace

TEST(Theatre, RefusesNegativeSeats) {
    EXPECT_THROW(dojo::Theatre(-1), std::invalid_argument);
    EXPECT_NO_THROW(dojo::Theatre(0));
}

TEST(Theatre, ReportsWhyThereIsNoHold) {
    dojo::Theatre theatre(3);
    EXPECT_EQ(theatre.hold(0).error(), SeatError::BadCount);
    EXPECT_EQ(theatre.hold(-2).error(), SeatError::BadCount);
    EXPECT_EQ(theatre.hold(4).error(), SeatError::SoldOut);
    EXPECT_EQ(theatre.available(), 3);
    EXPECT_TRUE(theatre.hold(3).has_value());
}

TEST(Hold, ConfirmSellsTheSeats) {
    dojo::Theatre theatre(5);
    {
        auto hold = theatre.hold(2);
        ASSERT_TRUE(hold.has_value());
        EXPECT_EQ(hold->seats(), 2);
        hold->confirm();
        EXPECT_EQ(hold->seats(), 0);
        EXPECT_THROW(hold->confirm(), std::logic_error);
    }
    EXPECT_EQ(theatre.sold(), 2);
    EXPECT_EQ(theatre.available(), 3);
}

TEST(Hold, AnExceptionGivesTheSeatsBack) {
    dojo::Theatre theatre(5);
    EXPECT_THROW(
        {
            const auto hold = theatre.hold(5);
            throw std::runtime_error("card refused");
        },
        std::runtime_error);
    EXPECT_EQ(theatre.available(), 5);
    EXPECT_EQ(theatre.sold(), 0);
}

TEST(Hold, AMoveHandsTheSeatsOver) {
    dojo::Theatre theatre(5);
    {
        auto first = theatre.hold(2);
        ASSERT_TRUE(first.has_value());
        const dojo::Hold second = *std::move(first);
        EXPECT_EQ(second.seats(), 2);
        EXPECT_EQ(first->seats(), 0);
        EXPECT_THROW(first->confirm(), std::logic_error);
        EXPECT_EQ(theatre.available(), 3);
    }
    EXPECT_EQ(theatre.available(), 5);
}

TEST(Hold, AssignmentGivesTheOldSeatsBack) {
    dojo::Theatre small(5);
    dojo::Theatre large(50);
    auto a = small.hold(2);
    auto b = large.hold(20);
    ASSERT_TRUE(a.has_value() && b.has_value());
    *a = *std::move(b);
    EXPECT_EQ(small.available(), 5);
    EXPECT_EQ(large.available(), 30);
    a->confirm();
    EXPECT_EQ(large.sold(), 20);
}

TEST(Hold, SelfMoveKeepsTheSeats) {
    dojo::Theatre theatre(5);
    auto hold = theatre.hold(2);
    ASSERT_TRUE(hold.has_value());
    dojo::Hold& same = *hold;
    *hold = std::move(same);
    EXPECT_EQ(hold->seats(), 2);
    EXPECT_EQ(theatre.available(), 3);
}

TEST(Successes, KeepsTheValuesInOrder) {
    using Result = std::expected<std::string, int>;
    const std::vector<Result> results{"a", std::unexpected(1), "b", std::unexpected(2)};
    EXPECT_EQ(dojo::successes(results), (std::vector<std::string>{"a", "b"}));
}

TEST(Successes, MovesHolds) {
    dojo::Theatre theatre(5);
    std::vector<std::expected<dojo::Hold, SeatError>> results;
    results.push_back(theatre.hold(3));
    results.push_back(theatre.hold(3));
    results.push_back(theatre.hold(1));
    {
        const auto holds = dojo::successes(std::move(results));
        ASSERT_EQ(holds.size(), 2U);
        EXPECT_EQ(holds[0].seats(), 3);
        EXPECT_EQ(holds[1].seats(), 1);
        EXPECT_EQ(theatre.available(), 1);
    }
    EXPECT_EQ(theatre.available(), 5);
}

TEST(Successes, NeedsAMovableType) {
    EXPECT_TRUE(CanFilter<std::unique_ptr<int>>);
    EXPECT_FALSE(CanFilter<std::mutex>);
}
