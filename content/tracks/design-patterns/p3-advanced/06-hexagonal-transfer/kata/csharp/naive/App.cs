using Dojo.Adapters;
using Dojo.Domain;
using Dojo.Legacy;

namespace Dojo;

/// <summary>The composition root: the only place that knows both the domain and the adapters.</summary>
public static class App
{
    public static TransferService TransferService(InMemoryBank bank, LegacyFxFeed feed) =>
        new(bank, new LegacyFxRates(feed), bank, new ConsoleTransferLog());
}
