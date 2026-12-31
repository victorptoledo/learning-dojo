#include "lights.hpp"

#include <algorithm>
#include <format>
#include <ranges>
#include <thread>
#include <utility>

namespace dojo {

namespace {

// Joins several lambdas into one visitor: std::visit(overloaded{...}, command).
template <typename... Lambdas>
struct overloaded : Lambdas... {
    using Lambdas::operator()...;
};

constexpr int kFull = 100;

}  // namespace

std::string describe(const Command& command) {
    return std::visit(
        overloaded{[](const On& c) { return c.lamp + " on"; },
                   [](const Off& c) { return c.lamp + " off"; },
                   [](const Dim& c) { return std::format("{} {}%", c.lamp, c.level); }},
        command);
}

int Limit::adjust(int level) const {
    return std::min(level, max_);
}

int Boost::adjust(int level) const {
    return std::clamp(level + by_, 1, kFull);
}

void Panel::add_effect(std::unique_ptr<Effect> effect) {
    const std::scoped_lock lock(mutex_);
    effects_.push_back(std::move(effect));
}

void Panel::apply(const Command& command) {
    const std::string& lamp =
        std::visit([](const auto& c) -> const std::string& { return c.lamp; }, command);
    int level = std::visit(overloaded{[](const On&) { return kFull; }, [](const Off&) { return 0; },
                                      [](const Dim& c) { return std::clamp(c.level, 0, kFull); }},
                           command);
    const std::scoped_lock lock(mutex_);
    if (level > 0) {
        for (const auto& effect : effects_) {
            level = effect->adjust(level);
        }
    }
    levels_[lamp] = level;
    ++applied_;
}

std::map<std::string, int> Panel::levels() const {
    const std::scoped_lock lock(mutex_);
    return levels_;
}

std::size_t Panel::applied() const {
    const std::scoped_lock lock(mutex_);
    return applied_;
}

std::vector<std::string> lit(const std::map<std::string, int>& levels, int at_least) {
    auto lamps = levels |
                 std::views::filter([at_least](const auto& l) { return l.second >= at_least; }) |
                 std::ranges::to<std::vector<std::pair<std::string, int>>>();
    // The map is sorted by name, and a stable sort keeps that order on a tie.
    std::ranges::stable_sort(lamps, std::ranges::greater{}, &std::pair<std::string, int>::second);
    return lamps | std::views::keys | std::ranges::to<std::vector>();
}

void apply_all(Panel& panel, std::span<const Command> commands, std::size_t threads) {
    if (commands.empty()) {
        return;
    }
    const std::size_t count = std::clamp<std::size_t>(threads, 1, commands.size());
    const std::size_t size = (commands.size() + count - 1) / count;
    std::vector<std::jthread> workers;
    for (std::size_t start = 0; start < commands.size(); start += size) {
        const auto chunk = commands.subspan(start, std::min(size, commands.size() - start));
        workers.emplace_back([&panel, chunk] {
            for (const Command& command : chunk) {
                panel.apply(command);
            }
        });
    }
    // The destructor of each std::jthread joins it.
}

}  // namespace dojo
