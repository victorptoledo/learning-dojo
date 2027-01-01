namespace Dojo;

/// <summary>Pointer is a JSON pointer to the field, such as #/amountCents.</summary>
public sealed record FieldError(string Pointer, string Detail);

/// <summary>A request with fields that are missing or wrong.</summary>
public sealed class InvalidRequestException(IReadOnlyList<FieldError> errors) : Exception("invalid request")
{
    public IReadOnlyList<FieldError> Errors => errors;
}

public sealed class AccountNotFoundException(string accountId) : Exception($"account {accountId} does not exist");

public sealed class AccountFrozenException(string accountId) : Exception($"account {accountId} is frozen");

public sealed class InsufficientFundsException(long balanceCents, long requestedCents)
    : Exception($"balance {balanceCents} is less than the {requestedCents} requested")
{
    public long BalanceCents => balanceCents;

    public long RequestedCents => requestedCents;
}
