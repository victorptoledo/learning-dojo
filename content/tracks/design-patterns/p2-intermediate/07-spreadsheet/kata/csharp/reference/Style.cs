namespace Dojo;

/// <summary>Intrinsic, immutable state shared by every cell that looks the same (Flyweight).</summary>
public sealed record Style(bool Bold, string Color);

/// <summary>The flyweight factory: one Style instance per distinct look.</summary>
internal sealed class Styles
{
    private readonly Dictionary<Style, Style> pool = new();

    public Styles() => Plain = Of(false, "black");

    public Style Plain { get; }

    public int Count => pool.Count;

    public Style Of(bool bold, string color)
    {
        var key = new Style(bold, color);
        if (!pool.TryGetValue(key, out var shared))
        {
            shared = key;
            pool[key] = shared;
        }
        return shared;
    }
}
