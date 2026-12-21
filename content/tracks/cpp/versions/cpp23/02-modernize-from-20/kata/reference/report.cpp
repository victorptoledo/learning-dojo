#include "report.hpp"

#include <print>
#include <ranges>
#include <stdexcept>

namespace dojo {

std::string numbered(const std::vector<std::string>& lines) {
    std::string out;
    for (const auto& [i, line] : std::views::enumerate(lines)) {
        out += std::format("{}. {}\n", i + 1, line);
    }
    return out;
}

std::vector<std::string> pairs(const std::vector<std::string>& keys,
                               const std::vector<int>& values) {
    return std::views::zip(keys, values) | std::views::transform([](const auto& pair) {
               const auto& [key, value] = pair;
               return std::format("{}={}", key, value);
           }) |
           std::ranges::to<std::vector>();
}

std::vector<std::vector<int>> chunks(const std::vector<int>& values, std::size_t n) {
    if (n == 0) {
        throw std::invalid_argument("chunk size must be positive");
    }
    return values | std::views::chunk(n) | std::views::transform([](auto chunk) {
               return chunk | std::ranges::to<std::vector>();
           }) |
           std::ranges::to<std::vector>();
}

std::vector<std::string> errors(const std::vector<std::string>& lines) {
    return lines |
           std::views::filter([](const std::string& line) { return line.contains("ERROR"); }) |
           std::ranges::to<std::vector>();
}

void write_summary(std::FILE* out, const std::vector<std::pair<std::string, int>>& counts) {
    int total = 0;
    for (const auto& [name, count] : counts) {
        std::println(out, "{}: {}", name, count);
        total += count;
    }
    std::println(out, "total: {}", total);
}

}  // namespace dojo
