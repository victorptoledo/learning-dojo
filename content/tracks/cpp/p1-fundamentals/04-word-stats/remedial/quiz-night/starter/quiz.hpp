#pragma once

#include <cstddef>
#include <map>
#include <string>
#include <string_view>
#include <vector>

namespace dojo {

// The points that a team got for one answer.
struct Answer {
    std::string team;
    int points = 0;
};

// The parts of the line between separators, without spaces at both ends of each part.
std::vector<std::string> split(std::string_view line, char separator);

// The points of each team.
std::map<std::string, int> totals(const std::vector<Answer>& answers);

// The n teams with the most points, best first; equal totals in alphabetical order.
std::vector<std::string> podium(const std::vector<Answer>& answers, std::size_t n);

// Each name that appears more than once, in the order of its second appearance.
std::vector<std::string> repeated(const std::vector<std::string>& names);

}  // namespace dojo
