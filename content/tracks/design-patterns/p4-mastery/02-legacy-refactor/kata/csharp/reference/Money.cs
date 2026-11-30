namespace Dojo;

public static class Money
{
    /// <summary>1050 -> "10.50".</summary>
    public static string Format(long cents) => $"{cents / 100}.{cents % 100:D2}";
}
