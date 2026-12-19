// Helpers shared by the contract tests of every stage.
#pragma once

#include <gtest/gtest.h>

#include <chrono>
#include <filesystem>
#include <fstream>
#include <string>
#include <string_view>
#include <system_error>

#include "logconv.hpp"

namespace dojo_testing {

// A UTC time to the millisecond.
inline dojo::Millis utc(int y, unsigned m, unsigned d, int hh, int mm, int ss, int ms = 0) {
    using namespace std::chrono;
    return sys_days{year{y} / month{m} / day{d}} + hours{hh} + minutes{mm} + seconds{ss} +
           milliseconds{ms};
}

// A folder of its own for each test, removed at the end.
class Folder {
public:
    Folder() : path_(std::filesystem::path(testing::TempDir()) / unique_name()) {
        std::filesystem::remove_all(path_);
        std::filesystem::create_directories(path_);
    }
    ~Folder() {
        std::error_code ignored;
        std::filesystem::remove_all(path_, ignored);
    }
    Folder(const Folder&) = delete;
    Folder& operator=(const Folder&) = delete;

    std::filesystem::path write(const std::string& name, std::string_view text) const {
        const auto file = path_ / name;
        std::ofstream(file, std::ios::binary) << text;
        return file;
    }

    std::string read(const std::string& name) const {
        std::ifstream in(path_ / name, std::ios::binary);
        return {std::istreambuf_iterator<char>(in), std::istreambuf_iterator<char>()};
    }

    const std::filesystem::path& path() const { return path_; }

private:
    static std::string unique_name() {
        const auto* test = testing::UnitTest::GetInstance()->current_test_info();
        return std::string("dojo-logconv-") + test->test_suite_name() + "-" + test->name();
    }

    std::filesystem::path path_;
};

}  // namespace dojo_testing
