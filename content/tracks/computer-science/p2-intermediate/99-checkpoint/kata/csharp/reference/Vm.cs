namespace Dojo;

/// <summary>Runs stack-machine bytecode and returns what it printed.</summary>
public static class Vm
{
    public static IReadOnlyList<long> Run(IReadOnlyList<Instr> code, long maxSteps = 100_000_000)
    {
        var stack = new Stack<long>();
        var slots = new Dictionary<long, long>();
        var output = new List<long>();
        long pc = 0;
        for (long steps = 0; pc != code.Count; steps++)
        {
            if (pc < 0 || pc > code.Count)
            {
                throw new VmException($"jump outside the program: {pc}");
            }
            if (steps == maxSteps)
            {
                throw new VmException($"no end after {maxSteps} instructions");
            }
            var (op, arg) = code[(int)pc++];
            switch (op)
            {
                case Op.Push:
                    stack.Push(arg);
                    break;
                case Op.Load:
                    stack.Push(slots.GetValueOrDefault(arg));
                    break;
                case Op.Store:
                    slots[arg] = Pop();
                    break;
                case Op.Neg:
                    stack.Push(-Pop());
                    break;
                case Op.Print:
                    output.Add(Pop());
                    break;
                case Op.Jump:
                    pc = arg;
                    break;
                case Op.JumpIfZero:
                    pc = Pop() == 0 ? arg : pc;
                    break;
                default:
                    var b = Pop();
                    stack.Push(Calculate(op, Pop(), b));
                    break;
            }
        }
        return output;

        long Pop() => stack.TryPop(out var value) ? value : throw new VmException("the stack is empty");
    }

    private static long Calculate(Op op, long a, long b) => op switch
    {
        Op.Add => a + b,
        Op.Sub => a - b,
        Op.Mul => a * b,
        Op.Div or Op.Mod when b == 0 => throw new VmException("division by zero"),
        // long.MinValue / -1 throws, and -a wraps
        Op.Div => b == -1 ? -a : a / b,
        Op.Mod => b == -1 ? 0 : a % b,
        Op.Lt => a < b ? 1 : 0,
        Op.Le => a <= b ? 1 : 0,
        Op.Gt => a > b ? 1 : 0,
        Op.Ge => a >= b ? 1 : 0,
        Op.Eq => a == b ? 1 : 0,
        Op.Ne => a != b ? 1 : 0,
        _ => throw new VmException($"unknown instruction {op}"),
    };
}
