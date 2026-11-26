namespace Dojo;

/// <summary>
/// A tiny text editor with undo. Every edit copies the whole text first so that undo can put it
/// back, the history is a list of strings kept in step by hand, and there is no redo. A new kind
/// of edit means another method that remembers to do all three.
/// </summary>
public class TextEditor
{
    private string text = "";
    private readonly Stack<string> snapshots = new();
    private readonly List<string> history = [];

    public void Insert(int at, string fragment)
    {
        if (at < 0 || at > text.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(at), $"position {at}");
        }
        snapshots.Push(text);
        text = text.Insert(at, fragment);
        history.Add($"insert {fragment.Length}");
    }

    public void Delete(int at, int length)
    {
        if (at < 0 || length < 0 || at + length > text.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(at), $"range {at}+{length}");
        }
        snapshots.Push(text);
        text = text.Remove(at, length);
        history.Add($"delete {length}");
    }

    public void ReplaceAll(string target, string replacement)
    {
        snapshots.Push(text);
        text = text.Replace(target, replacement);
        history.Add($"replace {target}->{replacement}");
    }

    public void Undo()
    {
        if (snapshots.Count == 0)
        {
            throw new InvalidOperationException("nothing to undo");
        }
        text = snapshots.Pop();
        history.RemoveAt(history.Count - 1);
    }

    public string Text => text;

    public IReadOnlyList<string> History => [.. history];
}
