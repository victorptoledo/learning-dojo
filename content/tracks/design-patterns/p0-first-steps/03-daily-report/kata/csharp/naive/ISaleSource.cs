namespace Dojo;

/// <summary>Where sales come from. A test passes a small fake.</summary>
public interface ISaleSource
{
    IReadOnlyList<Sale> SalesOn(DateOnly day);
}
