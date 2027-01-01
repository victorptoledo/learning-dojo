using Dojo.Travel.Adapters;
using Dojo.Travel.Application;
using Dojo.Travel.Messaging;

namespace Dojo.Travel;

/// <summary>The composition root.</summary>
public static class App
{
    public static TripBookingSaga Create(CommandBus bus) => new(new InMemoryTrips(), bus);
}
