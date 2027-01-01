namespace Dojo;

/// <summary>Copies customer_name into customer for the rows from before the migration.</summary>
public sealed class OrderBackfill(Orders orders)
{
    private readonly Orders orders = orders;

    /// <summary>Fills up to batchSize rows, lowest ids first, and returns how many it changed.</summary>
    public int RunBatch(int batchSize)
    {
        throw new NotImplementedException("todo copy the old column into the new one");
    }

    /// <summary>How many rows still have no customer: the contract step waits for zero.</summary>
    public long Remaining()
    {
        throw new NotImplementedException("todo count the rows without a customer");
    }
}
