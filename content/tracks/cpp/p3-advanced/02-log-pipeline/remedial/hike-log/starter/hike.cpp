#include "hike.hpp"

#include <stdexcept>

namespace dojo {

std::generator<int> heights(std::string_view text) {
    (void)text;
    throw std::logic_error("todo: write heights");
}

std::vector<int> day_totals(std::span<const int> kilometres, std::size_t per_day) {
    (void)kilometres;
    (void)per_day;
    throw std::logic_error("todo: write day_totals");
}

std::vector<std::vector<int>> climbs(std::span<const int> heights) {
    (void)heights;
    throw std::logic_error("todo: write climbs");
}

std::vector<std::string> names_above(std::span<const Peak> peaks, int metres) {
    (void)peaks;
    (void)metres;
    throw std::logic_error("todo: write names_above");
}

}  // namespace dojo
