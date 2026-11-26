using System.Reflection;
using System.Text.RegularExpressions;
using Xunit;
using static Dojo.Tests.GradingSupport;

namespace Dojo.Tests;

public class EditorGradingTests
{
    /// <summary>A command the grader invents: your Editor must run it without knowing it.</summary>
    private sealed class Shout : ICommand
    {
        private string before = "";

        public void Execute(Document document)
        {
            before = document.Text;
            document.ReplaceWith(before.ToUpperInvariant());
        }

        public void Undo(Document document) => document.ReplaceWith(before);

        public string Describe() => "shout";
    }

    [Fact]
    public void The_old_api_still_works_and_gains_redo()
    {
        var editor = new TextEditor();
        editor.Insert(0, "one two");
        editor.ReplaceAll("o", "*");
        editor.Undo();
        Assert.Equal("one two", editor.Text);
        editor.Redo();
        Assert.Equal("*ne tw*", editor.Text);
        Assert.Equal(["insert 7", "replace o->*"], editor.History);
        Assert.Throws<InvalidOperationException>(editor.Redo);
    }

    [Fact]
    public void Undo_and_redo_walk_the_history_both_ways()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "abcdef"));
        editor.Run(new Delete(1, 2));
        editor.Run(new Insert(0, ">"));
        Assert.Equal(">adef", editor.Text);
        editor.Undo();
        editor.Undo();
        Assert.Equal("abcdef", editor.Text);
        Assert.Equal(["insert 6"], editor.History);
        editor.Redo();
        Assert.Equal("adef", editor.Text);
        editor.Redo();
        Assert.Equal(">adef", editor.Text);
        Assert.Equal("nothing to redo", Assert.Throws<InvalidOperationException>(editor.Redo).Message);
    }

    [Fact]
    public void A_new_command_clears_the_redo_stack()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "abc"));
        editor.Undo();
        editor.Run(new Insert(0, "xyz"));
        Assert.Throws<InvalidOperationException>(editor.Redo);
        Assert.Equal("xyz", editor.Text);
        editor.Undo();
        Assert.Equal("", editor.Text);
        Assert.Equal("nothing to undo", Assert.Throws<InvalidOperationException>(editor.Undo).Message);
    }

    [Fact]
    public void Delete_puts_back_exactly_what_it_removed()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "keep THIS keep"));
        editor.Run(new Delete(5, 5));
        Assert.Equal("keep keep", editor.Text);
        editor.Undo();
        Assert.Equal("keep THIS keep", editor.Text);
    }

    [Fact]
    public void A_command_that_fails_is_not_recorded()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "abc"));
        Assert.Throws<ArgumentOutOfRangeException>(() => editor.Run(new Delete(1, 9)));
        Assert.Throws<ArgumentOutOfRangeException>(() => editor.Run(new Insert(-1, "x")));
        Assert.Equal("abc", editor.Text);
        Assert.Equal(["insert 3"], editor.History);
    }

    [Fact]
    public void The_editor_runs_commands_it_has_never_heard_of()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "quiet"));
        editor.Run(new Shout());
        Assert.Equal("QUIET", editor.Text);
        Assert.Equal(["insert 5", "shout"], editor.History);
        editor.Undo();
        Assert.Equal("quiet", editor.Text);
    }

    [Fact]
    public void A_macro_runs_and_undoes_as_one_step()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "draft"));
        editor.Run(new Macro("headline", [new Insert(0, "# "), new Shout(), new Insert(7, "!")]));
        Assert.Equal("# DRAFT!", editor.Text);
        Assert.Equal(["insert 5", "headline"], editor.History);
        editor.Undo();
        Assert.Equal("draft", editor.Text);
        editor.Redo();
        Assert.Equal("# DRAFT!", editor.Text);
    }

    [Fact]
    public void A_macro_that_fails_halfway_leaves_no_trace()
    {
        var editor = new Editor();
        editor.Run(new Insert(0, "abc"));
        var broken = new Macro("broken", [new Insert(0, "x"), new Shout(), new Delete(10, 1)]);
        Assert.Throws<ArgumentOutOfRangeException>(() => editor.Run(broken));
        Assert.Equal("abc", editor.Text);
        Assert.Equal(["insert 3"], editor.History);
    }

    [Fact]
    public void Structure_commands_undo_themselves_and_the_editor_keeps_no_copies_of_the_text()
    {
        Assert.True(typeof(ICommand).IsInterface, "ICommand must be an interface");
        foreach (var type in new[] { typeof(Insert), typeof(Delete), typeof(ReplaceAll), typeof(Macro) })
        {
            Assert.True(typeof(ICommand).IsAssignableFrom(type), $"{type.Name} must implement ICommand");
        }
        var fields = typeof(Editor).GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
        foreach (var field in fields)
        {
            Assert.False(
                field.FieldType == typeof(string) || field.FieldType.GenericTypeArguments.Contains(typeof(string)),
                $"Editor must not keep text snapshots; found field {field.Name}");
        }
        var editor = TypeBody(Code("Editor.cs"), "Editor");
        foreach (var forbidden in new[] { @"\bis\s+[A-Z]", @"\bswitch\b", @"ToString\(\)" })
        {
            Assert.False(Regex.IsMatch(editor, forbidden), $"Editor should only run, undo and redo commands; found {forbidden}");
        }
        Assert.DoesNotContain("snapshot", Code("TextEditor.cs"), StringComparison.OrdinalIgnoreCase);
    }
}
