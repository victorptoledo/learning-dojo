#pragma once

#include <array>
#include <concepts>
#include <cstddef>
#include <functional>
#include <optional>
#include <ranges>
#include <stdexcept>
#include <utility>

namespace dojo {

// todo: true only when a const T has a size() that converts to std::size_t.
template <typename T>
concept Sized = true;

// The sum of the sizes of the elements. todo: constrain the element type with Sized.
template <std::ranges::input_range R>
std::size_t total_size(R&& range) {
    (void)range;
    throw std::logic_error("todo: write total_size");
}

// Whether the projection of every element is the same.
template <std::ranges::input_range R, typename Proj = std::identity>
bool all_equal(R&& range, Proj proj = {}) {
    (void)range;
    (void)proj;
    throw std::logic_error("todo: write all_equal");
}

// A stack of at most N values.
template <typename T, std::size_t N>
    requires(N > 0)
class FixedStack {
public:
    bool push(T value) {
        (void)value;
        throw std::logic_error("todo: write push");
    }

    std::optional<T> pop() { throw std::logic_error("todo: write pop"); }

    T& top() { throw std::logic_error("todo: write top"); }

    std::size_t size() const { return size_; }
    static constexpr std::size_t capacity() { return N; }

private:
    std::array<std::optional<T>, N> slots_;
    std::size_t size_ = 0;
};

}  // namespace dojo
