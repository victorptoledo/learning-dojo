namespace Dojo.Domain;

/// <summary>The account cannot pay this much.</summary>
public class InsufficientFundsException(string message) : Exception(message);

/// <summary>No exchange rate is known for a pair of currencies.</summary>
public class RateUnavailableException(string message) : Exception(message);
