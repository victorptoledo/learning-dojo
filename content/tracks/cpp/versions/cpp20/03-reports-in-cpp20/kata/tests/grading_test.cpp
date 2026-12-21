#include <gtest/gtest.h>

#include <cstdio>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include "report.hpp"

namespace {

std::string summary_of(const std::vector<std::pair<std::string, int>>& counts) {
    std::FILE* file = std::tmpfile();
    if (file == nullptr) {
        ADD_FAILURE() << "tmpfile failed";
        return {};
    }
    dojo::write_summary(file, counts);
    std::rewind(file);
    std::string text;
    for (int c = std::fgetc(file); c != EOF; c = std::fgetc(file)) {
        text.push_back(static_cast<char>(c));
    }
    std::fclose(file);
    return text;
}

}  // namespace

TEST(Numbered, NumbersFromOne) {
    EXPECT_EQ(dojo::numbered({"first", "second", "third"}), "1. first\n2. second\n3. third\n");
}

TEST(Numbered, EmptyAndBlankLines) {
    EXPECT_EQ(dojo::numbered({}), "");
    EXPECT_EQ(dojo::numbered({""}), "1. \n");
}

TEST(Numbered, TwoDigitNumbers) {
    const std::vector<std::string> lines(12, "x");
    const std::string text = dojo::numbered(lines);
    EXPECT_NE(text.find("\n10. x\n"), std::string::npos);
    EXPECT_TRUE(text.ends_with("12. x\n"));
}

TEST(Pairs, ZipsToTheShorter) {
    const std::vector<std::string> expected{"a=1", "b=-2"};
    EXPECT_EQ(dojo::pairs({"a", "b", "c"}, {1, -2}), expected);
    EXPECT_EQ(dojo::pairs({"a"}, {7, 8, 9}), std::vector<std::string>{"a=7"});
    EXPECT_TRUE(dojo::pairs({}, {1}).empty());
}

TEST(Chunks, GroupsInOrder) {
    const std::vector<std::vector<int>> expected{{1, 2}, {3, 4}, {5}};
    EXPECT_EQ(dojo::chunks({1, 2, 3, 4, 5}, 2), expected);
    EXPECT_EQ(dojo::chunks({1, 2, 3}, 3), (std::vector<std::vector<int>>{{1, 2, 3}}));
    EXPECT_EQ(dojo::chunks({1, 2}, 5), (std::vector<std::vector<int>>{{1, 2}}));
    EXPECT_TRUE(dojo::chunks({}, 4).empty());
}

TEST(Chunks, ZeroThrows) {
    EXPECT_THROW(dojo::chunks({1, 2}, 0), std::invalid_argument);
}

TEST(Errors, KeepsMatchingLinesInOrder) {
    const std::vector<std::string> lines{"ERROR disk", "ok", "error lower", "late ERROR", "ERR"};
    const std::vector<std::string> expected{"ERROR disk", "late ERROR"};
    EXPECT_EQ(dojo::errors(lines), expected);
    EXPECT_TRUE(dojo::errors({}).empty());
}

TEST(Summary, WritesCountsAndTotal) {
    EXPECT_EQ(summary_of({{"get", 3}, {"post", 4}}), "get: 3\npost: 4\ntotal: 7\n");
    EXPECT_EQ(summary_of({}), "total: 0\n");
}
