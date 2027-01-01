namespace Dojo;

/// <summary>Something that happened in the shop. Events can arrive late, so ids and times disagree.</summary>
public sealed record Event(long Id, string Type, string Subject, DateTimeOffset OccurredAt);
