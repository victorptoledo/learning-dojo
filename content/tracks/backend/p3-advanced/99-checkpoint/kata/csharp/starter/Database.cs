using Microsoft.Data.Sqlite;

namespace Dojo;

/// <summary>The database that every instance of the API shares: SQLite in memory. Written for you.</summary>
public sealed class Database : IDisposable
{
    private readonly string connectionString = $"Data Source={Guid.NewGuid():N};Mode=Memory;Cache=Shared";

    /// <summary>The database lives for as long as this connection.</summary>
    private readonly SqliteConnection first;

    public Database()
    {
        first = Open();
        using var command = first.CreateCommand();
        command.CommandText = """
            create table accounts (
                id integer primary key, owner text not null, nickname text not null, currency text not null,
                balance_cents integer not null, overdraft_limit_cents integer not null
            );
            create table entries (
                id integer primary key, account_id integer not null references accounts,
                booked_on text not null, description text not null, amount integer not null
            );
            create table last_rates (pair text primary key, rate text not null);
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

    /// <summary>Gives the id of the new account.</summary>
    public long AddAccount(
        string owner, string nickname, string currency, long balanceCents, long overdraftLimitCents = 0) =>
        Run(
            """
            insert into accounts (owner, nickname, currency, balance_cents, overdraft_limit_cents)
            values ($owner, $nickname, $currency, $balance, $overdraft) returning id
            """,
            row => row.GetInt64(0),
            ("$owner", owner),
            ("$nickname", nickname),
            ("$currency", currency),
            ("$balance", balanceCents),
            ("$overdraft", overdraftLimitCents));

    public Account? FindAccount(long id) =>
        Run(
            """
            select id, owner, nickname, currency, balance_cents, overdraft_limit_cents
            from accounts where id = $id
            """,
            row => new Account(
                row.GetInt64(0), row.GetString(1), row.GetString(2), row.GetString(3), row.GetInt64(4), row.GetInt64(5)),
            ("$id", id));

    public void RenameAccount(long id, string nickname) =>
        Run(
            "update accounts set nickname = $nickname where id = $id returning id",
            row => row.GetInt64(0),
            ("$nickname", nickname),
            ("$id", id));

    public void AddEntry(long accountId, string bookedOn, string description, long amount) =>
        Run(
            """
            insert into entries (account_id, booked_on, description, amount)
            values ($account, $bookedOn, $description, $amount) returning id
            """,
            row => row.GetInt64(0),
            ("$account", accountId),
            ("$bookedOn", bookedOn),
            ("$description", description),
            ("$amount", amount));

    /// <summary>Keeps the last rate of a pair such as "USD:EUR".</summary>
    public void SaveRate(string pair, decimal rate) =>
        Run(
            "replace into last_rates values ($pair, $rate) returning pair",
            row => row.GetString(0),
            ("$pair", pair),
            ("$rate", rate));

    public decimal? LastRate(string pair) =>
        Run("select rate from last_rates where pair = $pair", row => (decimal?)row.GetDecimal(0), ("$pair", pair));

    public void Dispose() => first.Dispose();

    /// <summary>Runs one statement and maps its first row.</summary>
    private T? Run<T>(string sql, Func<SqliteDataReader, T> map, params (string Name, object Value)[] parameters)
    {
        using var connection = Open();
        using var command = connection.CreateCommand();
        command.CommandText = sql;
        foreach (var (name, value) in parameters)
        {
            command.Parameters.AddWithValue(name, value);
        }

        using var reader = command.ExecuteReader();
        return reader.Read() ? map(reader) : default;
    }
}
