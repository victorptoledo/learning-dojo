using Dojo.Domain;

namespace Dojo.Adapters;

/// <summary>Driven adapter: prints transfers, as the old code did.</summary>
public sealed class ConsoleTransferLog : ITransferLog
{
    public void Record(Transfer transfer) =>
        Console.WriteLine($"transferred {transfer.DebitedCents} from {transfer.From} to {transfer.To}");
}
