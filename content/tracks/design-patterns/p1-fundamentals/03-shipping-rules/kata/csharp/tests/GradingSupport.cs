using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using Xunit;

namespace Dojo.Tests;

/// <summary>Structure checks for the grading tests: reflection plus a light reading of the sources.</summary>
internal static class GradingSupport
{
    /// <summary>The kata folder: set by the dojo's check, or found from the test binary for a local run.</summary>
    private static string KataDir()
    {
        var fromCheck = Environment.GetEnvironmentVariable("DOJO_KATA_DIR");
        if (!string.IsNullOrEmpty(fromCheck))
        {
            return fromCheck;
        }
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            if (File.Exists(Path.Combine(dir.FullName, "Dojo.csproj")))
            {
                return dir.FullName;
            }
        }
        return Directory.GetCurrentDirectory();
    }

    /// <summary>A source file of the kata as written, e.g. "DailyReport.cs".</summary>
    public static string RawSource(string file)
    {
        var path = Path.Combine(KataDir(), file);
        Assert.True(File.Exists(path), $"cannot read {file}: keep each type where README.md says");
        return File.ReadAllText(path);
    }

    /// <summary>A source file with comments blanked and the text of string literals removed.</summary>
    public static string Code(string file) => Strip(RawSource(file));

    /// <summary>The learner's .cs files outside tests/, relative to the kata folder.</summary>
    public static IReadOnlyList<string> SourceFiles()
    {
        var root = KataDir();
        return [.. Directory.EnumerateFiles(root, "*.cs", SearchOption.AllDirectories)
            .Select(path => Path.GetRelativePath(root, path).Replace('\\', '/'))
            .Where(path => !path.StartsWith("tests/") && !path.StartsWith("obj/") && !path.StartsWith("bin/"))
            .Order(StringComparer.Ordinal)];
    }

    /// <summary>The part of <paramref name="code"/> from the declaration of type <paramref name="name"/> to its closing brace.</summary>
    public static string TypeBody(string code, string name)
    {
        var match = Regex.Match(code, $@"\b(class|record|struct|interface)\s+{name}\b");
        Assert.True(match.Success, $"expected a type named {name}");
        var open = code.IndexOf('{', match.Index);
        var depth = 0;
        for (var i = open; i >= 0 && i < code.Length; i++)
        {
            if (code[i] == '{') depth++;
            if (code[i] == '}' && --depth == 0) return code[match.Index..(i + 1)];
        }
        return code[match.Index..];
    }

    /// <summary>How many times <paramref name="pattern"/> matches.</summary>
    public static int Count(string text, string pattern) => Regex.Matches(text, pattern).Count;

    /// <summary>The types of the instance fields a type declares (primary constructor captures included).</summary>
    public static IReadOnlyList<Type> InstanceFieldTypes(Type type) =>
        [.. type.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
            .Select(field => field.FieldType)];

    /// <summary>True for a record class (the compiler gives it a clone method).</summary>
    public static bool IsRecord(Type type) => type.GetMethod("<Clone>$") is not null;

    private static string Strip(string source)
    {
        var output = new StringBuilder(source.Length);
        var i = 0;
        while (i < source.Length)
        {
            var c = source[i];
            var next = i + 1 < source.Length ? source[i + 1] : '\0';
            if (c == '/' && next == '/')
            {
                while (i < source.Length && source[i] != '\n') i++;
            }
            else if (c == '/' && next == '*')
            {
                var end = source.IndexOf("*/", i + 2, StringComparison.Ordinal);
                var stop = end < 0 ? source.Length : end + 2;
                output.Append(Regex.Replace(source[i..stop], "[^\n]", " "));
                i = stop;
            }
            else if (source.AsSpan(i).StartsWith("\"\"\""))
            {
                var end = source.IndexOf("\"\"\"", i + 3, StringComparison.Ordinal);
                output.Append("\"\"");
                i = end < 0 ? source.Length : end + 3;
            }
            else if (c == '"' || c == '\'')
            {
                var verbatim = i > 0 && source[i - 1] == '@';
                var j = i + 1;
                while (j < source.Length && source[j] != c)
                {
                    if (source[j] == '\\' && !verbatim) j++;
                    j++;
                }
                output.Append(c).Append(c);
                i = j + 1;
            }
            else
            {
                output.Append(c);
                i++;
            }
        }
        return output.ToString();
    }
}
