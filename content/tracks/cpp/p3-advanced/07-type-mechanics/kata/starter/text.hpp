#pragma once
// text_of(x) turns a value into text and lets any type plug in its own to_text, found by ADL.

#include <optional>
#include <string>
#include <vector>

namespace dojo {

template <class T>
std::string text_of(const T& value);

namespace fallback {

// Types nobody taught us about.
template <class T>
std::string to_text(const T& /*value*/) {
    return "?";
}

inline std::string to_text(int value) {
    return std::to_string(value);
}

// ---- Yours: bool, std::string, std::vector<T> and std::optional<T> -----------------------

}  // namespace fallback

template <class T>
std::string text_of(const T& value) {
    return fallback::to_text(value);  // a qualified call: argument-dependent lookup never happens
}

}  // namespace dojo
