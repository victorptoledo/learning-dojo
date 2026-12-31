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

template <typename T>
concept Sized = requires(const T& t) {
    { t.size() } -> std::convertible_to<std::size_t>;
};

// The sum of the sizes of the elements.
template <std::ranges::input_range R>
    requires Sized<std::ranges::range_value_t<R>>
std::size_t total_size(R&& range) {
    std::size_t total = 0;
    for (const auto& element : range) {
        total += element.size();
    }
    return total;
}

// Whether the projection of every element is the same.
template <std::ranges::input_range R, typename Proj = std::identity>
bool all_equal(R&& range, Proj proj = {}) {
    std::optional<std::decay_t<std::invoke_result_t<Proj&, std::ranges::range_reference_t<R>>>>
        first;
    for (auto&& element : range) {
        if (!first) {
            first.emplace(std::invoke(proj, element));
        } else if (!(*first == std::invoke(proj, element))) {
            return false;
        }
    }
    return true;
}

// A stack of at most N values.
template <typename T, std::size_t N>
    requires(N > 0)
class FixedStack {
public:
    bool push(T value) {
        if (size_ == N) {
            return false;
        }
        slots_[size_].emplace(std::move(value));
        ++size_;
        return true;
    }

    std::optional<T> pop() {
        if (size_ == 0) {
            return std::nullopt;
        }
        --size_;
        return std::exchange(slots_[size_], std::nullopt);
    }

    T& top() {
        if (size_ == 0) {
            throw std::out_of_range("top of an empty stack");
        }
        return *slots_[size_ - 1];
    }

    std::size_t size() const { return size_; }
    static constexpr std::size_t capacity() { return N; }

private:
    std::array<std::optional<T>, N> slots_;
    std::size_t size_ = 0;
};

}  // namespace dojo
