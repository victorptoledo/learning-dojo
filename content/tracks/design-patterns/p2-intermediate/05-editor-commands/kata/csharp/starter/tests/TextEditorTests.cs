using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests: they pin today's behaviour of TextEditor, so they pass before and
/// after the refactoring. Keep them green while you move the code.
/// </summary>
public class TextEditorTests
{
    [Fact]
    public void Edits_change_the_text_and_the_history()
    {
        var editor = new TextEditor();
        editor.Insert(0, "hello world");
        editor.Delete(5, 6);
        editor.Insert(5, ", dojo");
        editor.ReplaceAll("o", "0");
        Assert.Equal("hell0, d0j0", editor.Text);
        Assert.Equal(["insert 11", "delete 6", "insert 6", "replace o->0"], editor.History);
    }

    [Fact]
    public void Undo_goes_back_one_edit_at_a_time()
    {
        var editor = new TextEditor();
        editor.Insert(0, "abc");
        editor.Delete(0, 1);
        editor.Undo();
        Assert.Equal("abc", editor.Text);
        editor.Undo();
        Assert.Equal("", editor.Text);
        Assert.Throws<InvalidOperationException>(editor.Undo);
    }

    [Fact]
    public void Edits_out_of_range_are_refused_and_not_recorded()
    {
        var editor = new TextEditor();
        editor.Insert(0, "abc");
        Assert.Throws<ArgumentOutOfRangeException>(() => editor.Insert(4, "x"));
        Assert.Throws<ArgumentOutOfRangeException>(() => editor.Delete(2, 5));
        Assert.Equal(["insert 3"], editor.History);
    }
}
