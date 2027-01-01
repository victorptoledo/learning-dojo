using Dojo.Travel.Adapters;
using Dojo.Travel.Application;
using Dojo.Travel.Domain;
using Dojo.Travel.Messaging;
using Xunit;

namespace Dojo.Tests;

public class TripSagaGradingTest
{
    private readonly List<string> sent = [];
    private readonly List<TripEvent> events = [];
    private readonly List<string> dead = [];
    private readonly InMemoryTrips trips = new();
    private readonly TripBookingSaga saga;

    public TripSagaGradingTest() => saga = new TripBookingSaga(
        trips,
        command => sent.Add($"{command.Action} {command.TripId} {command.Leg}"),
        events.Add,
        (reply, reason) => dead.Add($"{reply.MessageId}: {reason}"));

    private void Reserved(string messageId, Leg leg, string code, string trip = "t1") =>
        saga.Handle(new SupplierReply(messageId, trip, leg, true, code));

    private void Refused(string messageId, Leg leg, string reason, string trip = "t1") =>
        saga.Handle(new SupplierReply(messageId, trip, leg, false, reason));

    private void StartAll() => saga.Start("t1", "Ada", Leg.Flight, Leg.Hotel, Leg.Car);

    private Trip? Find(string id) => trips.Find(new TripId(id));

    private static TripCancelled Cancelled(string id, string reason) => new(new TripId(id), reason);

    [Fact]
    public void StartSavesThePendingTripAndAsksForTheFirstLeg()
    {
        Assert.Equal(new TripId("t1"), saga.Start("t1", "Ada", Leg.Hotel, Leg.Car));
        Assert.Equal(TripStatus.Pending, Find("t1")?.Status);
        Assert.Equal(["Reserve t1 Hotel"], sent);
        Assert.Empty(events);
    }

    [Fact]
    public void StartRefusesATripThatExistsOrIsInvalid()
    {
        saga.Start("t1", "Ada", Leg.Car);
        var twice = Assert.ThrowsAny<ArgumentException>(() => saga.Start("t1", "Grace", Leg.Flight));
        Assert.Equal("trip exists: t1", twice.Message);
        Assert.ThrowsAny<ArgumentException>(() => saga.Start("t2", "Grace"));
        Assert.Equal(["Reserve t1 Car"], sent);
        Assert.Null(Find("t2"));
    }

    [Fact]
    public void TheHappyPathReservesInOrderAndConfirmsOnce()
    {
        StartAll();
        Reserved("m1", Leg.Flight, "FL-1");
        Reserved("m2", Leg.Hotel, "HT-2");
        Reserved("m3", Leg.Car, "CR-3");
        Assert.Equal(["Reserve t1 Flight", "Reserve t1 Hotel", "Reserve t1 Car"], sent);
        Assert.Equal([new TripConfirmed(new TripId("t1"))], events);
        Assert.Equal("HT-2", Find("t1")?.Confirmation(Leg.Hotel));
    }

    [Fact]
    public void ARefusedFirstLegCancelsWithoutReleases()
    {
        StartAll();
        Refused("m1", Leg.Flight, "no seats");
        Assert.Equal(["Reserve t1 Flight"], sent);
        Assert.Equal([Cancelled("t1", "Flight refused: no seats")], events);
        Assert.Equal(TripStatus.Cancelled, Find("t1")?.Status);
    }

    [Fact]
    public void ARefusedLastLegReleasesTheOthersLatestFirst()
    {
        StartAll();
        Reserved("m1", Leg.Flight, "FL-1");
        Reserved("m2", Leg.Hotel, "HT-2");
        Refused("m3", Leg.Car, "no cars");
        Assert.Equal(["Release t1 Hotel", "Release t1 Flight"], sent.Skip(3));
        Assert.Equal([Cancelled("t1", "Car refused: no cars")], events);
    }

