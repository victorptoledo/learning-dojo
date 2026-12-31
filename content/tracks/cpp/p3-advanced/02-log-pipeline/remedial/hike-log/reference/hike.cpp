#include "hike.hpp"

#include <algorithm>
#include <charconv>
#include <functional>
#include <ranges>
#include <set>
#include <system_error>

namespace dojo {

std::generator<int> heights(std::string_view text) {
    constexpr std::string_view kSpace = " \t\r\n";
    std::size_t start = text.find_first_not_of(kSpace);
    while (start != std::string_view::npos) {
        const std::size_t stop = std::min(text.find_first_of(kSpace, start), text.size());
        const std::string_view word = text.substr(start, stop - start);
        int value = 0;
        const auto [ptr, error] = std::from_chars(word.data(), word.data() + word.size(), value);
        if (error == std::errc{} && ptr == word.data() + word.size()) {
            co_yield value;
        }
        start = text.find_first_not_of(kSpace, stop);
    }
}

std::vector<int> day_totals(std::span<const int> kilometres, std::size_t per_day) {
    if (per_day == 0) {
        return {};
    }
    const auto size = static_cast<std::ptrdiff_t>(std::min(per_day, kilometres.size() + 1));
    return kilometres | std::views::chunk(size) | std::views::transform([](auto day) {
               return std::ranges::fold_left(day, 0, std::plus{});
           }) |
           std::ranges::to<std::vector>();
}

std::vector<std::vector<int>> climbs(std::span<const int> heights) {
    return heights | std::views::chunk_by(std::less{}) |
           std::views::filter([](auto run) { return run.size() >= 2; }) |
           std::views::transform([](auto run) { return run | std::ranges::to<std::vector>(); }) |
           std::ranges::to<std::vector>();
}

std::vector<std::string> names_above(std::span<const Peak> peaks, int metres) {
    const auto names = peaks |
                       std::views::filter([metres](const Peak& p) { return p.metres > metres; }) |
                       std::views::transform(&Peak::name) | std::ranges::to<std::set>();
    return names | std::ranges::to<std::vector>();
}

}  // namespace dojo
