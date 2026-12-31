#include <gtest/gtest.h>

#include <chrono>
#include <cstddef>
#include <functional>
#include <set>
#include <stdexcept>
#include <string>

#include "drum.hpp"

namespace {

template <typename Drum>
auto keys_of(const Drum& drum) {
    std::multiset<std::string> keys;
    for (std::size_t i = 0; i < drum.size(); ++i) {
        keys.insert(drum.at(i));
    }
    return keys;
}

using Keys = std::multiset<std::string>;

dojo::RaffleDrum<std::string> drum_of(std::initializer_list<const char*> names) {
    dojo::RaffleDrum<std::string> drum;
    for (const auto* name : names) {
        drum.enter(name);
    }
    return drum;
}

struct Ticket {
    int row = 0;
    int seat = 0;
    bool operator==(const Ticket&) const = default;
};
struct TicketHash {
    std::size_t operator()(const Ticket& t) const {
        return std::hash<int>{}(t.row) * 31 + std::hash<int>{}(t.seat);
    }
};

}  // namespace

TEST(RaffleDrum, EveryKeyHasOnePosition) {
    const auto drum = drum_of({"Ada", "Alan", "Ada", "Grace"});
    EXPECT_EQ(keys_of(drum), (Keys{"Ada", "Alan", "Grace"}));
    EXPECT_THROW(drum.at(3), std::out_of_range);
}

TEST(RaffleDrum, WithdrawFromTheMiddleAndTheEnd) {
    auto drum = drum_of({"a", "b", "c", "d"});
    EXPECT_TRUE(drum.withdraw("b"));
    EXPECT_FALSE(drum.withdraw("b"));
    EXPECT_FALSE(drum.contains("b"));
    EXPECT_EQ(keys_of(drum), (Keys{"a", "c", "d"}));
    const std::string last = drum.at(2);
    EXPECT_TRUE(drum.withdraw(last));
    EXPECT_FALSE(drum.contains(last));
    EXPECT_EQ(drum.size(), 2U);
}

TEST(RaffleDrum, TheMovedKeyCanStillBeFound) {
    auto drum = drum_of({"a", "b", "c", "d"});
    for (const auto* name : {"a", "d", "b", "c"}) {
        EXPECT_TRUE(drum.contains(name)) << name;
        EXPECT_TRUE(drum.withdraw(name)) << name;
    }
    EXPECT_EQ(drum.size(), 0U);
    EXPECT_TRUE(drum.enter("a"));
}

TEST(RaffleDrum, WithdrawAKeyByItsOwnReference) {
    auto drum = drum_of({"the first name, too long for the small buffer", "b", "c"});
    EXPECT_TRUE(drum.withdraw(drum.at(0)));
    EXPECT_EQ(keys_of(drum), (Keys{"b", "c"}));
    EXPECT_TRUE(drum.contains("c"));
}

TEST(RaffleDrum, DrawTakesTheKeyAtThatPosition) {
    auto drum = drum_of({"a", "b", "c"});
    const std::string expected = drum.at(7 % 3);
    EXPECT_EQ(drum.draw(7), expected);
    EXPECT_FALSE(drum.contains(expected));
    EXPECT_TRUE(drum.draw(0).has_value());
    EXPECT_TRUE(drum.draw(0).has_value());
    EXPECT_EQ(drum.draw(0), std::nullopt);
}

TEST(RaffleDrum, AcceptsACustomHash) {
    dojo::RaffleDrum<Ticket, TicketHash> drum;
    EXPECT_TRUE(drum.enter({1, 2}));
    EXPECT_TRUE(drum.enter({2, 1}));
    EXPECT_FALSE(drum.enter({1, 2}));
    EXPECT_TRUE(drum.withdraw({1, 2}));
    EXPECT_EQ(drum.at(0), (Ticket{2, 1}));
}

TEST(RaffleDrum, EveryOperationIsFastOnALargeDrum) {
    constexpr int kKeys = 100'000;
    dojo::RaffleDrum<int> drum;
    const auto start = std::chrono::steady_clock::now();
    for (int i = 0; i < kKeys; ++i) {
        drum.enter(i);
    }
    for (int i = 0; i < kKeys; ++i) {
        ASSERT_TRUE(drum.contains(i));
        ASSERT_TRUE(drum.withdraw(i));
        ASSERT_TRUE(drum.enter(i));
        const auto winner = drum.draw(static_cast<std::size_t>(i) * 7919);
        ASSERT_TRUE(winner.has_value());
        ASSERT_TRUE(drum.enter(*winner));
        if (i % 10'000 == 0) {
            ASSERT_LT(std::chrono::steady_clock::now() - start, std::chrono::seconds(4))
                << "an operation searches or moves the whole drum";
        }
        drum.enter(kKeys + i);
    }
    EXPECT_LT(std::chrono::steady_clock::now() - start, std::chrono::seconds(4));
}
