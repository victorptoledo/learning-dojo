namespace Dojo;

/// <summary>Searches the statement entries of an account.</summary>
public sealed class EntrySearch(Database database)
{
    /// <summary>Up to "size" entries whose description contains "q", in the order of "sort".</summary>
    public IReadOnlyList<EntryView> Find(long accountId, string q, string sort, int size)
    {
        using var connection = database.Open();
        using var command = connection.CreateCommand();
        // TODO: all of these values come from the client.
        command.CommandText = $"""
            select id, booked_on, description, amount from entries
            where account_id = {accountId} and description like '%{q}%'
            order by {sort} limit {size}
            """;
        using var reader = command.ExecuteReader();
        List<EntryView> entries = [];
        while (reader.Read())
        {
            entries.Add(new EntryView(
                reader.GetInt64(0), reader.GetFieldValue<DateOnly>(1), reader.GetString(2), reader.GetInt64(3)));
        }

        return entries;
    }
}
