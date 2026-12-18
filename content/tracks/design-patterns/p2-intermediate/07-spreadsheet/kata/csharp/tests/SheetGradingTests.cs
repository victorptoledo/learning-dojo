using System.Collections;
using System.Reflection;
using Xunit;

namespace Dojo.Tests;

public class SheetGradingTests
{
    /// <summary>A format the grader invents: every report must write through it unchanged.</summary>
    private sealed class Tsv : IFormat
    {
        public string Table(IReadOnlyList<string> header, IReadOnlyList<IReadOnlyList<string>> rows) =>
            string.Concat(rows.Prepend(header).Select(cells => string.Join('\t', cells) + "\n"));
    }

    private static Sheet Sample()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "2");
        sheet.Set("B1", "=A1*3");
        sheet.Set("A2", "2.5");
        return sheet;
    }

    private static double Zero(string name) => 0;

    private static IEnumerable<FieldInfo> InstanceFields(Type type)
    {
        for (var t = type; t is not null && t != typeof(object); t = t.BaseType)
        {
            foreach (var f in t.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
            {
                yield return f;
            }
        }
    }

    private static bool IsCollection(Type t) => t != typeof(string) && (t.IsArray || typeof(IEnumerable).IsAssignableFrom(t));

    [Fact]
    public void Formulas_follow_precedence_and_parentheses()
    {
        Assert.Equal(7, Formula.Parse("1+2*3").Eval(Zero));
        Assert.Equal(9, Formula.Parse("(1+2)*3").Eval(Zero));
        Assert.Equal(3, Formula.Parse("10-4-3").Eval(Zero));
        Assert.Equal(1, Formula.Parse("8/4/2").Eval(Zero));
        Assert.Equal(14, Formula.Parse(" 2 * ( 3 + 4 ) ").Eval(Zero));
        Assert.Equal(5, Formula.Parse("2.5*2").Eval(Zero));
    }

    [Fact]
    public void Formulas_read_cells_and_sums()
    {
        var values = new Dictionary<string, double> { ["A1"] = 1, ["B1"] = 2, ["C1"] = 3, ["B2"] = 4, ["C2"] = 5 };
        var expr = Formula.Parse("A1+SUM(B1:C2)*2");
        Assert.Equal(29, expr.Eval(name => values.GetValueOrDefault(name)));
        Assert.Equal(["A1", "B1", "B2", "C1", "C2"], expr.Refs().Order(StringComparer.Ordinal));
        Assert.Empty(Formula.Parse("1+2").Refs());
    }

    [Theory]
    [InlineData("")]
    [InlineData("1+")]
    [InlineData("(1")]
    [InlineData("1)")]
    [InlineData("A0")]
    [InlineData("a1")]
    [InlineData("AA1")]
    [InlineData("A100")]
    [InlineData("SUM(A1)")]
    [InlineData("SUM(B2:A1)")]
    [InlineData("1 2")]
    [InlineData("1.")]
    [InlineData("2*/3")]
    public void Bad_formulas_are_rejected(string bad) => Assert.ThrowsAny<ArgumentException>(() => Formula.Parse(bad));

    [Fact]
    public void Structure_each_kind_of_expression_is_its_own_class()
    {
        Assert.True(typeof(IExpr).IsInterface, "IExpr should be an interface");
        var kinds = new[] { "1", "A1", "1+2", "SUM(A1:A2)" }.Select(text => Formula.Parse(text).GetType()).ToHashSet();
        Assert.True(kinds.Count == 4, "a number, a reference, an operation and a SUM should be four classes implementing IExpr");
    }

    [Fact]
    public void Ranges_walk_row_by_row()
    {
        Assert.Equal(["A1", "B1", "C1", "A2", "B2", "C2"], CellRange.Parse("A1:C2"));
        Assert.Equal(["B3"], CellRange.Parse("B3:B3"));
        Assert.Equal(26 * 99, CellRange.Parse("A1:Z99").Count());
        var range = CellRange.Parse("A1:B1");
        using var first = range.GetEnumerator();
        using var second = range.GetEnumerator();
        Assert.True(first.MoveNext());
        Assert.Equal("A1", first.Current);
        Assert.True(first.MoveNext());
        Assert.Equal("B1", first.Current);
        Assert.False(first.MoveNext());
        Assert.True(second.MoveNext());
        Assert.Equal("A1", second.Current);
    }

    [Theory]
    [InlineData("C2:A1")]
    [InlineData("A2:A1")]
    [InlineData("A1")]
    [InlineData("A1:")]
    [InlineData("a1:b2")]
    [InlineData("A0:B1")]
    [InlineData("A1:B100")]
    public void Bad_ranges_are_rejected(string bad) => Assert.ThrowsAny<ArgumentException>(() => CellRange.Parse(bad));

    [Fact]
    public void Structure_a_range_computes_its_cells_as_it_goes()
    {
        Assert.True(typeof(IEnumerable<string>).IsAssignableFrom(typeof(CellRange)), "CellRange should implement IEnumerable<string>");
        foreach (var f in InstanceFields(typeof(CellRange)))
        {
            Assert.False(IsCollection(f.FieldType), $"CellRange should not store the list of its cells: {f.Name}");
        }
    }

    [Fact]
    public void Formulas_follow_their_inputs()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "2");
        sheet.Set("B1", "=A1*3");
        Assert.Equal(6, sheet.Value("B1"));
        sheet.Set("A1", "5");
        Assert.Equal(15, sheet.Value("B1"));
        sheet.Set("C1", "=B1+A1");
        Assert.Equal(20, sheet.Value("C1"));
        sheet.Set("A2", "-3.5");
        Assert.Equal(-3.5, sheet.Value("A2"));
        Assert.Equal("=A1*3", sheet.Input("B1"));
        Assert.Equal(0, sheet.Value("Z9"));
        Assert.Equal("", sheet.Input("Z9"));
    }

    [Fact]
    public void Set_returns_the_changed_cells_in_dependency_order()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "1");
        sheet.Set("B1", "=A1+1");
        sheet.Set("C1", "=A1*2");
        sheet.Set("D1", "=B1+C1");
        sheet.Set("E1", "=A1*0");
        var changed = sheet.Set("A1", "2");
        Assert.Equal(["A1", "B1", "C1", "D1"], changed.Order(StringComparer.Ordinal));
        Assert.Equal("A1", changed[0]);
        Assert.Equal("D1", changed[^1]);
        Assert.Equal(7, sheet.Value("D1"));
        Assert.Empty(sheet.Set("A1", "2"));
        Assert.Equal(["F1"], sheet.Set("F1", "=1+1"));
    }

    [Fact]
    public void Clearing_a_cell_updates_its_dependents()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "4");
        sheet.Set("B1", "=A1+1");
        Assert.Equal(["A1", "B1"], sheet.Set("A1", ""));
        Assert.Equal(1, sheet.Value("B1"));
        Assert.Equal("", sheet.Input("A1"));
    }

    [Fact]
    public void Cycles_are_refused_and_change_nothing()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "1");
        sheet.Set("B1", "=A1+1");
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("A1", "=B1"));
        Assert.Equal("1", sheet.Input("A1"));
        Assert.Equal(2, sheet.Value("B1"));
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("C1", "=C1"));
        Assert.Equal("", sheet.Input("C1"));
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("D1", "=SUM(A1:E1)"));
        Assert.Equal(["D1"], sheet.Set("D1", "=SUM(A1:C1)"));
        Assert.Equal(3, sheet.Value("D1"));
    }

    [Fact]
    public void Bad_inputs_are_rejected()
    {
        var sheet = new Sheet();
        sheet.Set("A1", "1");
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("A1", "abc"));
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("A1", "=1+"));
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("a1", "1"));
        Assert.ThrowsAny<ArgumentException>(() => sheet.Set("A1", "1e3"));
        Assert.Equal("1", sheet.Input("A1"));
    }

    [Fact]
    public void Structure_cells_do_not_know_each_other()
    {
        var cell = typeof(Sheet).Assembly.GetType("Dojo.Cell");
        Assert.True(cell is not null, "expected a class Dojo.Cell (see README.md)");
        foreach (var f in InstanceFields(cell))
        {
            var t = f.FieldType;
            Assert.False(t == cell || t == typeof(Sheet) || IsCollection(t), $"a Cell talks to other cells only through the Sheet, so it should not hold them: {f.Name}");
        }
    }

    [Fact]
    public void Snapshots_restore_values_inputs_and_styles()
    {
        var sheet = Sample();
        sheet.SetStyle("A1", true, "red");
        var red = sheet.StyleOf("A1");
        var snapshot = sheet.Save();
        sheet.Set("A1", "10");
        sheet.Set("C1", "=B1");
        sheet.SetStyle("A1", false, "blue");
        Assert.Equal(30, sheet.Value("C1"));
        sheet.Restore(snapshot);
        Assert.Equal(6, sheet.Value("B1"));
        Assert.Equal("2", sheet.Input("A1"));
        Assert.Equal("", sheet.Input("C1"));
        Assert.Equal(0, sheet.Value("C1"));
        Assert.Same(red, sheet.StyleOf("A1"));
        sheet.Set("A1", "4");
        Assert.Equal(12, sheet.Value("B1"));
        sheet.Restore(snapshot);
        Assert.Equal(6, sheet.Value("B1"));
    }

    [Fact]
    public void Structure_a_snapshot_is_opaque()
    {
        Assert.NotEqual(typeof(Sheet), typeof(Snapshot));
        var members = typeof(Snapshot).GetMembers(BindingFlags.Public | BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly)
            .Where(m => m is not ConstructorInfo)
            .Select(m => m.Name)
            .ToList();
        Assert.True(members.Count == 0, $"only the Sheet may read a Snapshot: {string.Join(", ", members)}");
    }

    [Fact]
    public void Styles_are_shared_between_cells_that_look_the_same()
    {
        var sheet = new Sheet();
        Assert.Equal(1, sheet.DistinctStyles());
        Assert.Same(sheet.StyleOf("A1"), sheet.StyleOf("B2"));
        Assert.Equal(new Style(false, "black"), sheet.StyleOf("A1"));
        foreach (var name in CellRange.Parse("A1:Z99"))
        {
            sheet.SetStyle(name, int.Parse(name[1..]) % 2 == 0, "red");
        }
        Assert.Equal(3, sheet.DistinctStyles());
        Assert.Same(sheet.StyleOf("A2"), sheet.StyleOf("Z98"));
        Assert.Same(sheet.StyleOf("A1"), sheet.StyleOf("Q37"));
        Assert.NotEqual(sheet.StyleOf("A1"), sheet.StyleOf("A2"));
        Assert.Equal("red", sheet.StyleOf("A1").Color);
        Assert.False(sheet.StyleOf("A1").Bold);
    }

    [Fact]
    public void Structure_a_style_cannot_change()
    {
        foreach (var f in InstanceFields(typeof(Style)))
        {
            Assert.True(f.IsInitOnly, $"Style is shared, so its fields must be readonly: {f.Name}");
        }
        foreach (var p in typeof(Style).GetProperties())
        {
            var setter = p.SetMethod;
            Assert.True(setter is null || !setter.IsPublic || setter.ReturnParameter.GetRequiredCustomModifiers().Any(m => m.Name == "IsExternalInit"),
                $"Style is shared, so {p.Name} must not have a public setter");
        }
    }

    [Fact]
    public void Reports_in_csv_and_markdown()
    {
        var sheet = Sample();
        var range = CellRange.Parse("A1:B2");
        Assert.Equal("#,A,B\n1,2,6\n2,2.5,0\n", new ValuesReport(new CsvFormat()).Render(sheet, range));
        Assert.Equal("| # | A | B |\n| --- | --- | --- |\n| 1 | 2 | 6 |\n| 2 | 2.5 | 0 |\n", new ValuesReport(new MarkdownFormat()).Render(sheet, range));
        Assert.Equal("#,A,B\n1,2,=A1*3\n2,2.5,\n", new FormulasReport(new CsvFormat()).Render(sheet, range));
        Assert.Equal("#,B,C\n1,6,0\n", new ValuesReport(new CsvFormat()).Render(sheet, CellRange.Parse("B1:C1")));
    }

    [Fact]
    public void Formats_escape_what_needs_it()
    {
        Assert.Equal("a,\"b,c\"\n\"x\"\"y\",z\n\"1\n2\",\n", new CsvFormat().Table(["a", "b,c"], [["x\"y", "z"], ["1\n2", ""]]));
        Assert.Equal("| a\\|b |\n| --- |\n| c |\n", new MarkdownFormat().Table(["a|b"], [["c"]]));
    }

    [Fact]
    public void A_new_format_works_with_every_report()
    {
        var sheet = Sample();
        var range = CellRange.Parse("A1:B1");
        Assert.Equal("#\tA\tB\n1\t2\t6\n", new ValuesReport(new Tsv()).Render(sheet, range));
        Assert.Equal("#\tA\tB\n1\t2\t=A1*3\n", new FormulasReport(new Tsv()).Render(sheet, range));
    }

    [Fact]
    public void Structure_reports_hold_a_format()
    {
        var shared = typeof(ValuesReport).BaseType;
        Assert.True(shared is not null && shared != typeof(object) && shared == typeof(FormulasReport).BaseType,
            "ValuesReport and FormulasReport should share a Report base class");
        var flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
        Assert.True(shared!.GetFields(flags).Any(f => f.FieldType == typeof(IFormat)), "the shared Report should hold the IFormat it writes through");
        foreach (var report in new[] { typeof(ValuesReport), typeof(FormulasReport) })
        {
            Assert.True(report.GetFields(flags).All(f => !typeof(IFormat).IsAssignableFrom(f.FieldType)), $"the format belongs to the shared Report, not to {report.Name}");
        }
    }
}
