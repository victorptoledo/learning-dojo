namespace Dojo;

/// <summary>One line of the till: a product sold on a day, for an amount in cents.</summary>
public sealed record Sale(string Product, DateOnly Day, long Cents);
