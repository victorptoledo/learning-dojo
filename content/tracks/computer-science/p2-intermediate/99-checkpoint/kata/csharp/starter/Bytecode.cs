namespace Dojo;

/// <summary>The instructions of the stack machine.</summary>
public enum Op
{
    /// <summary>Push Arg.</summary>
    Push,

    /// <summary>Push the value of variable slot Arg.</summary>
    Load,

    /// <summary>Pop a value into variable slot Arg.</summary>
    Store,

    // Pop b, pop a, push a op b.
    Add, Sub, Mul, Div, Mod,

    // Pop b, pop a, push 1 if the comparison holds, else 0.
    Lt, Le, Gt, Ge, Eq, Ne,

    /// <summary>Pop a, push -a.</summary>
    Neg,

    /// <summary>Pop a value and append it to the output.</summary>
    Print,

    /// <summary>Continue at instruction Arg.</summary>
    Jump,

    /// <summary>Pop a value; if it is 0, continue at instruction Arg.</summary>
    JumpIfZero,
}

/// <summary>One instruction; Arg is 0 for instructions that take no argument.</summary>
public readonly record struct Instr(Op Op, long Arg = 0)
{
    public override string ToString() => Op is Op.Push or Op.Load or Op.Store or Op.Jump or Op.JumpIfZero ? $"{Op} {Arg}" : $"{Op}";
}

/// <summary>A lexical, syntax or name error, with the 1-based line where it was found.</summary>
public sealed class CompileException(string message, int line) : Exception($"line {line}: {message}")
{
    public int Line { get; } = line;
}

/// <summary>The program failed while running: a division by zero, a broken stack, too many steps.</summary>
public sealed class VmException(string message) : Exception(message);
