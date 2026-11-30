using System.Diagnostics;
using static Dojo.CustomerSpec;

namespace Dojo;

/// <summary>A WHERE clause with ? placeholders and the values that go in them, in order.</summary>
public sealed record SqlWhere(string Clause, IReadOnlyList<object> Params);

/// <summary>The SQL interpreter of a CustomerSpec: values always travel as parameters.</summary>
public static class CustomerQueries
{
    public static SqlWhere Where(CustomerSpec spec)
    {
        var parameters = new List<object>();
        var clause = Render(spec, parameters);
        return new SqlWhere(clause, parameters);
    }

    private static string Render(CustomerSpec spec, List<object> parameters)
    {
        switch (spec)
        {
            case IsActive:
                return "active = TRUE";
            case InCountry(var country):
                parameters.Add(country);
                return "country = ?";
            case MinOrders(var count):
                parameters.Add(count);
                return "orders >= ?";
            case And(var left, var right):
                return $"({Render(left, parameters)} AND {Render(right, parameters)})";
            case Or(var left, var right):
                return $"({Render(left, parameters)} OR {Render(right, parameters)})";
            case Not(var inner):
                return $"NOT {Wrap(Render(inner, parameters))}";
            default:
                throw new UnreachableException("CustomerSpec has exactly six kinds");
        }
    }

    private static string Wrap(string clause) => clause.StartsWith("(") ? clause : $"({clause})";
}
