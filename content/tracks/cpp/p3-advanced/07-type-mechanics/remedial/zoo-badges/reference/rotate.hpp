#pragma once

#include <utility>

namespace dojo {

// Moves the values one place to the left: 1 2 3 becomes 2 3 1.
template <typename T>
void rotate_left(T& a, T& b, T& c) {
    using std::swap;  // the fallback; ADL finds the type's own swap first
    swap(a, b);
    swap(b, c);
}

}  // namespace dojo
