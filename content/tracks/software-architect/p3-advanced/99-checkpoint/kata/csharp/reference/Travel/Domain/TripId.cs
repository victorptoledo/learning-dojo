namespace Dojo.Travel.Domain;

public sealed record TripId
{
    public TripId(string value)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(value);
        Value = value;
    }

    public string Value { get; }
}
