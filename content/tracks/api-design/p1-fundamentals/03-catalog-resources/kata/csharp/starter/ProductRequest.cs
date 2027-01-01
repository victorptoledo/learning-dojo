namespace Dojo;

/// <summary>
/// What a client sends to create or replace a product. Every field is required: one that is not in
/// the JSON is null.
/// </summary>
public sealed record ProductRequest(string? Name, string? Category, long? PriceCents)
{
    /// <summary>Whether every field is there, no text is blank and the price is 0 or more.</summary>
    public bool IsValid() =>
        !string.IsNullOrWhiteSpace(Name) && !string.IsNullOrWhiteSpace(Category) && PriceCents >= 0;

    internal Product ToProduct(long id) => new(id, Name ?? "", Category ?? "", PriceCents ?? 0);
}
