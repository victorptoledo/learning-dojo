using System.Text;

namespace Dojo;

/// <summary>The receiver: the text the commands work on. It knows nothing about undo.</summary>
public sealed class Document
{
    private readonly StringBuilder text = new();

    public void Insert(int at, string fragment)
    {
        if (at < 0 || at > text.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(at), $"position {at}");
        }
        text.Insert(at, fragment);
    }

    /// <summary>Removes <paramref name="length"/> characters at <paramref name="at"/> and returns them.</summary>
    public string Delete(int at, int length)
    {
        if (at < 0 || length < 0 || at + length > text.Length)
        {
            throw new ArgumentOutOfRangeException(nameof(at), $"range {at}+{length}");
        }
        var removed = text.ToString(at, length);
        text.Remove(at, length);
        return removed;
    }

    public string Text => text.ToString();

    public void ReplaceWith(string newText) => text.Clear().Append(newText);
}
