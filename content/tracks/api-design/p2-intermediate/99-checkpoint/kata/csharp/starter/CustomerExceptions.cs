namespace Dojo;

/// <summary>A request with a field that is missing or wrong.</summary>
public sealed class InvalidRequestException(string message) : Exception(message);

public sealed class CustomerNotFoundException(long id) : Exception($"customer {id} does not exist");
