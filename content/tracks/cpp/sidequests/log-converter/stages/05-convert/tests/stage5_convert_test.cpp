#include <gtest/gtest.h>

#include <filesystem>
#include <string>
#include <system_error>

#include "logconv.hpp"
#include "logconv_testing.hpp"

using dojo::convert;
using dojo::Format;
using dojo::Options;
using dojo::parse_levels;
using dojo::Stats;
using dojo_testing::Folder;
using dojo_testing::utc;

namespace {

void write_logs(const Folder& folder) {
    folder.write("api.log.1",
                 "2026-05-01T10:00:00Z DEBUG \"start\"\n"
                 "2026-05-01T10:00:01Z INFO \"request\" path=/a\n"
                 "not a record\n"
                 "2026-05-01T10:00:03Z ERROR \"boom\" code=500\n");
    folder.write("api.log",
                 "2026-05-01T12:00:01+02:00 INFO \"request\" path=/a\n"
                 "2026-05-01T10:00:02Z WARN \"slow\" ms=900\n"
                 "2026-05-01T10:00:04Z INFO \"request\" path=/b\n");
}

}  // namespace

TEST(Stage5Convert, WritesEveryRecordOnceInLogfmt) {
    const Folder folder;
    write_logs(folder);
    const auto stats = convert(folder.path(), "api", folder.path() / "out.log", Options{});
    ASSERT_TRUE(stats.has_value());
    EXPECT_EQ(*stats, (Stats{.read = 7, .bad = 1, .filtered = 0, .duplicates = 1, .written = 5}));
    EXPECT_EQ(folder.read("out.log"),
              "2026-05-01T10:00:00.000Z DEBUG \"start\"\n"
              "2026-05-01T10:00:01.000Z INFO \"request\" path=/a\n"
              "2026-05-01T10:00:02.000Z WARN \"slow\" ms=900\n"
              "2026-05-01T10:00:03.000Z ERROR \"boom\" code=500\n"
              "2026-05-01T10:00:04.000Z INFO \"request\" path=/b\n");
}

TEST(Stage5Convert, FiltersByLevelAndWindow) {
    const Folder folder;
    write_logs(folder);
    Options options;
    options.levels = parse_levels("INFO+");
    options.from = utc(2026, 5, 1, 10, 0, 1);
    options.to = utc(2026, 5, 1, 10, 0, 4);
    options.format = Format::Short;
    const auto stats = convert(folder.path(), "api", folder.path() / "out.txt", options);
    ASSERT_TRUE(stats.has_value());
    EXPECT_EQ(*stats, (Stats{.read = 7, .bad = 1, .filtered = 2, .duplicates = 1, .written = 3}));
    EXPECT_EQ(folder.read("out.txt"), "10:00:01 I request\n10:00:02 W slow\n10:00:03 E boom\n");
}

TEST(Stage5Convert, JsonLinesWithoutDedupe) {
    const Folder folder;
    write_logs(folder);
    Options options;
    options.levels = parse_levels("INFO");
    options.format = Format::Json;
    options.dedupe = false;
    const auto stats = convert(folder.path(), "api", folder.path() / "out.jsonl", options);
    ASSERT_TRUE(stats.has_value());
    EXPECT_EQ(*stats, (Stats{.read = 7, .bad = 1, .filtered = 3, .duplicates = 0, .written = 3}));
    EXPECT_EQ(
        folder.read("out.jsonl"),
        R"({"at":"2026-05-01T10:00:01.000Z","level":"info","message":"request","fields":{"path":"/a"}})"
        "\n"
        R"({"at":"2026-05-01T10:00:01.000Z","level":"info","message":"request","fields":{"path":"/a"}})"
        "\n"
        R"({"at":"2026-05-01T10:00:04.000Z","level":"info","message":"request","fields":{"path":"/b"}})"
        "\n");
}

TEST(Stage5Convert, ReplacesTheOutputAndLeavesNoTemporaryFile) {
    const Folder folder;
    write_logs(folder);
    folder.write("out.log", "old contents that are much longer than the new ones will be\n");
    Options options;
    options.levels = parse_levels("ERROR");
    ASSERT_TRUE(convert(folder.path(), "api", folder.path() / "out.log", options).has_value());
    EXPECT_EQ(folder.read("out.log"), "2026-05-01T10:00:03.000Z ERROR \"boom\" code=500\n");
    std::size_t files = 0;
    for (const auto& entry : std::filesystem::directory_iterator(folder.path())) {
        (void)entry;
        ++files;
    }
    EXPECT_EQ(files, 3U);  // api.log, api.log.1 and out.log
}

TEST(Stage5Convert, ErrorsLeaveTheOutputAlone) {
    const Folder folder;
    write_logs(folder);
    folder.write("out.log", "keep me\n");
    const auto missing = convert(folder.path() / "nope", "api", folder.path() / "out.log", {});
    ASSERT_FALSE(missing.has_value());
    EXPECT_EQ(missing.error(), std::make_error_code(std::errc::no_such_file_or_directory));
    const auto no_folder =
        convert(folder.path(), "api", folder.path() / "missing" / "out.log", Options{});
    EXPECT_FALSE(no_folder.has_value());
    EXPECT_EQ(folder.read("out.log"), "keep me\n");
}

TEST(Stage5Convert, TwoLinesWithTheSameChecksumAreNotDuplicates) {
    // These two lines have the same CRC-32 (0xaee812d1) and are different records.
    const Folder folder;
    folder.write("api.log",
                 "2026-05-01T10:00:05Z INFO \"request\" id=af899a\n"
                 "2026-05-01T10:00:05Z INFO \"request\" id=1180229\n");
    ASSERT_EQ(dojo::crc32("2026-05-01T10:00:05.000Z INFO \"request\" id=af899a"),
              dojo::crc32("2026-05-01T10:00:05.000Z INFO \"request\" id=1180229"));
    const auto stats = convert(folder.path(), "api", folder.path() / "out.log", Options{});
    ASSERT_TRUE(stats.has_value());
    EXPECT_EQ(*stats, (Stats{.read = 2, .bad = 0, .filtered = 0, .duplicates = 0, .written = 2}));
    EXPECT_EQ(folder.read("out.log"),
              "2026-05-01T10:00:05.000Z INFO \"request\" id=af899a\n"
              "2026-05-01T10:00:05.000Z INFO \"request\" id=1180229\n");
}
