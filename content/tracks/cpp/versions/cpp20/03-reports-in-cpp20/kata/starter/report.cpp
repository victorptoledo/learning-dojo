#include "report.hpp"

#include <stdexcept>

namespace dojo {

std::string numbered(const std::vector<std::string>& lines) {
    throw std::logic_error("todo: write numbered");
}

std::vector<std::string> pairs(const std::vector<std::string>& keys,
                               const std::vector<int>& values) {
    throw std::logic_error("todo: write pairs");
}

std::vector<std::vector<int>> chunks(const std::vector<int>& values, std::size_t n) {
    throw std::logic_error("todo: write chunks");
}

std::vector<std::string> errors(const std::vector<std::string>& lines) {
    throw std::logic_error("todo: write errors");
}

void write_summary(std::FILE* out, const std::vector<std::pair<std::string, int>>& counts) {
    throw std::logic_error("todo: write write_summary");
}

}  // namespace dojo
