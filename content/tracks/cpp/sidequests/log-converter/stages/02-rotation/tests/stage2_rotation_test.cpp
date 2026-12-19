#include <gtest/gtest.h>

#include <string>
#include <system_error>
#include <vector>

#include "logconv.hpp"
#include "logconv_testing.hpp"

using dojo::BadLine;
using dojo::merge_dir;
using dojo::ParseError;
using dojo::ParseErrorKind;
using dojo_testing::Folder;
using dojo_testing::utc;
using Messages = std::vector<std::string>;

namespace {

Messages messages(const dojo::Merged& merged) {
    Messages out;
    for (const auto& record : merged.records) {
        out.push_back(record.message);
    }
    return out;
}

}  // namespace

TEST(Stage2Rotation, MergesRotationsOldestFirst) {
    const Folder folder;
    folder.write("app.log.2", "2026-05-01T10:00:00Z INFO \"a\"\n2026-05-01T10:00:02Z INFO \"c\"\n");
    folder.write("app.log.1", "2026-05-01T10:00:01Z INFO \"b\"\n2026-05-01T10:00:03Z INFO \"d\"\n");
    folder.write("app.log", "2026-05-01T09:00:04+02:00 INFO \"e\"\n");
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_EQ(messages(*merged), (Messages{"e", "a", "b", "c", "d"}));
    EXPECT_EQ(merged->records.front().at, utc(2026, 5, 1, 7, 0, 4));
    EXPECT_TRUE(merged->bad.empty());
}

TEST(Stage2Rotation, SameTimeKeepsFileThenLineOrder) {
    const Folder folder;
    folder.write("app.log.1",
                 "2026-05-01T10:00:00Z INFO \"old 1\"\n"
                 "2026-05-01T10:00:00Z INFO \"old 2\"\n");
    folder.write("app.log", "2026-05-01T10:00:00.000Z INFO \"new\"\n");
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_EQ(messages(*merged), (Messages{"old 1", "old 2", "new"}));
}

TEST(Stage2Rotation, StopsAtTheFirstMissingRotation) {
    const Folder folder;
    folder.write("app.log.1", "2026-05-01T10:00:01Z INFO \"one\"\n");
    folder.write("app.log.3", "2026-05-01T10:00:03Z INFO \"three\"\n");
    folder.write("other.log", "2026-05-01T10:00:00Z INFO \"other\"\n");
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_EQ(messages(*merged), (Messages{"one"}));
}

TEST(Stage2Rotation, BadLinesAreKeptWithFileAndLine) {
    const Folder folder;
    folder.write("app.log.1",
                 "2026-05-01T10:00:00Z INFO \"ok\"\r\n\r\n"
                 "2026-05-01T10:00:01Z LOUD \"x\"\n");
    folder.write("app.log", "garbage\n2026-05-01T10:00:02Z WARN \"fine\" k=v\n");
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_EQ(messages(*merged), (Messages{"ok", "fine"}));
    EXPECT_EQ(merged->bad, (std::vector<BadLine>{
                               {"app.log.1", 3, ParseError{22, ParseErrorKind::BadLevel}},
                               {"app.log", 1, ParseError{1, ParseErrorKind::BadTime}},
                           }));
}

TEST(Stage2Rotation, TheLiveFileMayEndInAHalfWrittenLine) {
    const Folder folder;
    folder.write("app.log.1", "2026-05-01T10:00:00Z INFO \"rotated\"");
    folder.write("app.log", "2026-05-01T10:00:01Z INFO \"done\"\n2026-05-01T10:00:02Z INF");
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_EQ(messages(*merged), (Messages{"rotated", "done"}));
    EXPECT_TRUE(merged->bad.empty());
}

TEST(Stage2Rotation, NoLogsIsAnEmptyResult) {
    const Folder folder;
    const auto merged = merge_dir(folder.path(), "app");
    ASSERT_TRUE(merged.has_value());
    EXPECT_TRUE(merged->records.empty());
    EXPECT_TRUE(merged->bad.empty());
}

TEST(Stage2Rotation, AMissingFolderOrAFileIsAnError) {
    const Folder folder;
    const auto file = folder.write("app.log", "");
    const auto missing = merge_dir(folder.path() / "nope", "app");
    ASSERT_FALSE(missing.has_value());
    EXPECT_EQ(missing.error(), std::make_error_code(std::errc::no_such_file_or_directory));
    const auto not_dir = merge_dir(file, "app");
    ASSERT_FALSE(not_dir.has_value());
    EXPECT_EQ(not_dir.error(), std::make_error_code(std::errc::not_a_directory));
}
