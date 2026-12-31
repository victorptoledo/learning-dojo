namespace Dojo;

/// <summary>One partition changing owner.</summary>
public readonly record struct Move(int Partition, string From, string To);
