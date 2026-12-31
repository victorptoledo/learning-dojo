namespace Dojo;

/// <summary>Adds Delta to every position of [Lo, Hi).</summary>
public readonly record struct Update(int Lo, int Hi, int Delta);
