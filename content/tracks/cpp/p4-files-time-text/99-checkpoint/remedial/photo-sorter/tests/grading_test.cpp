#include <gtest/gtest.h>

#include <filesystem>
#include <fstream>
#include <iterator>
#include <set>
#include <string>

#include "photos.hpp"

namespace fs = std::filesystem;

namespace {

void write(const fs::path& path, const std::string& text) {
    fs::create_directories(path.parent_path());
    std::ofstream(path) << text;
}

std::string read(const fs::path& path) {
    std::ifstream in(path);
    return {std::istreambuf_iterator<char>(in), {}};
}

class Photos : public testing::Test {
protected:
    void SetUp() override {
        root = fs::path(testing::TempDir()) / "photo-sorter";
        fs::remove_all(root);
        fs::create_directories(root / "inbox");
    }
    void TearDown() override { fs::remove_all(root); }

    std::set<std::string> files() const {
        std::set<std::string> found;
        for (const auto& entry : fs::recursive_directory_iterator(root)) {
            if (entry.is_regular_file()) {
                found.insert(entry.path().lexically_relative(root).string());
            }
        }
        return found;
    }

    fs::path root;
};

using Names = std::set<std::string>;

}  // namespace

TEST(PhotoDate, RefusesOtherNames) {
    for (const auto* name : {"", "IMG_20260329.jpg", "IMG_20260329_.jpg", "IMG_2026032_12.jpg",
                             "img_20260329_1.jpg", "IMG_20260329_1.png", "IMG_2026o329_1.jpg",
                             "IMG_20260329-1.jpg", "IMG_+2026329_1.jpg", "IMG_.jpg"}) {
        EXPECT_EQ(dojo::photo_date(name), std::nullopt) << name;
    }
}

TEST(PhotoDate, TheDateMustExist) {
    using namespace std::chrono;
    EXPECT_EQ(dojo::photo_date("IMG_20260230_1.jpg"), std::nullopt);
    EXPECT_EQ(dojo::photo_date("IMG_20261301_1.jpg"), std::nullopt);
    EXPECT_EQ(dojo::photo_date("IMG_20260100_1.jpg"), std::nullopt);
    EXPECT_EQ(dojo::photo_date("IMG_20280229_1.jpg"), 2028y / 2 / 29);
}

TEST_F(Photos, GoIntoAFolderForEachMonth) {
    write(root / "inbox/IMG_20260329_1.jpg", "a");
    write(root / "inbox/IMG_20260301_2.jpg", "b");
    write(root / "inbox/IMG_20251231_3.jpg", "c");
    write(root / "inbox/notes.txt", "d");
    write(root / "inbox/old/IMG_20200101_4.jpg", "e");
    EXPECT_EQ(dojo::sort_photos(root / "inbox", root / "album"), (dojo::SortResult{3, 1}));
    EXPECT_EQ(files(),
              (Names{"album/2025-12/IMG_20251231_3.jpg", "album/2026-03/IMG_20260301_2.jpg",
                     "album/2026-03/IMG_20260329_1.jpg", "inbox/notes.txt",
                     "inbox/old/IMG_20200101_4.jpg"}));
    EXPECT_EQ(read(root / "album/2026-03/IMG_20260329_1.jpg"), "a");
}

TEST_F(Photos, NeverReplaceAFile) {
    write(root / "inbox/IMG_20260329_1.jpg", "new");
    write(root / "album/2026-03/IMG_20260329_1.jpg", "old");
    EXPECT_EQ(dojo::sort_photos(root / "inbox", root / "album"), (dojo::SortResult{0, 1}));
    EXPECT_EQ(read(root / "album/2026-03/IMG_20260329_1.jpg"), "old");
    EXPECT_EQ(read(root / "inbox/IMG_20260329_1.jpg"), "new");
}

TEST_F(Photos, AMissingInboxIsAnError) {
    const auto result = dojo::sort_photos(root / "nowhere", root / "album");
    ASSERT_FALSE(result.has_value());
    EXPECT_EQ(result.error(), std::errc::no_such_file_or_directory);
}

TEST_F(Photos, AFailedMoveIsAnError) {
    write(root / "inbox/IMG_20260329_1.jpg", "a");
    write(root / "album", "a file where the album should be");
    EXPECT_FALSE(dojo::sort_photos(root / "inbox", root / "album").has_value());
    EXPECT_EQ(read(root / "inbox/IMG_20260329_1.jpg"), "a");
}

TEST_F(Photos, TheIndexCountsEachFolder) {
    write(root / "album/2026-03/a.jpg", "");
    write(root / "album/2026-03/b.jpg", "");
    write(root / "album/2026-03/raw/c.jpg", "");
    write(root / "album/2025-12/d.jpg", "");
    write(root / "album/index.txt", "old and much longer than the new one, so it must be replaced");
    fs::create_directories(root / "album/2027-01");
    EXPECT_FALSE(dojo::write_index(root / "album"));
    EXPECT_EQ(read(root / "album/index.txt"), "2025-12: 1\n2026-03: 2\n2027-01: 0\n");
    EXPECT_EQ(files().size(), 5U) << "no temporary file may stay behind";
}

TEST_F(Photos, TheOldIndexIsNeverChangedInPlace) {
    write(root / "album/index.txt", "old");
    fs::create_hard_link(root / "album/index.txt", root / "other.txt");
    EXPECT_FALSE(dojo::write_index(root / "album"));
    EXPECT_EQ(read(root / "other.txt"), "old") << "write a temporary file and rename it";
    EXPECT_EQ(read(root / "album/index.txt"), "");
}

TEST_F(Photos, AnIndexThatCannotBeWritten) {
    EXPECT_TRUE(dojo::write_index(root / "nowhere"));
    fs::create_directories(root / "album/index.txt/in the way");
    EXPECT_TRUE(dojo::write_index(root / "album"));
    EXPECT_TRUE(files().empty()) << "no temporary file may stay behind";
}
