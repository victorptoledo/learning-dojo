namespace Dojo;

/// <summary>400: the request has no Idempotency-Key header, or a blank one.</summary>
public sealed class KeyMissingException() : Exception("this operation needs an Idempotency-Key header");

/// <summary>422: the key was already used for a different request.</summary>
public sealed class KeyReusedException(string key)
    : Exception($"idempotency key {key} was already used for a different request");

/// <summary>409: the first request with this key has not finished yet.</summary>
public sealed class RequestInProgressException(string key)
    : Exception($"a request with idempotency key {key} is still being processed");
