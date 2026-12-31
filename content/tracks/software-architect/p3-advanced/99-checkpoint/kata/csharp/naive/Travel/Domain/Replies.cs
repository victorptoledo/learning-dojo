using Dojo.Travel.Messaging;

namespace Dojo.Travel.Domain;

public static class Replies
{
    /// <summary>Records a supplier's reservation on the trip.</summary>
    public static void Apply(this Trip trip, SupplierReply reply)
    {
        if (reply.Reserved)
        {
            trip.Reserved(reply.Leg, reply.Detail);
        }
    }
}
