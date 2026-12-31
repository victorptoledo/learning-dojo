#pragma once

#include <cstddef>
#include <generator>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace dojo {

struct Peak {
    std::string name;
    int metres = 0;
};

// Each whole number in the text, one at a time.
std::generator<int> heights(std::string_view text);

// The sum of each group of per_day values.
std::vector<int> day_totals(std::span<const int> kilometres, std::size_t per_day);

// Each longest run of heights that go up at every step.
std::vector<std::vector<int>> climbs(std::span<const int> heights);

// The names of the peaks higher than metres, without repeats, in alphabetical order.
std::vector<std::string> names_above(std::span<const Peak> peaks, int metres);

}  // namespace dojo
