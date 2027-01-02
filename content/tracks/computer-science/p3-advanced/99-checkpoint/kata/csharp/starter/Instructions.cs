namespace Dojo;

/// <summary>A number, or the value of one of the thread's registers.</summary>
public abstract record Operand
{
    public static implicit operator Operand(int value) => new Lit(value);

    public static implicit operator Operand(string register) => new Reg(register);
}

public sealed record Lit(int Value) : Operand;

public sealed record Reg(string Name) : Operand;

public enum Comparison { Equal, NotEqual, Less, GreaterOrEqual }

/// <summary>One atomic step of a thread.</summary>
public abstract record Instr;

public sealed record Load(string Register, string Variable) : Instr;

public sealed record Store(string Variable, Operand Operand) : Instr;

public sealed record Assign(string Register, Operand Operand) : Instr;

public sealed record Add(string Register, Operand Operand) : Instr;

public sealed record Cas(string Register, string Variable, Operand Expected, Operand Replacement) : Instr;

public sealed record Lock(string Name) : Instr;

public sealed record Unlock(string Name) : Instr;

public sealed record Jump(int Target) : Instr;

public sealed record JumpIf(string Register, Comparison Comparison, Operand Operand, int Target) : Instr;

public sealed record Critical : Instr;
