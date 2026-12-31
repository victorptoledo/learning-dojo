#include <gtest/gtest.h>

#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <new>
#include <stdexcept>
#include <string>
#include <type_traits>

#include "paint.hpp"
#include "paint_c.hpp"

namespace {
std::size_t allocations = 0;
bool fail_next = false;

// True when both functions can run while the program compiles.
template <int N>
constexpr bool works() {
    return dojo::parse_color("#010203") == dojo::Color{1, 2, 3} &&
           dojo::greys<N>().back() == dojo::Color{255, 255, 255};
}
template <int N>
concept AtCompileTime = requires { typename std::bool_constant<works<N>()>; };

void* allocate(std::size_t size) noexcept {
    ++allocations;
    if (fail_next) {
        fail_next = false;
        return nullptr;
    }
    return std::malloc(size == 0 ? 1 : size);
}
}  // namespace

void* operator new(std::size_t size) {
    if (void* memory = allocate(size)) {
        return memory;
    }
    throw std::bad_alloc();
}
void* operator new(std::size_t size, const std::nothrow_t&) noexcept {
    return allocate(size);
}
void operator delete(void* memory) noexcept {
    std::free(memory);
}
void operator delete(void* memory, std::size_t) noexcept {
    std::free(memory);
}
void operator delete(void* memory, const std::nothrow_t&) noexcept {
    std::free(memory);
}

using dojo::Color;

TEST(ParseColor, UpperAndLowerCase) {
    EXPECT_EQ(dojo::parse_color("#00aAfF"), (Color{0, 170, 255}));
    EXPECT_EQ(dojo::parse_color("#000000"), (Color{0, 0, 0}));
}

TEST(ParseColor, RefusesOtherText) {
    for (const auto* text :
         {"", "#", "ff8000", "#ff800", "#ff80000", "#ff800g", "#-f8000", "0ff8000"}) {
        EXPECT_EQ(dojo::parse_color(text), std::nullopt) << text;
    }
}

TEST(Greys, FromBlackToWhite) {
    const auto five = dojo::greys<5>();
    EXPECT_EQ(five.front(), (Color{0, 0, 0}));
    EXPECT_EQ(five[1], (Color{63, 63, 63}));
    EXPECT_EQ(five[2], (Color{127, 127, 127}));
    EXPECT_EQ(five.back(), (Color{255, 255, 255}));
    EXPECT_EQ(dojo::greys<2>().size(), 2U);
}

TEST(Constexpr, BothWorkAtCompileTime) {
    EXPECT_TRUE(AtCompileTime<3>);
}

TEST(Palette, DefinesAndFinds) {
    dojo::Palette palette;
    palette.define("sky", {1, 2, 3});
    ASSERT_NE(palette.find("sky"), nullptr);
    EXPECT_EQ(*palette.find("sky"), (Color{1, 2, 3}));
    EXPECT_EQ(palette.find("sea"), nullptr);
}

TEST(Palette, RefusesABadName) {
    dojo::Palette palette;
    palette.define("sky", {1, 2, 3});
    EXPECT_THROW(palette.define("", {}), std::invalid_argument);
    EXPECT_THROW(palette.define("sky", {9, 9, 9}), std::invalid_argument);
    EXPECT_EQ(*palette.find("sky"), (Color{1, 2, 3}));
}

TEST(Palette, FindDoesNotAllocate) {
    const std::string name = "a name that is much too long for the small-string buffer";
    dojo::Palette palette;
    palette.define(name, {1, 2, 3});
    const std::size_t before = allocations;
    const Color* found = palette.find(name.c_str());
    EXPECT_EQ(allocations, before);
    EXPECT_NE(found, nullptr);
}

TEST(CInterface, DefinesAndFinds) {
    paint_palette* p = paint_new();
    ASSERT_NE(p, nullptr);
    std::array<std::uint8_t, 3> rgb{};
    EXPECT_EQ(paint_define(p, "sky", "#0a0b0c"), PAINT_OK);
    EXPECT_EQ(paint_find(p, "sky", rgb.data()), PAINT_OK);
    EXPECT_EQ(rgb, (std::array<std::uint8_t, 3>{10, 11, 12}));
    EXPECT_EQ(paint_find(p, "sea", rgb.data()), PAINT_NOT_FOUND);
    paint_free(p);
    paint_free(nullptr);
}

TEST(CInterface, ReportsInvalidArguments) {
    paint_palette* p = paint_new();
    ASSERT_NE(p, nullptr);
    std::array<std::uint8_t, 3> rgb{};
    EXPECT_EQ(paint_define(nullptr, "sky", "#0a0b0c"), PAINT_INVALID);
    EXPECT_EQ(paint_define(p, nullptr, "#0a0b0c"), PAINT_INVALID);
    EXPECT_EQ(paint_define(p, "sky", nullptr), PAINT_INVALID);
    EXPECT_EQ(paint_define(p, "sky", "blue"), PAINT_INVALID);
    EXPECT_EQ(paint_define(p, "", "#0a0b0c"), PAINT_INVALID);
    EXPECT_EQ(paint_define(p, "sky", "#0a0b0c"), PAINT_OK);
    EXPECT_EQ(paint_define(p, "sky", "#0a0b0c"), PAINT_INVALID);
    EXPECT_EQ(paint_find(nullptr, "sky", rgb.data()), PAINT_INVALID);
    EXPECT_EQ(paint_find(p, nullptr, rgb.data()), PAINT_INVALID);
    EXPECT_EQ(paint_find(p, "sky", nullptr), PAINT_INVALID);
    paint_free(p);
}

TEST(CInterface, SurvivesWithoutMemory) {
    fail_next = true;
    EXPECT_EQ(paint_new(), nullptr);
    fail_next = false;
    paint_palette* p = paint_new();
    ASSERT_NE(p, nullptr);
    const char* name = "a name that is much too long for the small-string buffer";
    fail_next = true;
    EXPECT_EQ(paint_define(p, name, "#0a0b0c"), PAINT_NO_MEMORY);
    fail_next = false;
    std::array<std::uint8_t, 3> rgb{};
    EXPECT_EQ(paint_find(p, name, rgb.data()), PAINT_NOT_FOUND);
    EXPECT_EQ(paint_define(p, name, "#0a0b0c"), PAINT_OK);
    paint_free(p);
}
