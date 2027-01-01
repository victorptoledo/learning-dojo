namespace Dojo;

/// <summary>What a client sends to withdraw money. A field that is not in the JSON is null.</summary>
public sealed record WithdrawalRequest(long? AmountCents, string? Reference)
{
    /// <summary>The values, or an <see cref="InvalidRequestException"/> with every field that is wrong.</summary>
    public (long AmountCents, string Reference) Validated()
    {
        List<FieldError> errors = [];
        if (string.IsNullOrWhiteSpace(Reference) || Reference.Length > 140)
        {
            errors.Add(new FieldError("#/reference", "must be a text of 1 to 140 characters"));
        }

        if (AmountCents is null or <= 0)
        {
            errors.Add(new FieldError("#/amountCents", "must be a whole number above 0"));
        }

        return errors.Count == 0 ? (AmountCents!.Value, Reference!) : throw new InvalidRequestException(errors);
    }
}
