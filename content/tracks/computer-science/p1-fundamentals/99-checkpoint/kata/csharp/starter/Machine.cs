namespace Dojo;

/// <summary>A toy 16-bit load-store machine with a direct-mapped data cache and a cycle count.</summary>
public static class Machine
{
    /// <summary>Splits a 16-bit instruction word into its fields.</summary>
    public static Instruction Decode(ushort word)
    {
        throw new NotImplementedException("todo write Decode()");
    }

    /// <summary>The assembly text of one instruction word.</summary>
    public static string Disassemble(ushort word)
    {
        throw new NotImplementedException("todo write Disassemble()");
    }

    /// <summary>Runs a program until halt; returns registers, memory, cycles and cache statistics.</summary>
    public static Result Run(
        IReadOnlyList<ushort> program,
        IReadOnlyDictionary<ushort, short>? memory = null,
        int cacheLines = 4,
        int lineWords = 4,
        int maxSteps = 100_000)
    {
        throw new NotImplementedException("todo write Run()");
    }
}
