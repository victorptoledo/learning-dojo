using Dojo.Travel.Domain;
using Xunit;

namespace Dojo.Tests;

public class TripAggregateGradingTest
{
    private static readonly TripId Id = new("t-1");

    private static Trip NewTrip(params Leg[] legs) => new(Id, "Ada", legs);

    [Fact]
    public void ATripIdIsNeverBlank()
    {
        Assert.ThrowsAny<ArgumentException>(() => new TripId(" "));
        Assert.Equal(new TripId("a"), new TripId("a"));
    }

    [Fact]
    public void ARequestNeedsATravellerAndDistinctLegs()
    {
        Assert.ThrowsAny<ArgumentException>(() => new Trip(Id, " ", [Leg.Car]));
        Assert.ThrowsAny<ArgumentException>(() => NewTrip());
        Assert.ThrowsAny<ArgumentException>(() => NewTrip(Leg.Car, Leg.Car));
    }

    [Fact]
    public void ANewTripIsPendingAndWaitsForItsFirstLeg()
    {
        var trip = NewTrip(Leg.Hotel, Leg.Flight);
        Assert.Equal((Id, "Ada", TripStatus.Pending), (trip.Id, trip.Traveller, trip.Status));
        Assert.Equal([Leg.Hotel, Leg.Flight], trip.Legs);
        Assert.Equal(Leg.Hotel, trip.NextLeg);
        Assert.Null(trip.Confirmation(Leg.Hotel));
        Assert.Empty(trip.PullEvents());
    }

    [Fact]
    public void TheRequestedLegsCannotBeChangedFromOutside()
    {
        List<Leg> legs = [Leg.Flight];
        var trip = new Trip(Id, "Ada", legs);
        legs.Add(Leg.Car);
        Assert.Equal([Leg.Flight], trip.Legs);
        if (trip.Legs is IList<Leg> { IsReadOnly: false } handedOut)
        {
            handedOut[0] = Leg.Hotel;
        }

        Assert.Equal([Leg.Flight], trip.Legs);
    }

    [Fact]
    public void ReservingTheLastLegConfirmsTheTripOnce()
    {
        var trip = NewTrip(Leg.Flight, Leg.Car);
        trip.Reserved(Leg.Flight, "FL-1");
        Assert.Equal(Leg.Car, trip.NextLeg);
        Assert.Empty(trip.PullEvents());
        trip.Reserved(Leg.Car, "CR-7");
        Assert.Equal(TripStatus.Confirmed, trip.Status);
        Assert.Equal("CR-7", trip.Confirmation(Leg.Car));
        Assert.Null(trip.NextLeg);
        Assert.Equal([new TripConfirmed(Id)], trip.PullEvents());
        Assert.Empty(trip.PullEvents());
    }

    [Fact]
    public void OnlyTheNextLegCanBeReservedAndARefusalChangesNothing()
    {
        var trip = NewTrip(Leg.Flight, Leg.Hotel, Leg.Car);
        var wrong = Assert.Throws<InvalidOperationException>(() => trip.Reserved(Leg.Hotel, "HT-1"));
        Assert.Equal("expected Flight, got Hotel", wrong.Message);
        Assert.ThrowsAny<ArgumentException>(() => trip.Reserved(Leg.Flight, " "));
        Assert.Null(trip.Confirmation(Leg.Hotel));
        Assert.Null(trip.Confirmation(Leg.Flight));
        Assert.Equal(Leg.Flight, trip.NextLeg);
        Assert.Equal(TripStatus.Pending, trip.Status);
    }

    [Fact]
    public void CancellingReturnsTheReservedLegsLatestFirst()
    {
        var trip = NewTrip(Leg.Flight, Leg.Hotel, Leg.Car);
        trip.Reserved(Leg.Flight, "FL-1");
        trip.Reserved(Leg.Hotel, "HT-2");
        Assert.Equal([Leg.Hotel, Leg.Flight], trip.Cancel("changed plans"));
        Assert.Equal(TripStatus.Cancelled, trip.Status);
        Assert.Null(trip.NextLeg);
        Assert.Equal([new TripCancelled(Id, "changed plans")], trip.PullEvents());
    }

    [Fact]
    public void OnlyAPendingTripAcceptsCommands()
    {
        var confirmed = NewTrip(Leg.Car);
        confirmed.Reserved(Leg.Car, "CR-1");
        var late = Assert.Throws<InvalidOperationException>(() => confirmed.Cancel("too late"));
        Assert.Equal("trip is Confirmed", late.Message);
        var cancelled = NewTrip(Leg.Flight);
        Assert.Empty(cancelled.Cancel("sick"));
        cancelled.PullEvents();
        Assert.Throws<InvalidOperationException>(() => cancelled.Reserved(Leg.Flight, "FL-1"));
        Assert.Throws<InvalidOperationException>(() => cancelled.Cancel("twice"));
        Assert.Empty(cancelled.PullEvents());
    }

    [Fact]
    public void ACancellationNeedsAReason()
    {
        var trip = NewTrip(Leg.Flight);
        Assert.ThrowsAny<ArgumentException>(() => trip.Cancel(" "));
        Assert.Equal(TripStatus.Pending, trip.Status);
    }
}
