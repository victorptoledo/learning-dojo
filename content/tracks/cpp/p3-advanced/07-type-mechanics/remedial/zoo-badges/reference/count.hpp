#pragma once

#include <array>
#include <cstddef>
#include <type_traits>
#include <utility>

namespace dojo {

// The primary template: any type is one value.
template <typename T>
struct Count {
    static constexpr std::size_t value = 1;
};

// The number of simple values inside a T, const or not.
template <typename T>
constexpr std::size_t count_of = Count<std::remove_cv_t<T>>::value;

template <>
struct Count<void> {
    static constexpr std::size_t value = 0;
};

template <typename T, std::size_t N>
struct Count<T[N]> {
    static constexpr std::size_t value = N * count_of<T>;
};

template <typename T, std::size_t N>
struct Count<std::array<T, N>> {
    static constexpr std::size_t value = N * count_of<T>;
};

template <typename A, typename B>
struct Count<std::pair<A, B>> {
    static constexpr std::size_t value = count_of<A> + count_of<B>;
};

}  // namespace dojo
