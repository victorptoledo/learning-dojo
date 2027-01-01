namespace Dojo;

/// <summary>Pointer is a JSON pointer to the field, such as #/customer.</summary>
public sealed record FieldError(string Pointer, string Detail);

/// <summary>A request with fields that are missing or wrong.</summary>
public sealed class InvalidRequestException(IReadOnlyList<FieldError> errors) : Exception("invalid request")
{
    public IReadOnlyList<FieldError> Errors => errors;
}

public sealed class OrderNotFoundException(long id) : Exception($"order {id} does not exist");

public sealed class OrderNotCancellableException(long id, OrderStatus status)
    : Exception($"order {id} is {status.ToString().ToUpperInvariant()} and can no longer be cancelled");

/// <summary>A query parameter with a value the API does not accept.</summary>
public sealed class InvalidParameterException(string parameter, string message) : Exception(message)
{
    public string Parameter => parameter;
}
