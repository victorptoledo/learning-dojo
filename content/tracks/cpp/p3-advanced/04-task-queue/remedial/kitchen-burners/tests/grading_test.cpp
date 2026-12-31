#include <gtest/gtest.h>

#include <atomic>
#include <chrono>
#include <functional>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#include "burners.hpp"

using namespace std::chrono_literals;

TEST(Burners, NeedsOne) {
    EXPECT_THROW(dojo::Burners(0), std::invalid_argument);
    EXPECT_THROW(dojo::Burners(-1), std::invalid_argument);
}

TEST(Burners, TryTakeDoesNotWait) {
    dojo::Burners burners(1);
    EXPECT_TRUE(burners.try_take());
    EXPECT_FALSE(burners.try_take());
    EXPECT_EQ(burners.free(), 0);
    burners.give_back();
    EXPECT_TRUE(burners.try_take());
}

TEST(Burners, RefusesOneTooMany) {
    dojo::Burners burners(2);
    EXPECT_THROW(burners.give_back(), std::logic_error);
    EXPECT_EQ(burners.free(), 2);
}

TEST(Burners, TakeWaitsForGiveBack) {
    dojo::Burners burners(1);
    burners.take();
    std::atomic<bool> cooking = false;
    std::jthread cook([&] {
        burners.take();
        cooking = true;
    });
    std::this_thread::sleep_for(50ms);
    EXPECT_FALSE(cooking);
    burners.give_back();
    cook.join();
    EXPECT_TRUE(cooking);
    EXPECT_EQ(burners.free(), 0);
}

TEST(Burners, EachGiveBackWakesACook) {
    dojo::Burners burners(3);
    for (int i = 0; i < 3; ++i) {
        burners.take();
    }
    std::atomic<int> cooking = 0;
    std::vector<std::jthread> cooks;
    for (int i = 0; i < 3; ++i) {
        cooks.emplace_back([&] {
            burners.take();
            ++cooking;
        });
    }
    std::this_thread::sleep_for(20ms);
    for (int i = 0; i < 3; ++i) {
        burners.give_back();
    }
    cooks.clear();
    EXPECT_EQ(cooking, 3);
}

TEST(CookAll, NeverUsesMoreBurnersThanThereAre) {
    dojo::Burners burners(3);
    std::atomic<int> now = 0;
    std::atomic<int> most = 0;
    std::vector<std::function<int()>> dishes;
    for (int i = 0; i < 12; ++i) {
        dishes.emplace_back([&, i] {
            const int cooking = ++now;
            int seen = most;
            while (cooking > seen && !most.compare_exchange_weak(seen, cooking)) {
            }
            std::this_thread::sleep_for(20ms);
            --now;
            return i * i;
        });
    }
    const auto results = dojo::cook_all(burners, dishes);
    ASSERT_EQ(results.size(), 12U);
    for (int i = 0; i < 12; ++i) {
        EXPECT_EQ(results[static_cast<std::size_t>(i)], i * i);
    }
    EXPECT_EQ(most, 3) << "use every burner, and no more";
    EXPECT_EQ(burners.free(), 3);
}

TEST(CookAll, ThrowsTheFirstFailureAfterEveryDish) {
    dojo::Burners burners(4);
    std::atomic<int> finished = 0;
    const std::vector<std::function<int()>> dishes{
        [&] { return ++finished; },
        [&]() -> int {
            std::this_thread::sleep_for(30ms);
            throw std::runtime_error("burnt rice");
        },
        []() -> int { throw std::runtime_error("cold soup"); },
        [&] {
            std::this_thread::sleep_for(80ms);
            return ++finished;
        }};
    try {
        dojo::cook_all(burners, dishes);
        ADD_FAILURE() << "cook_all must throw";
    } catch (const std::runtime_error& error) {
        EXPECT_EQ(std::string(error.what()), "burnt rice");
    }
    EXPECT_EQ(finished, 2);
    EXPECT_EQ(burners.free(), 4) << "a dish that throws must give its burner back";
}

TEST(CookAll, NothingToCook) {
    dojo::Burners burners(1);
    EXPECT_TRUE(dojo::cook_all(burners, {}).empty());
}
