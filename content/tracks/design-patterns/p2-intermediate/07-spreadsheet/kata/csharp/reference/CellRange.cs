using System.Collections;
using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>A rectangle of cells such as A1:C2, walked row by row without building a list (Iterator).</summary>
public sealed partial class CellRange : IEnumerable<string>
{
    private readonly char firstColumn;
    private readonly int firstRow;
    private readonly char lastColumn;
    private readonly int lastRow;

    private CellRange(char firstColumn, int firstRow, char lastColumn, int lastRow)
    {
        this.firstColumn = firstColumn;
        this.firstRow = firstRow;
        this.lastColumn = lastColumn;
        this.lastRow = lastRow;
    }

    public static CellRange Parse(string text)
    {
        var match = Shape().Match(text);
        if (!match.Success)
        {
            throw new ArgumentException($"not a range: {text}");
        }
        char c1 = match.Groups[1].Value[0], c2 = match.Groups[3].Value[0];
        int r1 = int.Parse(match.Groups[2].Value), r2 = int.Parse(match.Groups[4].Value);
        if (c1 > c2 || r1 > r2)
        {
            throw new ArgumentException($"a range goes from its top-left to its bottom-right cell: {text}");
        }
        return new CellRange(c1, r1, c2, r2);
    }

    public IEnumerator<string> GetEnumerator()
    {
        for (var row = firstRow; row <= lastRow; row++)
        {
            for (var column = firstColumn; column <= lastColumn; column++)
            {
                yield return $"{column}{row}";
            }
        }
    }

    IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();

    [GeneratedRegex("^([A-Z])([1-9][0-9]?):([A-Z])([1-9][0-9]?)$")]
    private static partial Regex Shape();
}
