#include "quiz.hpp"

#include <stdexcept>

namespace dojo {

std::vector<std::string> split(std::string_view line, char separator) {
    (void)line;
    (void)separator;
    throw std::logic_error("todo: write split");
}

std::map<std::string, int> totals(const std::vector<Answer>& answers) {
    (void)answers;
    throw std::logic_error("todo: write totals");
}

std::vector<std::string> podium(const std::vector<Answer>& answers, std::size_t n) {
    (void)answers;
    (void)n;
    throw std::logic_error("todo: write podium");
}

std::vector<std::string> repeated(const std::vector<std::string>& names) {
    (void)names;
    throw std::logic_error("todo: write repeated");
}

}  // namespace dojo
