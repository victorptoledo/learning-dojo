using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class LegacyGradingTests
{
    private static readonly DateOnly Day = new(2026, 2, 2);

    private static DateOnly Days(int n) => Day.AddDays(n);

    private static LibraryService Library()
    {
        var library = new LibraryService();
        for (var i = 1; i <= 12; i++)
        {
            library.AddBook($"b{i}", $"Book {i}");
        }
        library.AddMember("sam", "student");
        library.AddMember("pat", "staff");
        library.AddMember("gus", "guest");
        return library;
    }

    private static void AssertMessage<T>(string message, Action action) where T : Exception =>
        Assert.Equal(message, Assert.Throws<T>(action).Message);

    [Fact]
    public void Registration_is_validated_as_before()
    {
        var library = Library();
        AssertMessage<ArgumentException>("book exists: b1", () => library.AddBook("b1", "Again"));
        AssertMessage<ArgumentException>("isbn is required", () => library.AddBook(" ", "X"));
        AssertMessage<ArgumentException>("title is required", () => library.AddBook("b99", null));
        AssertMessage<ArgumentException>("unknown member type: alien", () => library.AddMember("al", "alien"));
        AssertMessage<ArgumentException>("member exists: sam", () => library.AddMember("sam", "guest"));
        AssertMessage<ArgumentException>("member id is required", () => library.AddMember("", "guest"));
    }

    [Fact]
    public void Loan_limits_and_periods_per_type()
    {
        var library = Library();
        for (var i = 1; i <= 3; i++)
        {
            library.Borrow("sam", $"b{i}", Day);
        }
        AssertMessage<InvalidOperationException>("loan limit reached: sam", () => library.Borrow("sam", "b4", Day));
        library.Borrow("gus", "b4", Day);
        AssertMessage<InvalidOperationException>("loan limit reached: gus", () => library.Borrow("gus", "b5", Day));
        for (var i = 5; i <= 12; i++)
        {
            Assert.Equal(Days(28), library.Borrow("pat", $"b{i}", Day));
        }
        AssertMessage<InvalidOperationException>("already on loan: b1", () => library.Borrow("pat", "b1", Day));
        AssertMessage<ArgumentException>("unknown member: zed", () => library.Borrow("zed", "b1", Day));
        AssertMessage<ArgumentException>("unknown book: b77", () => library.Borrow("pat", "b77", Day));
    }

    [Fact]
    public void Fees_by_type_with_the_student_cap()
    {
        var library = Library();
        library.Borrow("sam", "b1", Day);
        Assert.Equal(500, library.GiveBack("sam", "b1", Days(14 + 80)));
        library.Borrow("pat", "b2", Day);
        Assert.Equal(0, library.GiveBack("pat", "b2", Days(300)));
        library.Borrow("gus", "b3", Day);
        Assert.Equal(0, library.GiveBack("gus", "b3", Days(7)));
        library.Borrow("gus", "b3", Day);
        Assert.Equal(1000, library.GiveBack("gus", "b3", Days(27)));
        Assert.Equal(1000, library.Fines("gus"));
        Assert.Equal("gus: \"Book 3\" was 20 days late, fee 10.00", library.Outbox()[^1]);
        AssertMessage<InvalidOperationException>("gus has not borrowed b3", () => library.GiveBack("gus", "b3", Day));
    }

    [Fact]
    public void Unpaid_fines_block_borrowing_until_paid()
    {
        var library = Library();
        library.Borrow("gus", "b1", Day);
        library.GiveBack("gus", "b1", Days(18));
        Assert.Equal(550, library.Fines("gus"));
        AssertMessage<InvalidOperationException>("unpaid fines: gus", () => library.Borrow("gus", "b2", Day));
        AssertMessage<ArgumentException>("payment exceeds fines: 550", () => library.PayFine("gus", 600));
        AssertMessage<ArgumentException>("payment must be positive", () => library.PayFine("gus", 0));
        library.PayFine("gus", 50);
        Assert.Equal(500, library.Fines("gus"));
        Assert.Equal(Days(7), library.Borrow("gus", "b2", Day));
        AssertMessage<ArgumentException>("unknown member: nobody", () => library.Fines("nobody"));
    }

    [Fact]
    public void The_overdue_report_is_sorted_by_member_then_isbn()
    {
        var library = Library();
        library.Borrow("pat", "b9", Day);
        library.Borrow("sam", "b2", Day);
        library.Borrow("sam", "b1", Day);
        library.Borrow("gus", "b5", Day);
        Assert.Equal("Overdue on 2026-03-04:\n- gus Book 5 (23 days)\n- pat Book 9 (2 days)\n- sam Book 1 (16 days)\n- sam Book 2 (16 days)",
            library.OverdueReport(Days(30)));
        Assert.Equal("Nothing overdue", library.OverdueReport(Days(7)));
    }

    [Fact]
    public void Member_types_are_a_type_not_strings()
    {
        Assert.Equal(["Student", "Staff", "Guest"], MemberType.Values.Select(type => type.Name));
        Assert.Same(MemberType.Staff, MemberType.Parse("staff"));
        Assert.Equal(3, MemberType.Student.MaxLoans);
        Assert.Equal(28, MemberType.Staff.LoanDays);
        Assert.Equal(500, MemberType.Student.LateFeeCents(51));
        Assert.Equal(350, MemberType.Guest.LateFeeCents(7));
        Assert.Throws<ArgumentException>(() => MemberType.Parse("Student "));
    }

    // ---- structure ------------------------------------------------------------------

    /// <summary>Line counts of method, constructor and lambda bodies; lines holding only a brace do not count.</summary>
    private static List<int> BodyLengths(string code)
    {
        List<int> lengths = [];
        var opener = new Regex(@"\)\s*\{|=>\s*\{");
        var from = 0;
        for (var match = opener.Match(code, from); match.Success; match = opener.Match(code, from))
        {
            var before = code[Math.Max(0, match.Index - 200)..(match.Index + 1)];
            if (Regex.IsMatch(before, @"\b(if|for|foreach|while|switch|catch|using|lock|fixed)\s*\([^;{}]*\)$"))
            {
                from = match.Index + match.Length;
                continue;
            }
            var open = match.Index + match.Length - 1;
            var depth = 0;
            var close = open;
            for (; close < code.Length; close++)
            {
                if (code[close] == '{') depth++;
                if (code[close] == '}' && --depth == 0) break;
            }
            lengths.Add(CodeLines(code[(open + 1)..Math.Min(close, code.Length)]));
            from = Math.Min(close + 1, code.Length);
        }
        return lengths;
    }

    private static int CodeLines(string text) =>
        text.Split('\n').Count(line => line.Trim() is not ("" or "{" or "}" or "};" or "});"));

    [Fact]
    public void Structure_the_member_type_is_spelled_once()
    {
        var mentions = SourceFiles().Sum(file => Count(RawSource(file), "\"student\""));
        Assert.True(mentions <= 1, $"the text \"student\" should appear at most once (when parsing); found {mentions}");
    }

    [Fact]
    public void Structure_no_long_methods_and_no_primitive_obsession()
    {
        foreach (var file in SourceFiles())
        {
            var code = Code(file);
            var longest = BodyLengths(code).DefaultIfEmpty(0).Max();
            Assert.True(longest <= 15, $"{file} has a method of {longest} lines; keep each under 16");
            Assert.False(code.Contains("object[]") || code.Contains("string[]"), $"{file}: replace arrays used as records with real types");
            Assert.False(Regex.IsMatch(code, @"\((string|object|DateOnly|long|int)\)\s*[\w(]"), $"{file}: no casts");
        }
        var service = Code("LibraryService.cs");
        var lines = CodeLines(service);
        Assert.True(lines <= 110, $"LibraryService still has {lines} lines; move rules out of it (at most 110)");
        Assert.False(Regex.IsMatch(service, @"[!=]=\s*""|""\s*[!=]=|\.Equals\(""|\bis\s+"""), "LibraryService should not compare strings to literals");
        Assert.False(Regex.IsMatch(RawSource("LibraryService.cs"), @":D2|String\.Format|string\.Format"), "LibraryService should not format money itself");
    }
}
