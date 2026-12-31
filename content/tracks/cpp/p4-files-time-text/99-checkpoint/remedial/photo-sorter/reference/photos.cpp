#include "photos.hpp"

#include <algorithm>
#include <charconv>
#include <format>
#include <fstream>
#include <map>
#include <string>
#include <vector>

namespace dojo {

namespace fs = std::filesystem;

namespace {

// Every entry of a folder, read before anything in it changes.
std::expected<std::vector<fs::directory_entry>, std::error_code> entries(const fs::path& folder) {
    std::error_code error;
    std::vector<fs::directory_entry> found;
    fs::directory_iterator at(folder, error);
    while (!error && at != fs::directory_iterator()) {
        found.push_back(*at);
        at.increment(error);
    }
    if (error) {
        return std::unexpected(error);
    }
    return found;
}

bool is_file(const fs::directory_entry& entry) {
    std::error_code ignored;
    return entry.is_regular_file(ignored);
}

}  // namespace

std::optional<std::chrono::year_month_day> photo_date(std::string_view name) {
    constexpr std::string_view kStart = "IMG_";
    constexpr std::string_view kEnd = ".jpg";
    constexpr std::size_t kDigits = 8;
    if (!name.starts_with(kStart) || !name.ends_with(kEnd) ||
        name.size() < kStart.size() + kDigits + 2 + kEnd.size()) {
        return std::nullopt;
    }
    name.remove_prefix(kStart.size());
    const std::string_view digits = name.substr(0, kDigits);
    unsigned value = 0;
    const auto [ptr, error] = std::from_chars(digits.data(), digits.data() + digits.size(), value);
    if (error != std::errc{} || ptr != digits.data() + digits.size() || name[kDigits] != '_') {
        return std::nullopt;
    }
    const std::chrono::year_month_day date{std::chrono::year(static_cast<int>(value / 10000)),
                                           std::chrono::month(value / 100 % 100),
                                           std::chrono::day(value % 100)};
    if (!date.ok()) {
        return std::nullopt;
    }
    return date;
}

std::expected<SortResult, std::error_code> sort_photos(const fs::path& inbox,
                                                       const fs::path& album) {
    const auto found = entries(inbox);
    if (!found) {
        return std::unexpected(found.error());
    }
    SortResult result;
    for (const fs::directory_entry& entry : *found) {
        if (!is_file(entry)) {
            continue;
        }
        const fs::path name = entry.path().filename();
        const auto date = photo_date(name.string());
        if (!date) {
            ++result.skipped;
            continue;
        }
        const fs::path folder = album / std::format("{:%Y-%m}", *date);
        std::error_code error;
        fs::create_directories(folder, error);
        if (error) {
            return std::unexpected(error);
        }
        const bool taken = fs::exists(folder / name, error);
        if (error) {
            return std::unexpected(error);
        }
        if (taken) {
            ++result.skipped;
            continue;
        }
        fs::rename(entry.path(), folder / name, error);
        if (error) {
            return std::unexpected(error);
        }
        ++result.moved;
    }
    return result;
}

std::error_code write_index(const fs::path& album) {
    const auto folders = entries(album);
    if (!folders) {
        return folders.error();
    }
    std::map<std::string, std::ptrdiff_t> counts;
    for (const fs::directory_entry& folder : *folders) {
        std::error_code ignored;
        if (!folder.is_directory(ignored)) {
            continue;
        }
        const auto photos = entries(folder.path());
        if (!photos) {
            return photos.error();
        }
        counts[folder.path().filename().string()] = std::ranges::count_if(*photos, is_file);
    }
    const fs::path temporary = album / ".index.txt.tmp";
    std::error_code error;
    {
        std::ofstream out(temporary, std::ios::binary);
        for (const auto& [name, count] : counts) {
            out << std::format("{}: {}\n", name, count);
        }
        out.close();
        if (!out) {
            error = std::make_error_code(std::errc::io_error);
        }
    }
    if (!error) {
        fs::rename(temporary, album / "index.txt", error);
    }
    if (error) {
        std::error_code ignored;
        fs::remove(temporary, ignored);
    }
    return error;
}

}  // namespace dojo
