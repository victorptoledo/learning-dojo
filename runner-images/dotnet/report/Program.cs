// Turns the xUnit v3 XML report into the output of `cargo test`, the format the dojo reads:
// one "test NAME ... ok|FAILED" line per test and a "---- NAME stdout ----" block with the
// failure message. Exits with 1 when a test failed and 2 when none ran or the report is missing.
using System.Text.RegularExpressions;
using System.Xml.Linq;

if (args.Length == 0 || !File.Exists(args[0]))
{
    return 2;
}

var results = XDocument.Load(args[0])
    .Descendants("test")
    .Where(test => (string?)test.Attribute("result") != "Skip")
    .Select(test => (Name: NameOf(test), Failure: FailureOf(test)))
    .ToList();

Console.WriteLine();
Console.WriteLine($"running {results.Count} tests");
foreach (var (name, failure) in results)
{
    Console.WriteLine($"test {name} ... {(failure is null ? "ok" : "FAILED")}");
}
var failed = results.Where(result => result.Failure is not null).ToList();
if (failed.Count > 0)
{
    Console.WriteLine();
    Console.WriteLine("failures:");
    foreach (var (name, failure) in failed)
    {
        Console.WriteLine();
        Console.WriteLine($"---- {name} stdout ----");
        Console.WriteLine($"thread '{name}' panicked at {name}:");
        Console.WriteLine(failure);
        Console.WriteLine();
    }
    Console.WriteLine("failures:");
}
Console.WriteLine();
Console.WriteLine($"test result: {(failed.Count == 0 ? "ok" : "FAILED")}. {results.Count - failed.Count} passed; {failed.Count} failed");
return results.Count == 0 ? 2 : failed.Count == 0 ? 0 : 1;

// "Dojo.ReportGradingTests" + "Structure_totals_live_apart(x: 2)" -> "ReportGradingTests::Structure_totals_live_apart(x:2)".
static string NameOf(XElement test)
{
    var type = (string?)test.Attribute("type") ?? "";
    var simpleType = type[(type.LastIndexOf('.') + 1)..];
    var display = (string?)test.Attribute("name") ?? "";
    var method = (string?)test.Attribute("method") ?? display;
    var arguments = Regex.Match(display, @"\(.*\)$").Value;
    return Regex.Replace($"{simpleType}::{method}{arguments}", @"\s+", "");
}

// The failure message without the stack trace; a `todo` placeholder becomes "todo ...".
static string? FailureOf(XElement test)
{
    if ((string?)test.Attribute("result") != "Fail")
    {
        return null;
    }
    var failure = test.Element("failure");
    var message = failure?.Element("message")?.Value.Trim() ?? "";
    var todo = Regex.Match(message, @"NotImplementedException\s*:\s*(todo.*)", RegexOptions.Singleline);
    if (todo.Success)
    {
        return todo.Groups[1].Value.Trim();
    }
    if (message.Length == 0)
    {
        message = (string?)failure?.Attribute("exception-type") ?? "the test failed";
    }
    return message;
}
