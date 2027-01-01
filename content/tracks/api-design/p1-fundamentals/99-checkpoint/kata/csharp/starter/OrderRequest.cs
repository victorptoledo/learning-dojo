namespace Dojo;

/// <summary>What a client sends to place an order. A field that is not in the JSON is null.</summary>
public sealed record OrderRequest(string? Customer, long? TotalCents)
{
    /// <summary>The values, or an <see cref="InvalidRequestException"/> with every field that is wrong.</summary>
    public (string Customer, long TotalCents) Validated()
    {
        List<FieldError> errors = [];
        if (TotalCents is null or <= 0)
        {
            errors.Add(new FieldError("#/totalCents", "must be a whole number above 0"));
        }

        if (string.IsNullOrWhiteSpace(Customer))
        {
            errors.Add(new FieldError("#/customer", "must not be blank"));
        }

        return errors.Count == 0 ? (Customer!, TotalCents!.Value) : throw new InvalidRequestException(errors);
    }
}
