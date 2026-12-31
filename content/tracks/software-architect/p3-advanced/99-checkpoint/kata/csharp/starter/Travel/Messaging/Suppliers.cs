using Dojo.Travel.Domain;

namespace Dojo.Travel.Messaging;

// The messages to and from the suppliers. Do not change them.

public enum SupplierAction
{
    Reserve,
    Release,
}

/// <summary>A command to one supplier: reserve or release the trip's leg.</summary>
public sealed record SupplierCommand(SupplierAction Action, string TripId, Leg Leg);

/// <summary>
/// A supplier's answer to a reserve command, delivered at least once: the same message (same
/// MessageId) can arrive twice. Detail is the confirmation code when Reserved is true, and the
/// reason otherwise.
/// </summary>
public sealed record SupplierReply(string MessageId, string TripId, Leg Leg, bool Reserved, string Detail);

/// <summary>The channel to the suppliers.</summary>
public delegate void CommandBus(SupplierCommand command);

/// <summary>Where replies that cannot be processed go, so a person can look at them.</summary>
public delegate void DeadLetterChannel(SupplierReply reply, string reason);