    [Fact]
    public void RepeatedRepliesAreProcessedOnce()
    {
        StartAll();
        Reserved("m1", Leg.Flight, "FL-1");
        Reserved("m1", Leg.Flight, "FL-1");
        Assert.Equal(["Reserve t1 Flight", "Reserve t1 Hotel"], sent);
        Refused("m2", Leg.Hotel, "full");
        Refused("m2", Leg.Hotel, "full");
        Assert.Equal(["Release t1 Flight"], sent.Skip(2));
        Assert.Single(events);
        Assert.Empty(dead);
    }

    [Fact]
    public void AReplyForAnUnknownTripIsDeadLetteredOnce()
    {
        Reserved("m9", Leg.Flight, "FL-1", "ghost");
        Reserved("m9", Leg.Flight, "FL-1", "ghost");
        Assert.Equal(["m9: unknown trip"], dead);
        Assert.Empty(sent);
    }

    [Fact]
    public void AReplyForTheWrongLegIsDeadLetteredAndChangesNothing()
    {
        StartAll();
        Reserved("m1", Leg.Car, "CR-1");
        Refused("m2", Leg.Hotel, "full");
        Assert.Equal(["m1: unexpected reply for Car", "m2: unexpected reply for Hotel"], dead);
        Assert.Equal(["Reserve t1 Flight"], sent);
        Assert.Equal(Leg.Flight, Find("t1")?.NextLeg);
        Assert.Empty(events);
    }

    [Fact]
    public void AReplyForAConfirmedTripIsDeadLettered()
    {
        saga.Start("t1", "Ada", Leg.Car);
        Reserved("m1", Leg.Car, "CR-1");
        Reserved("m2", Leg.Car, "CR-2");
        Assert.Equal(["m2: trip is confirmed"], dead);
        Assert.Equal(["Reserve t1 Car"], sent);
    }

    [Fact]
    public void AReservationThatArrivesAfterTheCancellationIsReleased()
    {
        StartAll();
        Reserved("m1", Leg.Flight, "FL-1");
        saga.Cancel("t1", "changed plans");
        Assert.Equal(["Release t1 Flight"], sent.Skip(2));
        Reserved("m2", Leg.Hotel, "HT-2");
        Assert.Equal(["Release t1 Hotel"], sent.Skip(3));
        Assert.Equal([Cancelled("t1", "changed plans")], events);
        Assert.Empty(dead);
    }

    [Fact]
    public void ALateRefusalOrAnAlreadyReleasedLegDoesNothing()
    {
        StartAll();
        Reserved("m1", Leg.Flight, "FL-1");
        saga.Cancel("t1", "changed plans");
        var before = sent.Count;
        Refused("m2", Leg.Hotel, "full");
        Reserved("m3", Leg.Flight, "FL-1");
        Assert.Equal(before, sent.Count);
        Assert.Empty(dead);
    }

    [Fact]
    public void CancellingAnUnknownOrConfirmedTripIsRefused()
    {
        var unknown = Assert.ThrowsAny<ArgumentException>(() => saga.Cancel("nope", "x"));
        Assert.Equal("unknown trip nope", unknown.Message);
        saga.Start("t1", "Ada", Leg.Car);
        Reserved("m1", Leg.Car, "CR-1");
        Assert.Throws<InvalidOperationException>(() => saga.Cancel("t1", "too late"));
        Assert.Equal(["Reserve t1 Car"], sent);
        Assert.Single(events);
    }

    [Fact]
    public void TripsAreIndependent()
    {
        saga.Start("a", "Ada", Leg.Flight, Leg.Car);
        saga.Start("b", "Bob", Leg.Flight, Leg.Car);
        Reserved("m1", Leg.Flight, "FL-1", "a");
        Refused("m2", Leg.Flight, "no seats", "b");
        Reserved("m3", Leg.Car, "CR-1", "a");
        Assert.Equal(TripStatus.Confirmed, Find("a")?.Status);
        Assert.Equal(TripStatus.Cancelled, Find("b")?.Status);
        TripEvent[] expected = [Cancelled("b", "Flight refused: no seats"), new TripConfirmed(new TripId("a"))];
        Assert.Equal(expected, events);
    }
}
