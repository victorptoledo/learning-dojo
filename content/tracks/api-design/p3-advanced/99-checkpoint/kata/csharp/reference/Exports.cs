using System.Collections.Concurrent;

namespace Dojo;

public sealed record ExportError(string Type, string Title, string Detail);

public sealed record Export(
    string Id, Partner Partner, string Dataset, string Format, string Status = Export.Running, string? ResultUrl = null,
    ExportError? Error = null)
{
    public const string Running = "RUNNING";
    public const string Succeeded = "SUCCEEDED";
    public const string Failed = "FAILED";
}

/// <summary>Exports as long-running operations: created running, finished by a background job.</summary>
public sealed class Exports(Exporter exporter, BackgroundJobs jobs, WebhookPublisher webhooks)
{
    private readonly ConcurrentDictionary<string, Export> exports = new();
    private int count;

    public Export Start(Partner partner, string dataset, string format)
    {
        var export = new Export($"exp_{Interlocked.Increment(ref count)}", partner, dataset, format);
        exports[export.Id] = export;
        jobs.Submit(() => FinishAsync(export));
        return export;
    }

    /// <summary>The partner's own export; someone else's is as unknown as one that does not exist.</summary>
    public Export Find(Partner partner, string id) =>
        exports.TryGetValue(id, out var export) && export.Partner.Id == partner.Id
            ? export
            : throw new ApiProblemException(404, "export-not-found", "Export not found", $"no export {id}");

    private async Task FinishAsync(Export running)
    {
        Export done;
        try
        {
            var resultUrl = await exporter.RunAsync(running.Id, running.Dataset, running.Format);
            done = running with { Status = Export.Succeeded, ResultUrl = resultUrl };
        }
        catch (ExportFailedException e)
        {
            var error = new ExportError(ApiProblems.Types + "export-failed", "Export failed", e.Message);
            done = running with { Status = Export.Failed, Error = error };
        }

        exports[done.Id] = done;
        var type = done.Status == Export.Succeeded ? "export.succeeded" : "export.failed";
        await webhooks.PublishAsync(done.Partner, type, new EventData(done.Id, done.Status, done.ResultUrl));
    }
}
