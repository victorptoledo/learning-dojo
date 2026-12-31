#include <gtest/gtest.h>

#include <type_traits>
#include <utility>
#include <vector>

#include "key.hpp"

static_assert(std::is_nothrow_move_constructible_v<dojo::Key>);
static_assert(std::is_nothrow_move_assignable_v<dojo::Key>);
static_assert(!std::is_copy_constructible_v<dojo::Key>);

TEST(Key, TwoKeysHaveTwoLockers) {
    const dojo::Key a;
    const dojo::Key b;
    EXPECT_EQ(a.number(), 1);
    EXPECT_EQ(b.number(), 2);
    EXPECT_EQ(lockers::in_use(), 2);
}

TEST(Key, AMoveHandsTheNumberOver) {
    {
        dojo::Key a;
        const dojo::Key b = std::move(a);
        EXPECT_EQ(b.number(), 1);
        EXPECT_EQ(a.number(), dojo::Key::kNone);
        EXPECT_EQ(lockers::in_use(), 1);
    }
    EXPECT_EQ(lockers::in_use(), 0);
}

TEST(Key, MoveAssignmentGivesTheOldNumberBack) {
    {
        dojo::Key a;
        dojo::Key b;
        a = std::move(b);
        EXPECT_EQ(a.number(), 2);
        EXPECT_EQ(lockers::in_use(), 1);
        const dojo::Key again;
        EXPECT_EQ(again.number(), 1) << "locker 1 must be free again";
    }
    EXPECT_EQ(lockers::in_use(), 0);
}

TEST(Key, SelfMoveKeepsTheNumber) {
    dojo::Key a;
    dojo::Key& same = a;
    a = std::move(same);
    EXPECT_EQ(a.number(), 1);
    EXPECT_EQ(lockers::in_use(), 1);
}

TEST(Key, ReleaseLeavesTheNumberToTheCaller) {
    int number = 0;
    {
        dojo::Key a;
        number = a.release();
        EXPECT_EQ(a.number(), dojo::Key::kNone);
    }
    EXPECT_EQ(number, 1);
    EXPECT_EQ(lockers::in_use(), 1);
    lockers::give_back(number);
}

TEST(Key, LivesInAVector) {
    {
        std::vector<dojo::Key> keys;
        for (int i = 0; i < 20; ++i) {
            keys.emplace_back();
        }
        EXPECT_EQ(lockers::in_use(), 20);
        keys.erase(keys.begin(), keys.begin() + 5);
        EXPECT_EQ(lockers::in_use(), 15);
    }
    EXPECT_EQ(lockers::in_use(), 0);
}

TEST(Lamp, IsFreedOnce) {
    {
        const dojo::Lamp lamp = dojo::make_lamp(40);
        EXPECT_EQ(lamp_watts(lamp.get()), 40);
        EXPECT_EQ(lamps_alive(), 1);
    }
    EXPECT_EQ(lamps_alive(), 0);
}

TEST(Lamp, BrighterFreesTheOther) {
    const dojo::Lamp best = dojo::brighter(dojo::make_lamp(40), dojo::make_lamp(60));
    EXPECT_EQ(lamp_watts(best.get()), 60);
    EXPECT_EQ(lamps_alive(), 1);
}

TEST(Lamp, ATieKeepsTheFirst) {
    dojo::Lamp a = dojo::make_lamp(40);
    const lamp* first = a.get();
    const dojo::Lamp best = dojo::brighter(std::move(a), dojo::make_lamp(40));
    EXPECT_EQ(best.get(), first);
}

TEST(Lamp, NullLosesAgainstAnyLamp) {
    EXPECT_EQ(lamp_watts(dojo::brighter(nullptr, dojo::make_lamp(-1)).get()), -1);
    EXPECT_EQ(lamp_watts(dojo::brighter(dojo::make_lamp(-1), nullptr).get()), -1);
    EXPECT_EQ(dojo::brighter(nullptr, nullptr), nullptr);
}
