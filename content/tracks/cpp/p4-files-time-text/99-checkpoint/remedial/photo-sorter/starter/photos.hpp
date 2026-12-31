#pragma once

#include <chrono>
#include <expected>
#include <filesystem>
#include <optional>
#include <string_view>
#include <system_error>

namespace dojo {

// The date in the name of a photo: IMG_20260329_1.jpg.
std::optional<std::chrono::year_month_day> photo_date(std::string_view name);

struct SortResult {
    int moved = 0;
    int skipped = 0;

    bool operator==(const SortResult&) const = default;
};

// Moves the photos of the inbox into one folder for each month of the album.
std::expected<SortResult, std::error_code> sort_photos(const std::filesystem::path& inbox,
                                                       const std::filesystem::path& album);

// Replaces album/index.txt with the number of files in each folder.
std::error_code write_index(const std::filesystem::path& album);

}  // namespace dojo
