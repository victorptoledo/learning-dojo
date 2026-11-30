using System.Diagnostics;

namespace Dojo;

/// <summary>
/// A question about customers, as data. The same spec is answered in memory by
/// <see cref="IsSatisfiedBy"/> and turned into SQL by <see cref="CustomerQueries.Where"/>.
/// Combine specs with &amp;, | and !. The private constructor closes the family to the six
/// nested records.
/// </summary>
public abstract record CustomerSpec
{
    private CustomerSpec()
    {
    }

    public static CustomerSpec operator &(CustomerSpec left, CustomerSpec right) => new And(left, right);

    public static CustomerSpec operator |(CustomerSpec left, CustomerSpec right) => new Or(left, right);

    public static CustomerSpec operator !(CustomerSpec spec) => new Not(spec);

    /// <summary>The in-memory interpreter.</summary>
    public bool IsSatisfiedBy(Customer customer) => this switch
    {
        IsActive => customer.Active,
        InCountry(var country) => customer.Country == country,
        MinOrders(var count) => customer.Orders >= count,
        And(var left, var right) => left.IsSatisfiedBy(customer) && right.IsSatisfiedBy(customer),
        Or(var left, var right) => left.IsSatisfiedBy(customer) || right.IsSatisfiedBy(customer),
        Not(var spec) => !spec.IsSatisfiedBy(customer),
        _ => throw new UnreachableException("CustomerSpec has exactly six kinds"),
    };

    public sealed record IsActive : CustomerSpec;

    public sealed record InCountry(string Country) : CustomerSpec;

    /// <summary>Orders &gt;= Count.</summary>
    public sealed record MinOrders(int Count) : CustomerSpec;

    public sealed record And(CustomerSpec Left, CustomerSpec Right) : CustomerSpec;

    public sealed record Or(CustomerSpec Left, CustomerSpec Right) : CustomerSpec;

    public sealed record Not(CustomerSpec Spec) : CustomerSpec;
}
