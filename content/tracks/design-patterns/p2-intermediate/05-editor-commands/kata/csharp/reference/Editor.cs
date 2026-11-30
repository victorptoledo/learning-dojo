namespace Dojo;

/// <summary>The invoker: runs commands and keeps the undo and redo stacks. It never copies the text.</summary>
public sealed class Editor
{
    private readonly Document document = new();
    private readonly Stack<ICommand> done = new();
    private readonly Stack<ICommand> undone = new();

    public void Run(ICommand command)
    {
        command.Execute(document);
        done.Push(command);
        undone.Clear();
    }

    public void Undo()
    {
        if (!done.TryPop(out var command))
        {
            throw new InvalidOperationException("nothing to undo");
        }
        command.Undo(document);
        undone.Push(command);
    }

    public void Redo()
    {
        if (!undone.TryPop(out var command))
        {
            throw new InvalidOperationException("nothing to redo");
        }
        command.Execute(document);
        done.Push(command);
    }

    public string Text => document.Text;

    /// <summary>Descriptions of the commands in effect, oldest first.</summary>
    public IReadOnlyList<string> History => [.. done.Reverse().Select(command => command.Describe())];
}
