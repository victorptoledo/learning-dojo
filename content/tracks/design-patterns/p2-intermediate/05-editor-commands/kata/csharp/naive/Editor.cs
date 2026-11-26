namespace Dojo;

/// <summary>
/// Naive: edits are commands now, but the editor still photographs the whole text before each
/// one and undoes by putting the photo back. The structure tests must catch it.
/// </summary>
public sealed class Editor
{
    private readonly Document document = new();
    private readonly Stack<ICommand> done = new();
    private readonly Stack<string> snapshots = new();
    private readonly Stack<ICommand> undone = new();

    public void Run(ICommand command)
    {
        var before = document.Text;
        command.Execute(document);
        snapshots.Push(before);
        done.Push(command);
        undone.Clear();
    }

    public void Undo()
    {
        if (!done.TryPop(out var command))
        {
            throw new InvalidOperationException("nothing to undo");
        }
        document.ReplaceWith(snapshots.Pop());
        undone.Push(command);
    }

    public void Redo()
    {
        if (!undone.TryPop(out var command))
        {
            throw new InvalidOperationException("nothing to redo");
        }
        var before = document.Text;
        command.Execute(document);
        snapshots.Push(before);
        done.Push(command);
    }

    public string Text => document.Text;

    public IReadOnlyList<string> History => [.. done.Reverse().Select(command => command.Describe())];
}
