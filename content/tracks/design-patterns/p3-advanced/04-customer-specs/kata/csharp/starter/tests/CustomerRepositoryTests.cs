using Xunit;

namespace Dojo.Tests;

/// <summary>
/// Characterisation tests for the finders: they pass before and after the refactoring. Keep
/// them green while you move the code. (CustomerQueries changes its API; see README.md.)
/// </summary>
public class CustomerRepositoryTests
{
    private static readonly Customer Ana = new("ana", "PT", true, 12);
    private static readonly Customer Bo = new("bo", "PT", true, 0);
    private static readonly Customer Cy = new("cy", "ES", true, 3);
    private static readonly Customer Dee = new("dee", "PT", false, 40);

    private readonly CustomerRepository repository = new([Ana, Bo, Cy, Dee]);

    [Fact]
    public void Finders_keep_insertion_order()
    {
        Assert.Equal([Ana, Bo, Cy], repository.FindActive());
        Assert.Equal([Ana, Bo], repository.FindActiveInCountry("PT"));
        Assert.Equal([Ana], repository.FindLoyalInCountry("PT", 10));
    }

    [Fact]
    public void Dormant_customers_are_inactive_or_never_ordered()
    {
        Assert.Equal([Bo, Dee], repository.FindDormant());
        Assert.Equal(1, repository.CountActiveOutside("PT"));
    }
}
