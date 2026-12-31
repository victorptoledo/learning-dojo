#include <gtest/gtest.h>

#include <atomic>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <vector>

#include "lights.hpp"

using Names = std::vector<std::string>;

namespace {

// Remembers which threads called it.
class Spy final : public dojo::Effect {
public:
    explicit Spy(std::set<std::thread::id>& threads) : threads_(threads) {}
    int adjust(int level) const override {
        const std::scoped_lock lock(mutex_);
        threads_.insert(std::this_thread::get_id());
        return level;
    }

private:
    mutable std::mutex mutex_;
    std::set<std::thread::id>& threads_;
};

}  // namespace

TEST(Describe, EveryCommand) {
    EXPECT_EQ(dojo::describe(dojo::On{"hall"}), "hall on");
    EXPECT_EQ(dojo::describe(dojo::Off{"hall"}), "hall off");
    EXPECT_EQ(dojo::describe(dojo::Dim{"hall", 40}), "hall 40%");
}

TEST(Effects, StayInRange) {
    EXPECT_EQ(dojo::Limit(80).adjust(100), 80);
    EXPECT_EQ(dojo::Limit(80).adjust(30), 30);
    EXPECT_EQ(dojo::Boost(20).adjust(30), 50);
    EXPECT_EQ(dojo::Boost(20).adjust(90), 100);
    EXPECT_EQ(dojo::Boost(-50).adjust(30), 1);
}

TEST(Panel, StoresTheLastLevel) {
    dojo::Panel panel;
    panel.apply(dojo::On{"hall"});
    panel.apply(dojo::Dim{"porch", 140});
    panel.apply(dojo::Dim{"attic", -5});
    panel.apply(dojo::Off{"hall"});
    const std::map<std::string, int> expected{{"attic", 0}, {"hall", 0}, {"porch", 100}};
    EXPECT_EQ(panel.levels(), expected);
    EXPECT_EQ(panel.applied(), 4U);
}

TEST(Panel, EffectsRunInOrder) {
    dojo::Panel panel;
    panel.add_effect(std::make_unique<dojo::Limit>(50));
    panel.add_effect(std::make_unique<dojo::Boost>(30));
    panel.apply(dojo::On{"hall"});
    EXPECT_EQ(panel.levels().at("hall"), 80);
}

TEST(Panel, ALampThatIsOffStaysOff) {
    dojo::Panel panel;
    panel.add_effect(std::make_unique<dojo::Boost>(30));
    panel.apply(dojo::Off{"hall"});
    panel.apply(dojo::Dim{"porch", 0});
    EXPECT_EQ(panel.levels().at("hall"), 0);
    EXPECT_EQ(panel.levels().at("porch"), 0);
}

TEST(Panel, CountsCommandsFromManyThreads) {
    dojo::Panel panel;
    {
        std::vector<std::jthread> switches;
        for (int i = 0; i < 4; ++i) {
            switches.emplace_back([&panel, i] {
                for (int n = 0; n < 500; ++n) {
                    panel.apply(dojo::Dim{"lamp" + std::to_string(i), n % 101});
                    (void)panel.levels();
                    (void)panel.applied();
                }
            });
        }
    }
    EXPECT_EQ(panel.applied(), 2000U);
    EXPECT_EQ(panel.levels().size(), 4U);
}

TEST(Lit, BrightestFirstThenByName) {
    const std::map<std::string, int> levels{
        {"attic", 10}, {"hall", 80}, {"cellar", 80}, {"porch", 100}};
    EXPECT_EQ(dojo::lit(levels, 11), (Names{"porch", "cellar", "hall"}));
    EXPECT_EQ(dojo::lit(levels, 10).back(), "attic");
    EXPECT_TRUE(dojo::lit({}, 0).empty());
}

TEST(ApplyAll, AppliesEveryCommandOnSeveralThreads) {
    std::set<std::thread::id> threads;
    dojo::Panel panel;
    panel.add_effect(std::make_unique<Spy>(threads));
    std::vector<dojo::Command> commands;
    for (int i = 0; i < 103; ++i) {
        commands.emplace_back(dojo::On{"lamp" + std::to_string(i)});
    }
    dojo::apply_all(panel, commands, 4);
    EXPECT_EQ(panel.applied(), 103U);
    EXPECT_EQ(panel.levels().size(), 103U);
    EXPECT_FALSE(threads.contains(std::this_thread::get_id()));
    EXPECT_GE(threads.size(), 1U);
    EXPECT_LE(threads.size(), 4U);
}

TEST(ApplyAll, OddNumbersOfThreads) {
    const std::vector<dojo::Command> commands{dojo::On{"a"}, dojo::On{"b"}, dojo::Off{"c"}};
    for (const std::size_t threads : {0UL, 1UL, 2UL, 3UL, 50UL}) {
        dojo::Panel panel;
        dojo::apply_all(panel, commands, threads);
        EXPECT_EQ(panel.applied(), 3U) << threads << " threads";
    }
    dojo::Panel panel;
    dojo::apply_all(panel, {}, 4);
    EXPECT_EQ(panel.applied(), 0U);
}
