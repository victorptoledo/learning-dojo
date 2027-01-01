namespace Dojo.Orders;

/// <summary>A value object: an amount in one currency.</summary>
public sealed record Money
{
    public Money(long cents, string currency)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(cents);
        if (currency is not { Length: 3 } || !currency.All(char.IsAsciiLetterUpper))
        {
            throw new ArgumentException($"bad currency {currency}");
        }

        (Cents, Currency) = (cents, currency);
    }

    public long Cents { get; }

    public string Currency { get; }

    public static Money Zero(string currency) => new(0, currency);

    public static Money operator +(Money left, Money right) => left.Currency == right.Currency
        ? new Money(checked(left.Cents + right.Cents), left.Currency)
        : throw new ArgumentException($"cannot add {right.Currency} to {left.Currency}");

    public static Money operator *(Money price, int quantity) => new(checked(price.Cents * quantity), price.Currency);
}
