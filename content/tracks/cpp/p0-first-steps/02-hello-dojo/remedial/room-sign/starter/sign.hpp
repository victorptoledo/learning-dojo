#pragma once

#include <string>
#include <string_view>

namespace dojo {

// The text without white space at both ends, and with one space between words.
std::string squeeze(std::string_view text);

// The sign of a room: "[07] Blue Room".
std::string sign(int number, std::string_view room);

}  // namespace dojo
