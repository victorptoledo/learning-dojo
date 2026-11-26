namespace Dojo.Legacy;

/// <summary>
/// The registrar's gradebook library, from 2006. Do not change it: other systems use it.
/// A transcript is one string such as <c>"MATH101:B+;PHYS201:C"</c>, or <c>""</c> when the
/// student has no grades. Old rows may hold empty or broken entries.
/// </summary>
public sealed class LegacyGradebook
{
    private readonly Dictionary<string, string> rows = [];

    public void Put(string studentId, string transcript) => rows[studentId] = transcript;

    public string Transcript(string studentId) => rows.GetValueOrDefault(studentId, "");
}
