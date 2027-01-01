using Xunit;

namespace Dojo.Tests;

public class LogIndexGradingTests
{
    private const double Seconds = 6;

    private static string Letters(Random random, int length) =>
        string.Concat(Enumerable.Range(0, length).Select(_ => random.Next(2) == 0 ? 'a' : 'b'));

    private static long SlowCount(string text, string pattern) =>
        Enumerable.Range(0, text.Length).Count(i => text[i..].StartsWith(pattern, StringComparison.Ordinal));

    [Fact]
    public void Every_answer_matches_a_slow_model()
    {
        var random = new Random(1);
        for (var round = 0; round < 150; round++)
        {
            var log = new LogIndex();
            var model = new List<string>();
            var patterns = new List<string>();
            for (var step = 0; step < 60; step++)
            {
                var action = random.Next(10);
                if (action == 0 || patterns.Count == 0)
                {
                    patterns.Add(Letters(random, random.Next(1, 4)));
                    log.Watch(patterns[^1]);
                }
                else if (action < 5 || model.Count == 0)
                {
                    model.Add(Letters(random, random.Next(12)));
                    Assert.Equal(model.Count - 1, log.Append(model[^1]));
                }
                else if (action < 7)
                {
                    var at = random.Next(model.Count);
                    model[at] = log[at] = Letters(random, random.Next(12));
                }
                Assert.Equal(model.Count, log.Lines);
                var pattern = patterns[random.Next(patterns.Count)];
                var from = random.Next(model.Count + 1);
                var to = random.Next(from, model.Count + 1);
                var slow = model.Select(line => SlowCount(line, pattern)).ToList();
                var context = $"\"{pattern}\" in [{from}, {to}) of {string.Join(",", model)}";
                Assert.Equal((context, slow[from..to].Sum()), (context, log.Count(pattern, from, to)));
                var first = slow.FindIndex(from, count => count > 0);
                Assert.Equal((context, first), (context, log.FirstLineWith(pattern, from)));
                if (from < to)
                {
                    var busiest = slow.IndexOf(slow[from..to].Max(), from);
                    Assert.Equal((context, busiest), (context, log.BusiestLine(pattern, from, to)));
                }
                if (model.Count > 0)
                {
                    var at = random.Next(model.Count);
                    Assert.Equal(model[at], log[at]);
                }
            }
        }
    }

    [Fact]
    public void A_pattern_watched_late_counts_the_lines_already_there()
    {
        var log = new LogIndex();
        for (var i = 0; i < 100; i++)
        {
            log.Append(i % 7 == 0 ? "xyxyx" : "zzz");
        }
        log.Watch("xyx");
        Assert.Equal(15 * 2, log.Count("xyx", 0, 100));
        Assert.Equal(0, log.FirstLineWith("xyx", 0));
        Assert.Equal(7, log.FirstLineWith("xyx", 1));
        Assert.Equal(-1, log.FirstLineWith("xyx", 99));
        Assert.Equal(-1, log.FirstLineWith("xyx", 100));
        log.Watch("xyx"); // again: nothing changes
        Assert.Equal(30, log.Count("xyx", 0, 100));
        Assert.Equal(0, log.BusiestLine("xyx", 0, 100));
        Assert.Equal(14, log.BusiestLine("xyx", 8, 100));
        Assert.Equal(8, log.BusiestLine("xyx", 8, 14)); // all zero: the first line of the range
    }

    [Fact]
    public void Matches_overlap_but_never_cross_lines()
    {
        var log = new LogIndex();
        log.Watch("abab");
        log.Watch("ab");
        log.Append("ababab");
        log.Append("ab");
        log.Append("ab");
        Assert.Equal(2, log.Count("abab", 0, 3));
        Assert.Equal(5, log.Count("ab", 0, 3));
        log[0] = "";
        Assert.Equal(0, log.Count("abab", 0, 3));
        Assert.Equal(-1, log.FirstLineWith("abab", 0));
        Assert.Equal("", log[0]);
        Assert.ThrowsAny<ArgumentException>(() => log.Append("ab\nab"));
        Assert.ThrowsAny<ArgumentException>(() => log[1] = "x\ny");
        Assert.Equal(3, log.Lines);
        Assert.Equal("ab", log[1]);
    }

