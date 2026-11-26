namespace Dojo;

/// <summary>
/// An edit as an object: it can be run, undone after running, and described. A command that
/// throws from <see cref="Execute"/> must leave the document unchanged.
/// </summary>
public interface ICommand
{
    void Execute(Document document);

    void Undo(Document document);

    string Describe();
}

public sealed record Insert(int At, string Fragment) : ICommand
{
    public void Execute(Document document) => document.Insert(At, Fragment);

    public void Undo(Document document) => document.Delete(At, Fragment.Length);

    public string Describe() => $"insert {Fragment.Length}";
}

/// <summary>Remembers what it removed, so undo can put exactly that back.</summary>
public sealed class Delete(int at, int length) : ICommand
{
    private string removed = "";

    public void Execute(Document document) => removed = document.Delete(at, length);

    public void Undo(Document document) => document.Insert(at, removed);

    public string Describe() => $"delete {length}";
}

/// <summary>Remembers the text before the replacement: replacing is not reversible in general.</summary>
public sealed class ReplaceAll(string target, string replacement) : ICommand
{
    private string before = "";

    public void Execute(Document document)
    {
        before = document.Text;
        document.ReplaceWith(before.Replace(target, replacement));
    }

    public void Undo(Document document) => document.ReplaceWith(before);

    public string Describe() => $"replace {target}->{replacement}";
}

/// <summary>Composite: several commands that run, and undo, as one.</summary>
public sealed class Macro(string name, IReadOnlyList<ICommand> steps) : ICommand
{
    private readonly ICommand[] steps = [.. steps];

    public void Execute(Document document)
    {
        var done = new Stack<ICommand>();
        try
        {
            foreach (var step in steps)
            {
                step.Execute(document);
                done.Push(step);
            }
        }
        catch
        {
            while (done.TryPop(out var step))
            {
                step.Undo(document);
            }
            throw;
        }
    }

    public void Undo(Document document)
    {
        foreach (var step in steps.Reverse())
        {
            step.Undo(document);
        }
    }

    public string Describe() => name;
}
