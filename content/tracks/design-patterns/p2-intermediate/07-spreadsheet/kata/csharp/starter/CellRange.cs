using System.Collections;

namespace Dojo;

/// <summary>A rectangle of cells such as A1:C2.</summary>
public sealed class CellRange : IEnumerable<string>
{
    public static CellRange Parse(string text) => throw new NotImplementedException();

    /// <summary>todo: walk the names row by row, computing each one as it goes.</summary>
    public IEnumerator<string> GetEnumerator() => throw new NotImplementedException();

    IEnumerator IEnumerable.GetEnumerator() => GetEnumerator();
}
