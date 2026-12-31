using Dojo.Legacy;

namespace Dojo.Shop.Reports;

/// <summary>
/// Prices the catalogue at guest prices for the monthly report. It still calls the legacy engine:
/// migrating it is next quarter's work, so it stays in the fitness baseline. Do not change it.
/// </summary>
public sealed class SalesReport
{
    private readonly PriceEngine engine = new();

    public long GuestPriceCents(string categoryCode, long unitPriceCents, int quantity) =>
        engine.Calc(categoryCode, unitPriceCents, quantity, "G");
}
