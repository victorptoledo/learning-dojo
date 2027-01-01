namespace Dojo;

public sealed class ExportFailedException(string message) : Exception(message);

/// <summary>
/// Builds the export file. Written for you. In production it takes minutes, which is why it must
/// not run inside a request; the tests count how often it runs. The invoices warehouse is offline,
/// so every invoices export fails.
/// </summary>
public sealed class Exporter
{
    private int runs;

    public int Runs => runs;

    /// <summary>Builds the file for this export and returns where it can be downloaded.</summary>
    public async Task<string> RunAsync(string exportId, string dataset, string format)
    {
        Interlocked.Increment(ref runs);
        await Task.Yield();
        return dataset == "invoices"
            ? throw new ExportFailedException("the invoices warehouse is offline")
            : $"https://files.dojo.example/exports/{exportId}.{format}";
    }
}
