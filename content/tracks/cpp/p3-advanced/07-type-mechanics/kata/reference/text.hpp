#pragma once
// text_of(x) turns a value into text and lets any type plug in its own to_text, found by ADL.

#include <cstddef>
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

inline std::string to_text(bool value) {
    return value ? "true" : "false";
}

inline std::string to_text(const std::string& value) {
    return '"' + value + '"';
}

template <class T>
std::string to_text(const std::vector<T>& values) {
    std::string out = "[";
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i > 0) {
            out += ", ";
        }
        out += text_of(values[i]);  // back through text_of, so elements get ADL too
    }
    return out + "]";
}

template <class T>
std::string to_text(const std::optional<T>& value) {
    return value ? text_of(*value) : "none";
}

}  // namespace fallback

template <class T>
std::string text_of(const T& value) {
    using fallback::to_text;  // the "std::swap two-step": fallbacks visible, ADL still on
    return to_text(value);
}

}  // namespace dojo
