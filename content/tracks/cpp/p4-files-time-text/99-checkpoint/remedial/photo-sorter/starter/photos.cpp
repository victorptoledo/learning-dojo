#include "photos.hpp"

#include <stdexcept>

namespace dojo {

std::optional<std::chrono::year_month_day> photo_date(std::string_view name) {
    (void)name;
    throw std::logic_error("todo: write photo_date");
}

std::expected<SortResult, std::error_code> sort_photos(const std::filesystem::path& inbox,
                                                       const std::filesystem::path& album) {
    (void)inbox;
    (void)album;
    throw std::logic_error("todo: write sort_photos");
}

std::error_code write_index(const std::filesystem::path& album) {
    (void)album;
    throw std::logic_error("todo: write write_index");
}

}  // namespace dojo
