#pragma once

#include <cstdint>

// The interface for C programs. No exception ever leaves these functions.
extern "C" {

struct paint_palette;

enum paint_status { PAINT_OK = 0, PAINT_NOT_FOUND = 1, PAINT_INVALID = 2, PAINT_NO_MEMORY = 3 };

paint_palette* paint_new() noexcept;
void paint_free(paint_palette* palette) noexcept;

// Defines name as code, for example "#ff8000".
paint_status paint_define(paint_palette* palette, const char* name, const char* code) noexcept;

// Writes red, green and blue into rgb[0], rgb[1] and rgb[2].
paint_status paint_find(const paint_palette* palette, const char* name, std::uint8_t* rgb) noexcept;
}
