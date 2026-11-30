namespace Dojo;

/// <summary>Records every quote for the auditors.</summary>
public class AuditLog
{
    private readonly List<string> entries = [];

    public void Record(string entry) => entries.Add(entry);

    public IReadOnlyList<string> Entries => [.. entries];
}

/// <summary>Tells the sales team about big quotes.</summary>
public class SalesTeamMail
{
    private readonly List<string> outbox = [];

    public void Send(string text) => outbox.Add(text);

    public IReadOnlyList<string> Outbox => [.. outbox];
}
