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

// todo: specialise Count for void, T[N], std::array<T, N> and std::pair<A, B>.

}  // namespace dojo
