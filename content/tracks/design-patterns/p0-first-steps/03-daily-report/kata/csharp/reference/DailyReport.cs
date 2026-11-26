namespace Dojo;

/// <summary>Wires the pieces: asks the source for today's sales, totals them and formats them.</summary>
public class DailyReport(ISaleSource source, TimeProvider clock)
{
    /// <summary>The production wiring: the real archive and the system clock.</summary>
    public static DailyReport WithDefaults() => new(new SaleArchive(), TimeProvider.System);

    public string Render()
    {
        var today = DateOnly.FromDateTime(clock.GetLocalNow().DateTime);
        return TextReport.Format(DailyTotals.Of(today, source.SalesOn(today)));
    }
}
