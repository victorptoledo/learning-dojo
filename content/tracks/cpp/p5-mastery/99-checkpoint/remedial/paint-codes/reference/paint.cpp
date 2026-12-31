#include "paint.hpp"

#include <algorithm>
#include <new>
#include <stdexcept>

#include "paint_c.hpp"

namespace dojo {

void Palette::define(std::string_view name, Color color) {
    if (name.empty()) {
        throw std::invalid_argument("a colour needs a name");
    }
    if (!colors_.try_emplace(std::string(name), color).second) {
        throw std::invalid_argument("this colour is already defined");
    }
}

const Color* Palette::find(std::string_view name) const noexcept {
    const auto found = colors_.find(name);
    return found == colors_.end() ? nullptr : &found->second;
}

}  // namespace dojo

struct paint_palette {
    dojo::Palette palette;
};

paint_palette* paint_new() noexcept {
    return new (std::nothrow) paint_palette;
}

void paint_free(paint_palette* palette) noexcept {
    delete palette;
}

paint_status paint_define(paint_palette* palette, const char* name, const char* code) noexcept {
    if (palette == nullptr || name == nullptr || code == nullptr) {
        return PAINT_INVALID;
    }
    const auto color = dojo::parse_color(code);
    if (!color) {
        return PAINT_INVALID;
    }
    try {
        palette->palette.define(name, *color);
        return PAINT_OK;
    } catch (const std::bad_alloc&) {
        return PAINT_NO_MEMORY;
    } catch (...) {
        return PAINT_INVALID;
    }
}

paint_status paint_find(const paint_palette* palette, const char* name,
                        std::uint8_t* rgb) noexcept {
    if (palette == nullptr || name == nullptr || rgb == nullptr) {
        return PAINT_INVALID;
    }
    const dojo::Color* color = palette->palette.find(name);
    if (color == nullptr) {
        return PAINT_NOT_FOUND;
    }
    std::ranges::copy(std::array{color->red, color->green, color->blue}, rgb);
    return PAINT_OK;
}
