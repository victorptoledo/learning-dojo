namespace Dojo;

/// <summary>How a table is written: CSV, Markdown, or anything else.</summary>
public interface IFormat
{
    string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows);
}

public sealed class CsvFormat : IFormat
{
    public string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows) => throw new NotImplementedException();
}

public sealed class MarkdownFormat : IFormat
{
    public string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows) => throw new NotImplementedException();
}

public sealed class ValuesReport(IFormat format)
{
    public string Render(Sheet sheet, CellRange range) => throw new NotImplementedException($"{format}");
}

public sealed class FormulasReport(IFormat format)
{
    public string Render(Sheet sheet, CellRange range) => throw new NotImplementedException($"{format}");
}
