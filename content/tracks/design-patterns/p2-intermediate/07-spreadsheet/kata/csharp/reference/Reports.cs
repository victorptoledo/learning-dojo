using System.Text;

namespace Dojo;

/// <summary>The implementation side of the bridge: how a table is written.</summary>
public interface IFormat
{
    string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows);
}

public sealed class CsvFormat : IFormat
{
    public string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows)
    {
        var out_ = new StringBuilder();
        foreach (var cells in rows.Prepend(header))
        {
            out_.AppendJoin(',', cells.Select(Quote)).Append('\n');
        }
        return out_.ToString();
    }

    private static string Quote(string cell) =>
        cell.Contains(',') || cell.Contains('"') || cell.Contains('\n') ? $"\"{cell.Replace("\"", "\"\"")}\"" : cell;
}

public sealed class MarkdownFormat : IFormat
{
    public string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows)
    {
        var out_ = new StringBuilder();
        IReadOnlyList<string> rule = Enumerable.Repeat("---", header.Count).ToList();
        foreach (var cells in rows.Prepend(rule).Prepend(header))
        {
            out_.Append('|');
            foreach (var cell in cells)
            {
                out_.Append(' ').Append(cell.Replace("|", "\\|")).Append(" |");
            }
            out_.Append('\n');
        }
        return out_.ToString();
    }
}

/// <summary>The abstraction side of the bridge: what a report shows, written through any format.</summary>
public abstract class Report(IFormat format)
{
    private readonly IFormat format = format;

    public string Render(Sheet sheet, CellRange range)
    {
        var header = new List<string> { "#" };
        var rows = new List<IReadOnlyList<string>>();
        List<string>? row = null;
        var current = "";
        foreach (var name in range)
        {
            var number = name[1..];
            if (number != current)
            {
                current = number;
                row = [number];
                rows.Add(row);
            }
            if (rows.Count == 1)
            {
                header.Add(name[..1]);
            }
            row!.Add(Cell(sheet, name));
        }
        return format.Table(header, rows);
    }

    protected abstract string Cell(Sheet sheet, string name);
}

public sealed class ValuesReport(IFormat format) : Report(format)
{
    protected override string Cell(Sheet sheet, string name) => Numbers.Format(sheet.Value(name));
}

public sealed class FormulasReport(IFormat format) : Report(format)
{
    protected override string Cell(Sheet sheet, string name) => sheet.Input(name);
}
