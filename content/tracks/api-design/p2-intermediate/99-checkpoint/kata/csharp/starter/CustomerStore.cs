namespace Dojo;

/// <summary>The customers, in memory. Written for you. Seeded with customers 1 to 3.</summary>
public sealed class CustomerStore
{
    private readonly Lock gate = new();
    private readonly Dictionary<long, Customer> customers = [];

    public CustomerStore()
    {
        Create("Ada", "Lovelace", ["ada@example.com"], "+44 20 7946 0001", "GB");
        Create(
            "Linus", "Torvalds", ["linus@example.org", "lt@example.com"], "+358 9 0000 0002", "FI",
            CustomerStatus.Inactive);
        Create("Grace", "Hopper", ["grace@example.mil"], null, "US", CustomerStatus.Suspended);
    }

    public Customer Get(long id)
    {
        lock (gate)
        {
            return customers.GetValueOrDefault(id) ?? throw new CustomerNotFoundException(id);
        }
    }

    /// <summary>A new customer, version 1. The country may be null (unknown).</summary>
    public Customer Create(
        string givenName,
        string familyName,
        IReadOnlyList<string> emails,
        string? phoneNumber,
        string? country,
        CustomerStatus status = CustomerStatus.Active)
    {
        lock (gate)
        {
            var id = customers.Count + 1;
            return customers[id] = new Customer(id, givenName, familyName, emails, phoneNumber, status, country, 1);
        }
    }
}
