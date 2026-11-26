namespace Dojo;

/// <summary>
/// A way to reach a user. The type code became a closed hierarchy: the constructor is private,
/// so only the three nested records can derive from it, and each owns its format, its price
/// and whether it waits for quiet hours.
/// </summary>
public abstract record Channel
{
    private Channel() { }

    public abstract string Format(string user, string text);

    public abstract long CostCents();

    public abstract bool WaitsForQuietHours();

    public static Channel Parse(string name) => name switch
    {
        "email" => new Email(),
        "sms" => new Sms(),
        "push" => new Push(),
        _ => throw new ArgumentException($"unknown channel: {name}"),
    };

    public sealed record Email : Channel
    {
        public override string Format(string user, string text) => $"EMAIL {user}: {text}";

        public override long CostCents() => 0;

        public override bool WaitsForQuietHours() => false;
    }

    public sealed record Sms : Channel
    {
        private const int MaxLength = 160;

        public override string Format(string user, string text) =>
            $"SMS {user}: {(text.Length <= MaxLength ? text : text[..(MaxLength - 3)] + "...")}";

        public override long CostCents() => 5;

        public override bool WaitsForQuietHours() => true;
    }

    public sealed record Push : Channel
    {
        private const int TitleLength = 40;

        public override string Format(string user, string text) => $"PUSH {user}: {text[..Math.Min(TitleLength, text.Length)]}";

        public override long CostCents() => 1;

        public override bool WaitsForQuietHours() => true;
    }
}
