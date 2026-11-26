namespace Dojo;

/// <summary>The old API, kept for its callers: each method builds a command and hands it to the editor.</summary>
public class TextEditor
{
    private readonly Editor editor = new();

    public void Insert(int at, string fragment) => editor.Run(new Dojo.Insert(at, fragment));

    public void Delete(int at, int length) => editor.Run(new Dojo.Delete(at, length));

    public void ReplaceAll(string target, string replacement) => editor.Run(new Dojo.ReplaceAll(target, replacement));

    public void Undo() => editor.Undo();

    public void Redo() => editor.Redo();

    public string Text => editor.Text;

    public IReadOnlyList<string> History => editor.History;
}
