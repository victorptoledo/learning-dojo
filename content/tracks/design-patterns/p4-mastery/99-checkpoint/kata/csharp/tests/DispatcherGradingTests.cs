using System.Collections;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class DispatcherGradingTests
{
    private readonly Dispatcher dispatcher = new();

    private static string Repeat(char c, int times) => new(c, times);

    // ---- behaviour ------------------------------------------------------------------

    [Fact]
    public void Email_is_sent_at_any_hour_and_costs_nothing()
    {
        foreach (var hour in new[] { 0, 6, 7, 21, 22, 23 })
        {
            Assert.True(dispatcher.Send("email", "ana", $"hello {hour}", hour), $"hour {hour}");
        }
        Assert.Equal(6, dispatcher.Sent().Count);
        Assert.Equal("EMAIL ana: hello 0", dispatcher.Sent()[0]);
        Assert.Equal(0, dispatcher.CostCents());
        Assert.Empty(dispatcher.Held());
    }

    [Fact]
    public void Sms_is_cut_at_160_characters_and_costs_five_cents()
    {
        var exact = Repeat('a', 160);
        Assert.True(dispatcher.Send("sms", "bo", exact, 12));
        Assert.True(dispatcher.Send("sms", "bo", Repeat('b', 161), 12));
        Assert.Equal("SMS bo: " + exact, dispatcher.Sent()[0]);
        Assert.Equal("SMS bo: " + Repeat('b', 157) + "...", dispatcher.Sent()[1]);
        Assert.Equal(10, dispatcher.CostCents());
    }

    [Fact]
    public void Push_keeps_the_first_40_characters_and_costs_one_cent()
    {
        Assert.True(dispatcher.Send("push", "cy", Repeat('p', 45), 9));
        Assert.True(dispatcher.Send("push", "cy", "short", 9));
        Assert.Equal(["PUSH cy: " + Repeat('p', 40), "PUSH cy: short"], dispatcher.Sent());
        Assert.Equal(2, dispatcher.CostCents());
    }

    [Fact]
    public void Quiet_hours_run_from_22_to_7()
    {
        Assert.True(dispatcher.Send("sms", "d", "at 21", 21));
        Assert.False(dispatcher.Send("sms", "d", "at 22", 22));
        Assert.False(dispatcher.Send("push", "d", "at 0", 0));
        Assert.False(dispatcher.Send("push", "d", "at 6", 6));
        Assert.True(dispatcher.Send("push", "d", "at 7", 7));
        Assert.Equal(["SMS d: at 21", "PUSH d: at 7"], dispatcher.Sent());
        Assert.Equal(["SMS d: at 22", "PUSH d: at 0", "PUSH d: at 6"], dispatcher.Held());
        Assert.Equal(6, dispatcher.CostCents());
    }

    [Fact]
    public void Held_messages_go_out_in_order_once_quiet_hours_end()
    {
        dispatcher.Send("push", "e", "first", 23);
        dispatcher.Send("sms", "e", "second", 23);
        dispatcher.Send("email", "e", "third", 23);
        Assert.Equal(0, dispatcher.ReleaseHeld(23));
        Assert.Equal(0, dispatcher.ReleaseHeld(6));
        Assert.Equal(["PUSH e: first", "SMS e: second"], dispatcher.Held());
        Assert.Equal(2, dispatcher.ReleaseHeld(7));
        Assert.Equal(["EMAIL e: third", "PUSH e: first", "SMS e: second"], dispatcher.Sent());
        Assert.Empty(dispatcher.Held());
        Assert.Equal(6, dispatcher.CostCents());
        Assert.Equal(0, dispatcher.ReleaseHeld(12));
    }

    [Fact]
    public void Bad_input_is_refused_with_its_message()
    {
        Assert.Equal("unknown channel: fax", Assert.Throws<ArgumentException>(() => dispatcher.Send("fax", "f", "hi", 10)).Message);
        Assert.Equal("unknown channel: SMS", Assert.Throws<ArgumentException>(() => dispatcher.Send("SMS", "f", "hi", 10)).Message);
        Assert.Equal("text is required", Assert.Throws<ArgumentException>(() => dispatcher.Send("sms", "f", "   ", 10)).Message);
        Assert.Throws<ArgumentException>(() => dispatcher.Send("email", "f", null, 10));
        Assert.Equal("hour must be 0-23", Assert.Throws<ArgumentException>(() => dispatcher.Send("email", "f", "hi", 24)).Message);
        Assert.Throws<ArgumentException>(() => dispatcher.Send("email", "f", "hi", -1));
        Assert.Throws<ArgumentException>(() => dispatcher.ReleaseHeld(24));
        Assert.Empty(dispatcher.Sent());
    }

    [Fact]
    public void The_lists_handed_out_are_copies()
    {
        dispatcher.Send("email", "g", "one", 10);
        dispatcher.Send("sms", "g", "two", 23);
        if (dispatcher.Sent() is IList<string> { IsReadOnly: false } sent) sent.Clear();
        if (dispatcher.Held() is IList<string> { IsReadOnly: false } held) held.Clear();
        Assert.Equal(["EMAIL g: one"], dispatcher.Sent());
        Assert.Equal(["SMS g: two"], dispatcher.Held());
    }

    [Fact]
    public void Each_channel_owns_its_rules()
    {
        var email = Channel.Parse("email");
        var sms = Channel.Parse("sms");
        var push = Channel.Parse("push");
        Assert.Equal([0L, 5L, 1L], new[] { email.CostCents(), sms.CostCents(), push.CostCents() });
        Assert.Equal([false, true, true], new[] { email.WaitsForQuietHours(), sms.WaitsForQuietHours(), push.WaitsForQuietHours() });
        Assert.Equal("EMAIL h: hi", email.Format("h", "hi"));
        Assert.Equal("PUSH h: " + Repeat('x', 40), push.Format("h", Repeat('x', 41)));
        Assert.Equal("unknown channel: pigeon", Assert.Throws<ArgumentException>(() => Channel.Parse("pigeon")).Message);
    }

    // ---- structure ------------------------------------------------------------------

    private static IEnumerable<Type> KataTypes() =>
        typeof(Dispatcher).Assembly.GetTypes()
            .Where(type => type.Namespace == "Dojo" && type.GetCustomAttribute<CompilerGeneratedAttribute>() is null);

    [Fact]
    public void Structure_channel_is_a_closed_hierarchy_of_three_records()
    {
        var channel = typeof(Channel);
        Assert.True(channel.IsAbstract && IsRecord(channel), "Channel should be an abstract record");
        var open = channel.GetConstructors(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
            .Where(ctor => !ctor.IsPrivate)
            .Where(ctor => ctor.GetParameters() is not [{ ParameterType: var only }] || only != channel);
        Assert.True(!open.Any(), "only private constructors (besides the record copy constructor), so nobody else can derive");
        var channels = KataTypes().Where(type => type != channel && channel.IsAssignableFrom(type)).ToList();
        Assert.Equal(3, channels.Count);
        Assert.All(channels, type => Assert.True(type.IsSealed && IsRecord(type), $"{type.Name} should be a sealed record"));
    }

    [Fact]
    public void Structure_the_needless_indirection_is_gone()
    {
        foreach (var type in KataTypes())
        {
            foreach (var suffix in new[] { "Factory", "Provider", "Strategy" })
            {
                Assert.False(type.Name.EndsWith(suffix), $"remove {type.FullName}: one closed hierarchy replaces the chain");
            }
            foreach (var field in type.GetFields(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
            {
                Assert.True(field.IsInitOnly || field.IsLiteral || field.GetCustomAttribute<CompilerGeneratedAttribute>() is not null,
                    $"{type.FullName}.{field.Name} is global mutable state");
            }
        }
        foreach (var file in SourceFiles())
        {
            Assert.False(Code(file).Contains("GetInstance"), $"{file} still has a singleton");
        }
    }

    [Fact]
    public void Structure_each_channel_name_is_written_once()
    {
        var all = string.Join('\n', SourceFiles().Select(RawSource));
        foreach (var channel in new[] { "email", "sms", "push" })
        {
            Assert.True(Count(all, $"\"{channel}\"") <= 1, $"the literal \"{channel}\" should appear at most once (in Channel.Parse)");
        }
    }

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
    public void Structure_methods_are_short_and_the_dispatcher_is_small()
    {
        foreach (var file in SourceFiles())
        {
            var longest = BodyLengths(Code(file)).DefaultIfEmpty(0).Max();
            Assert.True(longest <= 15, $"{file} has a method of {longest} lines; keep each under 16");
        }
        var code = Code("Dispatcher.cs");
        var lines = CodeLines(code);
        Assert.True(lines <= 60, $"Dispatcher.cs has {lines} lines; keep it to 60 (brace-only lines do not count)");
        Assert.False(Regex.IsMatch(code, @"\bswitch\b"), "Dispatcher should not switch on the channel");
        Assert.False(Regex.IsMatch(code, @"[!=]=\s*""|""\s*[!=]=|\.Equals\(""|\bis\s+"""), "Dispatcher should not compare channel names");
        var lists = InstanceFieldTypes(typeof(Dispatcher)).Count(type => typeof(IList).IsAssignableFrom(type));
        Assert.True(lists <= 2, "no parallel lists: keep each held message with its channel");
    }
}
