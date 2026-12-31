using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using Xunit;

namespace Dojo.Tests;

public class DecisionRecordGradingTest
{
    private static readonly string[] Sections = ["Status", "Context", "Decision", "Consequences"];

    private static string Adrs([CallerFilePath] string thisFile = "") =>
        Path.Combine(Path.GetDirectoryName(Path.GetDirectoryName(thisFile))!, "docs", "adr");

    [Fact]
    public void TheMigrationIsRecordedAsADecision()
    {
        var record = Directory.GetFiles(Adrs())
            .Where(file => Regex.IsMatch(Path.GetFileName(file), @"^\d{4}-[a-z0-9-]+\.md$"))
            .Order(StringComparer.Ordinal)
            .FirstOrDefault();
        Assert.True(record is not null, "add a record such as docs/adr/0001-strangle-the-pricing-engine.md");
        var text = File.ReadAllText(record).ReplaceLineEndings("\n");
        Assert.True(Regex.IsMatch(text, @"^# \S", RegexOptions.Multiline), "the record needs a title line: '# ...'");
        var sections = Regex.Split(text, "^## +", RegexOptions.Multiline)
            .Skip(1)
            .Select(part => part.Split('\n', 2))
            .Select(part => (Title: part[0].Trim(), Body: part[^1].Trim()))
            .Where(section => Sections.Contains(section.Title))
            .ToList();
        Assert.Equal(Sections, sections.Select(section => section.Title));
        Assert.Matches("^(Accepted|Proposed)", sections[0].Body);
        foreach (var (title, body) in sections.Skip(1))
        {
            var words = body.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries).Length;
            Assert.True(words >= 15, $"the section {title} says too little ({words} words)");
        }

        Assert.True(
            Regex.IsMatch(text, "shadow|parallel run", RegexOptions.IgnoreCase),
            "say how the new pricing is checked against the old one");
    }
}
