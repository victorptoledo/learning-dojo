namespace Dojo;

/// <summary>A notification: the channel to use ("sms", "email" ...), the recipient and the text.</summary>
public sealed record Message(string Channel, string To, string Text);

/// <summary>A channel could not deliver a message.</summary>
public class DeliveryException(string message) : Exception(message);
