using Dojo.Domain;
using Dojo.Legacy;

namespace Dojo.Adapters;

/// <summary>Anti-corruption layer: turns the gradebook's strings into grades, skipping what is broken.</summary>
public sealed class GradebookTranscripts(LegacyGradebook gradebook) : ITranscripts
{
    public IReadOnlyList<Grade> Of(string studentId)
    {
        List<Grade> grades = [];
        foreach (var entry in gradebook.Transcript(studentId).Split(';'))
        {
            var parts = entry.Split(':');
            if (parts.Length == 2 && !string.IsNullOrWhiteSpace(parts[0]) && Points(parts[1].Trim()) is double points)
            {
                grades.Add(new Grade(parts[0].Trim(), points));
            }
        }
        return grades;
    }

    /// <summary>A to F, with an optional + or - worth 0.3; A+ stays 4.0 and F is always 0.0.</summary>
    private static double? Points(string letter)
    {
        if (letter.Length is < 1 or > 2)
        {
            return null;
        }
        double? baseValue = letter[0] switch
        {
            'A' => 4.0,
            'B' => 3.0,
            'C' => 2.0,
            'D' => 1.0,
            'F' => 0.0,
            _ => null,
        };
        if (baseValue is not double value || letter.Length == 1)
        {
            return baseValue;
        }
        return letter[1] switch
        {
            '+' => value == 0.0 ? 0.0 : Math.Min(4.0, value + 0.3),
            '-' => value == 0.0 ? 0.0 : value - 0.3,
            _ => null,
        };
    }
}
