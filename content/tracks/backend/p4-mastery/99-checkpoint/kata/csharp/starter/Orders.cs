using Microsoft.Data.Sqlite;

namespace Dojo;

/// <summary>An order. CustomerName is the old column, which the version in production still reads; Customer
/// is the new one, null in the rows from before the migration.</summary>
public sealed record Order(long Id, string CustomerName, string? Customer, OrderStatus Status, string? Reason);

/// <summary>The orders table: SQLite in memory. Written for you.</summary>
public sealed class Orders : IDisposable
{
    private readonly string connectionString = $"Data Source={Guid.NewGuid():N};Mode=Memory;Cache=Shared";

    /// <summary>The database lives for as long as this connection.</summary>
    private readonly SqliteConnection first;

    public Orders()
    {
        first = Open();
        using var command = first.CreateCommand();
        command.CommandText = """
            create table orders (
                id integer primary key,
                customer_name text not null,
                customer text,
                sku text not null,
                quantity integer not null,
                total_cents integer not null,
                status text not null,
                reason text
            )
            """;
        command.ExecuteNonQuery();
    }

    /// <summary>A connection for one piece of work. Dispose it after use.</summary>
    public SqliteConnection Open()
    {
        var connection = new SqliteConnection(connectionString);
        connection.Open();
        return connection;
    }

    /// <summary>Gives the id of the new order.</summary>
    public long Add(CheckoutRequest request, string customerName, string? customer, OrderStatus status)
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = """
            insert into orders (customer_name, customer, sku, quantity, total_cents, status)
            values ($customerName, $customer, $sku, $quantity, $totalCents, $status) returning id
            """;
        command.Parameters.AddWithValue("$customerName", customerName);
        command.Parameters.AddWithValue("$customer", (object?)customer ?? DBNull.Value);
        command.Parameters.AddWithValue("$sku", request.Sku);
        command.Parameters.AddWithValue("$quantity", request.Quantity);
        command.Parameters.AddWithValue("$totalCents", request.TotalCents);
        command.Parameters.AddWithValue("$status", status.ToString());
        return (long)command.ExecuteScalar()!;
    }

    public Order? Find(long id)
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = "select customer_name, customer, status, reason from orders where id = $id";
        command.Parameters.AddWithValue("$id", id);
        using var row = command.ExecuteReader();
        return row.Read()
            ? new Order(
                id,
                row.GetString(0),
                row.IsDBNull(1) ? null : row.GetString(1),
                Enum.Parse<OrderStatus>(row.GetString(2)),
                row.IsDBNull(3) ? null : row.GetString(3))
            : null;
    }

    public void SetStatus(long id, OrderStatus status, string? reason = null)
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = "update orders set status = $status, reason = $reason where id = $id";
        command.Parameters.AddWithValue("$status", status.ToString());
        command.Parameters.AddWithValue("$reason", (object?)reason ?? DBNull.Value);
        command.Parameters.AddWithValue("$id", id);
        command.ExecuteNonQuery();
    }

    public void Dispose() => first.Dispose();
}
