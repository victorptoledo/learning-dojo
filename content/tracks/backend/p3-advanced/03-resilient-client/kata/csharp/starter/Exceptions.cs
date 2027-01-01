namespace Dojo;

/// <summary>A failure worth retrying: a timeout, a dropped connection, a 503.</summary>
public sealed class TransientException(string message) : Exception(message);

/// <summary>The circuit is open: the call was not even attempted.</summary>
public sealed class CircuitOpenException() : Exception("circuit open");
