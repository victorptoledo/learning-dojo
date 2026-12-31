#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>

namespace dojo {

struct Color {
    std::uint8_t red = 0;
    std::uint8_t green = 0;
    std::uint8_t blue = 0;

    bool operator==(const Color&) const = default;
};

// Reads "#ff8000".
constexpr std::optional<Color> parse_color(std::string_view text) {
    (void)text;
    throw std::logic_error("todo: write parse_color");
}

// N greys from black to white.
template <std::size_t N>
    requires(N >= 2)
constexpr std::array<Color, N> greys() {
    throw std::logic_error("todo: write greys");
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