    [Fact]
    public void Bad_input_is_refused()
    {
        var log = new LogIndex();
        log.Watch("e");
        log.Append("e");
        log.Append("ee");
        Assert.ThrowsAny<ArgumentException>(() => log.Watch(""));
        Assert.ThrowsAny<ArgumentException>(() => log.Watch(null!));
        Assert.ThrowsAny<ArgumentException>(() => log.Append(null!));
        Assert.ThrowsAny<ArgumentException>(() => log[0] = null!);
        Assert.ThrowsAny<ArgumentException>(() => log.Count("f", 0, 1));
        Assert.ThrowsAny<ArgumentException>(() => log.FirstLineWith(null!, 0));
        Assert.ThrowsAny<ArgumentException>(() => log.BusiestLine("f", 0, 1));
        Assert.ThrowsAny<ArgumentException>(() => log.BusiestLine("e", 1, 1));
        Assert.Throws<ArgumentOutOfRangeException>(() => log.Count("e", 0, 3));
        Assert.Throws<ArgumentOutOfRangeException>(() => log.Count("e", 2, 1));
        Assert.Throws<ArgumentOutOfRangeException>(() => log.Count("e", -1, 1));
        Assert.Throws<ArgumentOutOfRangeException>(() => log.FirstLineWith("e", 3));
        Assert.Throws<ArgumentOutOfRangeException>(() => log.BusiestLine("e", 0, 3));
        Assert.Throws<ArgumentOutOfRangeException>(() => log[2] = "e");
        Assert.Throws<ArgumentOutOfRangeException>(() => log[2]);
        Assert.Equal(3, log.Count("e", 0, 2));
        Assert.Equal(0, log.Count("e", 1, 1));
    }

    // ---- scale ----

    [Fact]
    public void Range_questions_over_a_large_log()
    {
        const int Size = 200_000;
        var random = new Random(2);
        string[] words = ["ERROR", "WARN", "INFO", "timeout", "user=42", "user=7", "ok", "ab", "ba"];
        string[] lines = [.. Enumerable.Range(0, Size).Select(_ => string.Join(' ', random.GetItems(words, 6)))];
        var log = new LogIndex();
        Limit.Within(Seconds, () =>
        {
            Array.ForEach(["ERROR", "WARN", "timeout", "user=42", "ab"], log.Watch);
            Array.ForEach(lines, line => log.Append(line));
        });
        Limit.Within(Seconds, () =>
        {
            var total = 0L;
            for (var q = 0; q < 300_000; q++)
            {
                var (from, to) = (random.Next(Size / 4), Size - random.Next(Size / 4));
                total += log.Count("ERROR", from, to);
                if (q % 3 == 0)
                {
                    log[random.Next(Size)] = "ERROR ab ERROR";
                }
                total += log.BusiestLine("timeout", from, to);
            }
            Assert.True(total > 0);
        });
    }

    [Fact]
    public void Rare_matches_are_found_without_a_scan()
    {
        const int Size = 300_000;
        var random = new Random(3);
        var log = new LogIndex();
        log.Watch("PANIC");
        Limit.Within(Seconds, () =>
        {
            for (var i = 0; i < Size; i++)
            {
                log.Append($"INFO all good {i}");
            }
            log[Size - 1] = "PANIC at the end";
            for (var q = 0; q < 200_000; q++)
            {
                Assert.Equal(Size - 1, log.FirstLineWith("PANIC", random.Next(Size)));
            }
            log[Size - 1] = "calm again";
            Assert.Equal(-1, log.FirstLineWith("PANIC", 0));
        });
    }

    [Fact]
    public void Repetitive_lines_are_counted_with_kmp()
    {
        var log = new LogIndex();
        var many = new string('a', 1_000_000);
        Limit.Within(Seconds, () =>
        {
            log.Watch(many);
            log.Watch(many + "b");
            log.Append(new string('a', 4_000_000));
            Assert.Equal(3_000_001, log.Count(many, 0, 1));
            Assert.Equal(0, log.Count(many + "b", 0, 1));
        });
    }

    [Fact]
    public void Many_appends_keep_append_cheap()
    {
        var log = new LogIndex();
        log.Watch("x");
        log.Watch("yy");
        Limit.Within(Seconds, () =>
        {
            for (var i = 0; i < 1_000_000; i++)
            {
                log.Append(i % 1_000 == 0 ? "xyyx" : "z");
            }
            Assert.Equal(2_000, log.Count("x", 0, 1_000_000));
            Assert.Equal(1_000, log.Count("yy", 0, 1_000_000));
            Assert.Equal(999_000, log.FirstLineWith("x", 998_001));
        });
    }
}
