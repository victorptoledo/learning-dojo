namespace Dojo.Store.Orders.Internal;

/// <summary>Remembers how heavy each order is.</summary>
public sealed class OrderStore
{
    private readonly Dictionary<string, int> weights = [];

    public void Record(string orderId, int weightGrams) => weights[orderId] = weightGrams;

    public int WeightOf(string orderId) =>
        weights.TryGetValue(orderId, out var weight) ? weight : throw new ArgumentException($"unknown order {orderId}");
}
