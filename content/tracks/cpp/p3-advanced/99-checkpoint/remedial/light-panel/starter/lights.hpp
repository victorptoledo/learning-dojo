#pragma once

#include <cstddef>
#include <map>
#include <memory>
#include <mutex>
#include <span>
#include <string>
#include <variant>
#include <vector>

namespace dojo {

// The commands of a switch. The set is closed, so it is a variant.
struct On {
    std::string lamp;
};
struct Off {
    std::string lamp;
};
struct Dim {
    std::string lamp;
    int level = 0;
};
using Command = std::variant<On, Off, Dim>;

// "hall on", "hall off" or "hall 40%".
std::string describe(const Command& command);

// Changes a level from 1 to 100. The set of effects is open, so it is a class hierarchy.
class Effect {
public:
    Effect() = default;
    Effect(const Effect&) = delete;
    Effect& operator=(const Effect&) = delete;
    virtual ~Effect() = default;

    virtual int adjust(int level) const = 0;
};

// Never brighter than max.
class Limit final : public Effect {
public:
    explicit Limit(int max) : max_(max) {}
    int adjust(int level) const override;

private:
    int max_;
};

// Brighter (or darker) by a number, from 1 to 100.
class Boost final : public Effect {
public:
    explicit Boost(int by) : by_(by) {}
    int adjust(int level) const override;

private:
    int by_;
};

// The level of each lamp. Safe to use from many threads.
class Panel {
public:
    Panel() = default;
    Panel(const Panel&) = delete;
    Panel& operator=(const Panel&) = delete;

    void add_effect(std::unique_ptr<Effect> effect);
    void apply(const Command& command);
    std::map<std::string, int> levels() const;
    std::size_t applied() const;

private:
    mutable std::mutex mutex_;  // guards everything below
    std::vector<std::unique_ptr<Effect>> effects_;
    std::map<std::string, int> levels_;
    std::size_t applied_ = 0;
};

// The lamps with at least this level, brightest first, then by name.
std::vector<std::string> lit(const std::map<std::string, int>& levels, int at_least);

// Applies the commands from several threads and waits for them.
void apply_all(Panel& panel, std::span<const Command> commands, std::size_t threads);

}  // namespace dojo
