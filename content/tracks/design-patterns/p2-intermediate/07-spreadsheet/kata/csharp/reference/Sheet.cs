using System.Globalization;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>An opaque memento: only the Sheet reads it.</summary>
public sealed class Snapshot
{
    internal Snapshot(IDictionary<string, string> inputs, IDictionary<string, Style> styles)
    {
        Inputs = new Dictionary<string, string>(inputs);
        Styles = new Dictionary<string, Style>(styles);
    }

    internal IReadOnlyDictionary<string, string> Inputs { get; }

    internal IReadOnlyDictionary<string, Style> Styles { get; }
}

/// <summary>The mediator between cells, and the originator of snapshots (Memento).</summary>
public sealed partial class Sheet
{
    private Dictionary<string, Cell> cells = new();
    private readonly Styles styles = new();
    private Dictionary<string, Style> styled = new();

    /// <summary>Sets a cell to a number, a formula starting with '=', or "" to clear it. Returns the cells whose value changed, each after the cells it depends on.</summary>
    public IReadOnlyList<string> Set(string name, string input)
    {
        CheckName(name);
        var cell = ParseCell(input);
        cells.TryGetValue(name, out var previous);
        var oldValue = Value(name);
        Put(name, cell);
        if (cell is not null && Reaches(name, name, new HashSet<string>()))
        {
            Put(name, previous);
            throw new ArgumentException($"the formula of {name} would refer to itself");
        }
        var order = Affected(name);
        var before = order.ToDictionary(each => each, each => each == name ? oldValue : Value(each));
        foreach (var each in order)
        {
            Recompute(each);
        }
        return order.Where(each => before[each] != Value(each)).ToList();
    }

    public double Value(string name) => cells.TryGetValue(name, out var cell) ? cell.Value : 0;

    public string Input(string name) => cells.TryGetValue(name, out var cell) ? cell.Input : "";

    public Snapshot Save() => new(cells.ToDictionary(pair => pair.Key, pair => pair.Value.Input), styled);

    public void Restore(Snapshot snapshot)
    {
        cells = new Dictionary<string, Cell>();
        foreach (var (name, input) in snapshot.Inputs)
        {
            cells[name] = ParseCell(input)!;
        }
        styled = new Dictionary<string, Style>(snapshot.Styles);
        var done = new HashSet<string>();
        foreach (var name in cells.Keys.ToList())
        {
            Evaluate(name, done);
        }
    }

    public void SetStyle(string name, bool bold, string color)
    {
        CheckName(name);
        styled[name] = styles.Of(bold, color);
    }

    public Style StyleOf(string name) => styled.TryGetValue(name, out var style) ? style : styles.Plain;

    public int DistinctStyles() => styles.Count;

    private void Put(string name, Cell? cell)
    {
        if (cell is null)
        {
            cells.Remove(name);
        }
        else
        {
            cells[name] = cell;
        }
    }

    private bool Reaches(string start, string target, HashSet<string> seen)
    {
        if (!cells.TryGetValue(start, out var cell))
        {
            return false;
        }
        foreach (var reference in cell.Formula.Refs())
        {
            if (reference == target || (seen.Add(reference) && Reaches(reference, target, seen)))
            {
                return true;
            }
        }
        return false;
    }

    private List<string> Affected(string start)
    {
        var dirty = new HashSet<string>();
        Collect(start, dirty);
        var order = new List<string>();
        var placed = new HashSet<string>();
        foreach (var name in dirty)
        {
            Visit(name, dirty, order, placed);
        }
        return order;
    }

    private void Collect(string name, HashSet<string> dirty)
    {
        if (!dirty.Add(name))
        {
            return;
        }
        foreach (var (other, cell) in cells.ToList())
        {
            if (cell.Formula.Refs().Contains(name))
            {
                Collect(other, dirty);
            }
        }
    }

    private void Visit(string name, HashSet<string> dirty, List<string> order, HashSet<string> placed)
    {
        if (placed.Contains(name))
        {
            return;
        }
        if (cells.TryGetValue(name, out var cell))
        {
            foreach (var reference in cell.Formula.Refs())
            {
                if (dirty.Contains(reference))
                {
                    Visit(reference, dirty, order, placed);
                }
            }
        }
        placed.Add(name);
        order.Add(name);
    }

    private void Recompute(string name)
    {
        if (cells.TryGetValue(name, out var cell))
        {
            cell.Value = cell.Formula.Eval(Value);
        }
    }

    private void Evaluate(string name, HashSet<string> done)
    {
        if (!done.Add(name) || !cells.TryGetValue(name, out var cell))
        {
            return;
        }
        foreach (var reference in cell.Formula.Refs())
        {
            Evaluate(reference, done);
        }
        Recompute(name);
    }

    private static void CheckName(string name)
    {
        if (!NamePattern().IsMatch(name))
        {
            throw new ArgumentException($"not a cell name: {name}");
        }
    }

    private static Cell? ParseCell(string input)
    {
        if (input.Length == 0)
        {
            return null;
        }
        if (input.StartsWith('='))
        {
            return new Cell(input, Formula.Parse(input[1..]));
        }
        if (NumberPattern().IsMatch(input))
        {
            return new Cell(input, new Num(double.Parse(input, CultureInfo.InvariantCulture)));
        }
        throw new ArgumentException($"a cell holds a number or a formula starting with '=': {input}");
    }

    [GeneratedRegex("^[A-Z][1-9][0-9]?$")]
    private static partial Regex NamePattern();

    [GeneratedRegex(@"^-?[0-9]+(\.[0-9]+)?$")]
    private static partial Regex NumberPattern();
}
