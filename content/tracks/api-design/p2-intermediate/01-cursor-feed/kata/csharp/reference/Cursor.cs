using System.Buffers.Text;
using System.Globalization;
using System.Text;

namespace Dojo;

/// <summary>
/// Where a page ended: the sort key of its last event, plus the filter it was issued for. Clients
/// see it only as an opaque base64url string.
/// </summary>
public sealed record Cursor(DateTimeOffset OccurredAt, long Id, string? Type)
{
    private const string Version = "v1";

    /// <summary>True if the event comes after this cursor in newest-first order.</summary>
    public bool IsBefore(Event other) =>
        other.OccurredAt < OccurredAt || (other.OccurredAt == OccurredAt && other.Id < Id);

    public string Encode() => Base64Url.EncodeToString(
        Encoding.UTF8.GetBytes(string.Create(CultureInfo.InvariantCulture, $"{Version}|{OccurredAt:O}|{Id}|{Type}")));

    public static Cursor Decode(string encoded, string? expectedType)
    {
        if (!Base64Url.IsValid(encoded)
            || Encoding.UTF8.GetString(Base64Url.DecodeFromChars(encoded)).Split('|') is not [Version, var time, var id, var type]
            || !DateTimeOffset.TryParseExact(
                time, "O", CultureInfo.InvariantCulture, DateTimeStyles.None, out var occurredAt)
            || !long.TryParse(id, CultureInfo.InvariantCulture, out var number))
        {
            throw new InvalidCursorException("the cursor is not one this API issued");
        }

        var cursor = new Cursor(occurredAt, number, type.Length == 0 ? null : type);
        return cursor.Type == expectedType
            ? cursor
            : throw new InvalidCursorException("the cursor was issued for a different filter");
    }
}
