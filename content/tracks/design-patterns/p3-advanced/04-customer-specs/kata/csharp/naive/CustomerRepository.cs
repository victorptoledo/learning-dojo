namespace Dojo;

/// <summary>
/// Naive: FindAll and Count use the specs, but the old finders were left as they were, each
/// repeating the conditions. The structure tests must catch it.
/// </summary>
public class CustomerRepository(IEnumerable<Customer> customers)
{
    private readonly Customer[] customers = [.. customers];

    public IReadOnlyList<Customer> FindAll(CustomerSpec spec) => [.. customers.Where(spec.IsSatisfiedBy)];

    public int Count(CustomerSpec spec) => customers.Count(spec.IsSatisfiedBy);

    public IReadOnlyList<Customer> FindActive()
    {
        var found = new List<Customer>();
        foreach (var customer in customers)
        {
            if (customer.Active) found.Add(customer);
        }
        return found;
    }

    public IReadOnlyList<Customer> FindActiveInCountry(string country)
    {
        var found = new List<Customer>();
        foreach (var customer in customers)
        {
            if (customer.Active && customer.Country == country) found.Add(customer);
        }
        return found;
    }

    public IReadOnlyList<Customer> FindLoyalInCountry(string country, int minOrders)
    {
        var found = new List<Customer>();
        foreach (var customer in customers)
        {
            if (customer.Active && customer.Country == country && customer.Orders >= minOrders) found.Add(customer);
        }
        return found;
    }

    public IReadOnlyList<Customer> FindDormant()
    {
        var found = new List<Customer>();
        foreach (var customer in customers)
        {
            if (!customer.Active || customer.Orders < 1) found.Add(customer);
        }
        return found;
    }

    public int CountActiveOutside(string country)
    {
        var count = 0;
        foreach (var customer in customers)
        {
            if (customer.Active && customer.Country != country) count++;
        }
        return count;
    }
}
