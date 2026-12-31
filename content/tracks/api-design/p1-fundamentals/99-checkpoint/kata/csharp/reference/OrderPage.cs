namespace Dojo;

/// <summary>One page of a filtered, sorted orders collection.</summary>
public sealed record OrderPage(IReadOnlyList<Order> Items, int Page, int Size, int TotalItems, int TotalPages);
