#include "paint.hpp"

#include "paint_c.hpp"

namespace dojo {

void Palette::define(std::string_view name, Color color) {
    (void)name;
    (void)color;
    throw std::logic_error("todo: write define");
}

const Color* Palette::find(std::string_view name) const noexcept {
    (void)name;
    return nullptr;  // todo: write find
}

}  // namespace dojo

struct paint_palette {
    dojo::Palette palette;
};

// todo: write the four functions below.

paint_palette* paint_new() noexcept {
    return nullptr;
}

void paint_free(paint_palette* palette) noexcept {
    (void)palette;
}

paint_status paint_define(paint_palette* palette, const char* name, const char* code) noexcept {
    (void)palette;
    (void)name;
    (void)code;
    return PAINT_NO_MEMORY;
}

paint_status paint_find(const paint_palette* palette, const char* name,
                        std::uint8_t* rgb) noexcept {
    (void)palette;
    (void)name;
    (void)rgb;
    return PAINT_NO_MEMORY;
}
