#include "report.hpp"

#include <algorithm>
#include <cstddef>
#include <format>
#include <stdexcept>
#include <string_view>

namespace dojo {

std::string numbered(const std::vector<std::string>& lines) {
    std::string out;
    for (std::size_t i = 0; i < lines.size(); ++i) {
        out += std::format("{}. {}\n", i + 1, lines[i]);
    }
    return out;
}

std::vector<std::string> pairs(const std::vector<std::string>& keys,
                               const std::vector<int>& values) {
    const std::size_t size = std::min(keys.size(), values.size());
    std::vector<std::string> out;
    out.reserve(size);
    for (std::size_t i = 0; i < size; ++i) {
        out.push_back(std::format("{}={}", keys[i], values[i]));
    }
    return out;
}

std::vector<std::vector<int>> chunks(const std::vector<int>& values, std::size_t n) {
    if (n == 0) {
        throw std::invalid_argument("chunk size must be positive");
    }
    std::vector<std::vector<int>> out;
    for (std::size_t start = 0; start < values.size(); start += n) {
        const std::size_t end = std::min(start + n, values.size());
        out.emplace_back(values.begin() + static_cast<std::ptrdiff_t>(start),
                         values.begin() + static_cast<std::ptrdiff_t>(end));
    }
    return out;
}

std::vector<std::string> errors(const std::vector<std::string>& lines) {
    std::vector<std::string> out;
    for (const std::string& line : lines) {
        if (std::string_view(line).find("ERROR") != std::string_view::npos) {
            out.push_back(line);
        }
    }
    return out;
}

void write_summary(std::FILE* out, const std::vector<std::pair<std::string, int>>& counts) {
    int total = 0;
    for (const auto& [name, count] : counts) {
        std::fputs(std::format("{}: {}\n", name, count).c_str(), out);
        total += count;
    }
    std::fputs(std::format("total: {}\n", total).c_str(), out);
}

}  // namespace dojo
