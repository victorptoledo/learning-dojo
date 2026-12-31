#include "quiz.hpp"

#include <algorithm>
#include <unordered_map>
#include <utility>

namespace dojo {

namespace {

std::string trimmed(std::string_view text) {
    while (text.starts_with(' ')) {
        text.remove_prefix(1);
    }
    while (text.ends_with(' ')) {
        text.remove_suffix(1);
    }
    return std::string(text);
}

}  // namespace

std::vector<std::string> split(std::string_view line, char separator) {
    std::vector<std::string> parts;
    std::size_t at = line.find(separator);
    while (at != std::string_view::npos) {
        parts.push_back(trimmed(line.substr(0, at)));
        line.remove_prefix(at + 1);
        at = line.find(separator);
    }
    parts.push_back(trimmed(line));
    return parts;
}

std::map<std::string, int> totals(const std::vector<Answer>& answers) {
    std::map<std::string, int> points;
    for (const Answer& answer : answers) {
        points[answer.team] += answer.points;
    }
    return points;
}

std::vector<std::string> podium(const std::vector<Answer>& answers, std::size_t n) {
    const auto points = totals(answers);
    std::vector<std::pair<std::string, int>> ranking(points.begin(), points.end());
    std::ranges::sort(ranking, [](const auto& a, const auto& b) {
        if (a.second != b.second) {
            return a.second > b.second;
        }
        return a.first < b.first;
    });
    ranking.resize(std::min(n, ranking.size()));
    std::vector<std::string> names;
    names.reserve(ranking.size());
    for (const auto& [team, total] : ranking) {
        names.push_back(team);
    }
    return names;
}

std::vector<std::string> repeated(const std::vector<std::string>& names) {
    std::unordered_map<std::string, int> seen;
    std::vector<std::string> result;
    for (const std::string& name : names) {
        if (++seen[name] == 2) {
            result.push_back(name);
        }
    }
    return result;
}

}  // namespace dojo
