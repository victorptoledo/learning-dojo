namespace Dojo.Orders;

/// <summary>Another aggregate: customers change for their own reasons.</summary>
public sealed class Customer(string id, string name)
{
    public string Id { get; } = id;

    public string Name { get; set; } = name;
}
