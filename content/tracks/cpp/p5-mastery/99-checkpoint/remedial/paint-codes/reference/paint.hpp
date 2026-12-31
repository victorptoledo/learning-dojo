#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <string>
#include <string_view>

namespace dojo {

struct Color {
    std::uint8_t red = 0;
    std::uint8_t green = 0;
    std::uint8_t blue = 0;

    bool operator==(const Color&) const = default;
};

// The value of a hexadecimal digit, or -1.
constexpr int hex_digit(char c) {
    if (c >= '0' && c <= '9') {
        return c - '0';
    }
    if (c >= 'a' && c <= 'f') {
        return c - 'a' + 10;
    }
    if (c >= 'A' && c <= 'F') {
        return c - 'A' + 10;
    }
    return -1;
}

// Reads "#ff8000".
constexpr std::optional<Color> parse_color(std::string_view text) {
    if (text.size() != 7 || text[0] != '#') {
        return std::nullopt;
    }
    std::array<std::uint8_t, 3> parts{};
    for (std::size_t i = 0; i < parts.size(); ++i) {
        const int high = hex_digit(text[1 + 2 * i]);
        const int low = hex_digit(text[2 + 2 * i]);
        if (high < 0 || low < 0) {
            return std::nullopt;
        }
        parts[i] = static_cast<std::uint8_t>(high * 16 + low);
    }
    return Color{parts[0], parts[1], parts[2]};
}

// N greys from black to white.
template <std::size_t N>
    requires(N >= 2)
constexpr std::array<Color, N> greys() {
    std::array<Color, N> result{};
    for (std::size_t i = 0; i < N; ++i) {
        const auto level = static_cast<std::uint8_t>(255 * i / (N - 1));
        result[i] = Color{level, level, level};
    }
    return result;
}

// Colours by name.
class Palette {
public:
    void define(std::string_view name, Color color);

    // The colour, or nullptr. Never allocates.
    const Color* find(std::string_view name) const noexcept;

private:
    std::map<std::string, Color, std::less<>> colors_;
};

}  // namespace dojo
