using Dojo.Travel.Adapters;
using Dojo.Travel.Application;
using Dojo.Travel.Domain;
using Dojo.Travel.Messaging;

namespace Dojo.Travel;

/// <summary>The composition root.</summary>
public static class App
{
    public static TripBookingSaga Create(CommandBus bus, Action<TripEvent> publish, DeadLetterChannel deadLetters) =>
        new(new InMemoryTrips(), bus, publish, deadLetters);
}
