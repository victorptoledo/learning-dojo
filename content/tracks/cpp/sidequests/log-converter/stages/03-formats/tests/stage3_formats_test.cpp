#include <gtest/gtest.h>

#include <format>
#include <string>
#include <string_view>

#include "logconv.hpp"
#include "logconv_testing.hpp"

using dojo::Level;
using dojo::parse_line;
using dojo::Record;
using dojo_testing::utc;

namespace {

Record sample() {
    return Record{utc(2026, 5, 1, 7, 0, 4, 250),
                  Level::Warn,
                  "disk \"sda1\" almost full",
                  {{"used", "91"}, {"path", "/var/lib a"}, {"empty", ""}}};
}

}  // namespace

TEST(Stage3Formats, LogfmtIsCanonical) {
    EXPECT_EQ(std::format("{}", sample()),
              R"(2026-05-01T07:00:04.250Z WARN "disk \"sda1\" almost full" used=91 )"
              R"(path="/var/lib a" empty="")");
    const Record plain{utc(2026, 1, 2, 3, 4, 5), Level::Debug, "", {}};
    EXPECT_EQ(std::format("{}", plain), R"(2026-01-02T03:04:05.000Z DEBUG "")");
}

TEST(Stage3Formats, LogfmtReadsBack) {
    for (const auto* line :
         {R"(2026-03-29T01:30:00+01:00 ERROR "a\\b\n\tc" k="x=y" q="say \"hi\"")",
          R"(2026-03-29T01:30:00.007-03:00 INFO "plain" a=1 b.c=two_3)"}) {
        const auto record = parse_line(line);
        ASSERT_TRUE(record.has_value()) << line;
        const auto again = parse_line(std::format("{}", *record));
        ASSERT_TRUE(again.has_value()) << std::format("{}", *record);
        EXPECT_EQ(*again, *record);
    }
}

TEST(Stage3Formats, JsonEscapesEverything) {
    EXPECT_EQ(std::format("{:json}", sample()),
              R"({"at":"2026-05-01T07:00:04.250Z","level":"warn",)"
              R"("message":"disk \"sda1\" almost full",)"
              R"("fields":{"used":"91","path":"/var/lib a","empty":""}})");
    const Record control{
        utc(2026, 1, 1, 0, 0, 0), Level::Error, std::string("a\nb\x01", 4), {{"k", "back\\slash"}}};
    EXPECT_EQ(std::format("{:json}", control),
              R"({"at":"2026-01-01T00:00:00.000Z","level":"error","message":"a\nb\u0001",)"
              R"("fields":{"k":"back\\slash"}})");
}

TEST(Stage3Formats, ShortIsTimeLetterAndMessage) {
    EXPECT_EQ(std::format("{:short}", sample()), "07:00:04 W disk \"sda1\" almost full");
    const Record info{utc(2026, 1, 1, 23, 59, 59, 999), Level::Info, "bye", {{"k", "v"}}};
    EXPECT_EQ(std::format("{:short}", info), "23:59:59 I bye");
}

TEST(Stage3Formats, FormatsInsideOtherText) {
    const Record debug{utc(2026, 1, 1, 0, 0, 0), Level::Debug, "x", {}};
    EXPECT_EQ(std::format("[{:short}] [{:json}]", debug, debug),
              R"([00:00:00 D x] [{"at":"2026-01-01T00:00:00.000Z","level":"debug",)"
              R"("message":"x","fields":{}}])");
}

TEST(Stage3Formats, UnknownSpecsAreRefused) {
    const Record record = sample();
    for (const std::string_view spec : {"{:yaml}", "{:jsonx}", "{:>10}"}) {
        EXPECT_THROW((void)std::vformat(spec, std::make_format_args(record)), std::format_error)
            << spec;
    }
}
