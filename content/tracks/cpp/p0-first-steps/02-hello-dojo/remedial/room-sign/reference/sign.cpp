#include "sign.hpp"

#include <cctype>
#include <format>

namespace dojo {

std::string squeeze(std::string_view text) {
    std::string result;
    bool space_due = false;
    for (const char c : text) {
        if (std::isspace(static_cast<unsigned char>(c)) != 0) {
            space_due = !result.empty();
            continue;
        }
        if (space_due) {
            result += ' ';
            space_due = false;
        }
        result += c;
    }
    return result;
}

std::string sign(int number, std::string_view room) {
    const std::string name = squeeze(room);
    return std::format("[{:02}] {}", number, name.empty() ? "Room" : name);
}

}  // namespace dojo
