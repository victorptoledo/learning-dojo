using Dojo.Travel.Application;
using Dojo.Travel.Domain;
using Dojo.Travel.Messaging;
using Dojo.Travel;
using Xunit;

namespace Dojo.Tests;

public class TripSagaTest
{
    private readonly List<SupplierCommand> sent = [];
    private readonly List<TripEvent> events = [];
    private readonly List<string> dead = [];
    private readonly TripBookingSaga saga;

    public TripSagaTest() => saga = App.Create(
        sent.Add, events.Add, (reply, reason) => dead.Add($"{reply.MessageId}: {reason}"));

    [Fact]
    public void ItReservesEveryLegInTurnAndConfirms()
    {
        saga.Start("t1", "Ada", Leg.Flight, Leg.Hotel);
        saga.Handle(new SupplierReply("m1", "t1", Leg.Flight, true, "FL-9"));
        saga.Handle(new SupplierReply("m2", "t1", Leg.Hotel, true, "HT-4"));
        SupplierCommand[] expected =
        [
            new(SupplierAction.Reserve, "t1", Leg.Flight),
            new(SupplierAction.Reserve, "t1", Leg.Hotel),
        ];
        Assert.Equal(expected, sent);
        Assert.Equal([new TripConfirmed(new TripId("t1"))], events);
    }

    [Fact]
    public void ARefusalReleasesWhatWasReserved()
    {
        saga.Start("t2", "Grace", Leg.Flight, Leg.Hotel, Leg.Car);
        saga.Handle(new SupplierReply("m1", "t2", Leg.Flight, true, "FL-1"));
        saga.Handle(new SupplierReply("m2", "t2", Leg.Hotel, false, "fully booked"));
        Assert.Equal(new SupplierCommand(SupplierAction.Release, "t2", Leg.Flight), sent[^1]);
        Assert.Equal([new TripCancelled(new TripId("t2"), "Hotel refused: fully booked")], events);
    }

    [Fact]
    public void ARepeatedReplyIsIgnored()
    {
        var flight = new SupplierReply("m1", "t3", Leg.Flight, true, "FL-2");
        saga.Start("t3", "Linus", Leg.Flight, Leg.Car);
        saga.Handle(flight);
        saga.Handle(flight);
        Assert.Equal(2, sent.Count);
        Assert.Empty(dead);
    }
}
