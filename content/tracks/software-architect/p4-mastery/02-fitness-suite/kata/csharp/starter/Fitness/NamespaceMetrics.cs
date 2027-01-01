namespace Dojo.Fitness;

/// <summary>The metrics of one namespace. Do not change it.</summary>
public sealed record NamespaceMetrics(
    string Namespace, int Afferent, int Efferent, double Instability, double Abstractness, double Distance);
