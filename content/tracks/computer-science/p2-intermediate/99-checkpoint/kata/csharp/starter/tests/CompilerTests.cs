using Xunit;

namespace Dojo.Tests;

public class CompilerTests
{
    [Fact]
    public void Multiplication_is_emitted_before_addition() =>
        Assert.Equal<Instr>(
            [new(Op.Push, 1), new(Op.Push, 2), new(Op.Push, 3), new(Op.Mul), new(Op.Add), new(Op.Print)],
            Compiler.Compile("print 1 + 2 * 3"));

    [Fact]
    public void A_loop_prints_its_counter()
    {
        var program = """
            let i = 0
            while i < 3 {
                print i
                i = i + 1
            }
            """;
        Assert.Equal([0L, 1L, 2L], Vm.Run(Compiler.Compile(program)));
    }
}
