using static Dojo.CustomerSpec;

namespace Dojo;

/// <summary>Customers kept in memory, queried by specification. The old finders are one-line specs.</summary>
public class CustomerRepository(IEnumerable<Customer> customers)
{
    private readonly Customer[] customers = [.. customers];

    public IReadOnlyList<Customer> FindAll(CustomerSpec spec) => [.. customers.Where(spec.IsSatisfiedBy)];

    public int Count(CustomerSpec spec) => customers.Count(spec.IsSatisfiedBy);

    public IReadOnlyList<Customer> FindActive() => FindAll(new IsActive());

    public IReadOnlyList<Customer> FindActiveInCountry(string country) => FindAll(new IsActive() & new InCountry(country));

    public IReadOnlyList<Customer> FindLoyalInCountry(string country, int minOrders) =>
        FindAll(new IsActive() & new InCountry(country) & new MinOrders(minOrders));

    public IReadOnlyList<Customer> FindDormant() => FindAll(!new IsActive() | !new MinOrders(1));

    public int CountActiveOutside(string country) => Count(new IsActive() & !new InCountry(country));
}
