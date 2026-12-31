#include "lights.hpp"

#include <stdexcept>

namespace dojo {

namespace {

// Joins several lambdas into one visitor: std::visit(overloaded{...}, command).
template <typename... Lambdas>
struct overloaded : Lambdas... {
    using Lambdas::operator()...;
};

}  // namespace

std::string describe(const Command& command) {
    (void)command;
    throw std::logic_error("todo: write describe");
}

int Limit::adjust(int level) const {
    (void)level;
    (void)max_;
    throw std::logic_error("todo: write Limit::adjust");
}

int Boost::adjust(int level) const {
    (void)level;
    (void)by_;
    throw std::logic_error("todo: write Boost::adjust");
}

void Panel::add_effect(std::unique_ptr<Effect> effect) {
    (void)effect;
    throw std::logic_error("todo: write add_effect");
}

void Panel::apply(const Command& command) {
    (void)command;
    throw std::logic_error("todo: write apply");
}

std::map<std::string, int> Panel::levels() const {
    throw std::logic_error("todo: write levels");
}

std::size_t Panel::applied() const {
    throw std::logic_error("todo: write applied");
}

std::vector<std::string> lit(const std::map<std::string, int>& levels, int at_least) {
    (void)levels;
    (void)at_least;
    throw std::logic_error("todo: write lit");
}

void apply_all(Panel& panel, std::span<const Command> commands, std::size_t threads) {
    (void)panel;
    (void)commands;
    (void)threads;
    throw std::logic_error("todo: write apply_all");
}

}  // namespace dojo
