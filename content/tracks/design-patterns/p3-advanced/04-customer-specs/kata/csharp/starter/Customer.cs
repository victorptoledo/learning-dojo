namespace Dojo;

/// <summary>A customer: name, ISO country code, whether the account is active and how many orders it placed.</summary>
public sealed record Customer(string Name, string Country, bool Active, int Orders);
