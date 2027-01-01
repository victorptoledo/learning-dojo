namespace Dojo;

/// <summary>Copies customer_name into customer for the rows from before the migration.</summary>
public sealed class OrderBackfill(Orders orders)
{
    /// <summary>Fills up to batchSize rows, lowest ids first, and returns how many it changed.</summary>
    public int RunBatch(int batchSize)
    {
        using var connection = orders.Open();
        using var command = connection.CreateCommand();
        command.CommandText = """
            update orders set customer = customer_name
            where id in (select id from orders where customer is null order by id limit $batchSize)
            """;
        command.Parameters.AddWithValue("$batchSize", batchSize);
        return command.ExecuteNonQuery();
    }

    /// <summary>How many rows still have no customer: the contract step waits for zero.</summary>
    public long Remaining()
    {
        using var connection = orders.Open();
        using var command = connection.CreateCommand();
        command.CommandText = "select count(*) from orders where customer is null";
        return (long)command.ExecuteScalar()!;
    }
}
