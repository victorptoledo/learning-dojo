namespace Dojo;

/// <summary>todo: what a Sheet needs to come back to this moment, readable only by the Sheet.</summary>
public sealed class Snapshot;

/// <summary>todo: one cell of the sheet (see README.md).</summary>
internal sealed class Cell;

public sealed class Sheet
{
    /// <summary>Sets a cell to a number, a formula starting with '=', or "" to clear it, and returns the cells whose value changed.</summary>
    public IReadOnlyList<string> Set(string name, string input) => throw new NotImplementedException();

    public double Value(string name) => throw new NotImplementedException();

    public string Input(string name) => throw new NotImplementedException();

    public Snapshot Save() => throw new NotImplementedException();

    public void Restore(Snapshot snapshot) => throw new NotImplementedException();

    public void SetStyle(string name, bool bold, string color) => throw new NotImplementedException();

    public Style StyleOf(string name) => throw new NotImplementedException();

    public int DistinctStyles() => throw new NotImplementedException();
}
