namespace Dojo.Rentals.Booking.Domain;

/// <summary>Port: where booking finds its customers.</summary>
public interface ICustomerDirectory
{
    Customer? Find(string customerId);
}
