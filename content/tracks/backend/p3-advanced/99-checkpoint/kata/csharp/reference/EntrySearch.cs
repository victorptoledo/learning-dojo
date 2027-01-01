namespace Dojo;

/// <summary>Searches the statement entries of an account.</summary>
public sealed class EntrySearch(Database database)
{
    private static readonly Dictionary<string, string> OrderBy = new()
    {
        ["bookedOn"] = "booked_on",
        ["-bookedOn"] = "booked_on desc",
        ["amount"] = "amount",
        ["-amount"] = "amount desc",
    };

    /// <summary>Up to "size" entries whose description contains "q", in the order of "sort".</summary>
    public IReadOnlyList<EntryView> Find(long accountId, string q, string sort, int size)
    {
        if (!OrderBy.TryGetValue(sort, out var orderBy))
        {
            throw StatementsException.BadRequest($"sort must be one of {string.Join(", ", OrderBy.Keys)}");
        }

        if (size is < 1 or > 100)
        {
            throw StatementsException.BadRequest("size must be from 1 to 100");
        }

        using var connection = database.Open();
        using var command = connection.CreateCommand();
        command.CommandText = $"""
            select id, booked_on, description, amount from entries
            where account_id = $account and lower(description) like lower($pattern) escape '\'
            order by {orderBy}, id limit $size
            """;
        command.Parameters.AddWithValue("$account", accountId);
        command.Parameters.AddWithValue("$pattern", $"%{EscapeLike(q)}%");
        command.Parameters.AddWithValue("$size", size);
        using var reader = command.ExecuteReader();
        List<EntryView> entries = [];
        while (reader.Read())
        {
            entries.Add(new EntryView(
                reader.GetInt64(0), reader.GetFieldValue<DateOnly>(1), reader.GetString(2), reader.GetInt64(3)));
        }

        return entries;
    }

    /// <summary>A % or _ typed by the user is a character to find, not a wildcard.</summary>
    private static string EscapeLike(string text) =>
        text.Replace(@"\", @"\\").Replace("%", @"\%").Replace("_", @"\_");
}
