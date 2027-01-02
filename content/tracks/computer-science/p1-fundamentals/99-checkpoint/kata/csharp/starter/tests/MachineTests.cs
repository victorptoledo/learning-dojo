using Xunit;

namespace Dojo.Tests;

public class MachineTests
{
    [Fact]
    public void Decode_an_addi_with_a_negative_immediate()
    {
        // 0110 001 000 111101: addi r1, r0, -3
        Assert.Equal(new Instruction(Op.Addi, Rd: 1, Rs: 0, Imm: -3), Machine.Decode(0x623D));
        Assert.Equal("addi r1, r0, -3", Machine.Disassemble(0x623D));
    }

    [Fact]
    public void Run_a_tiny_program()
    {
        // li r1, 5 / addi r2, r1, -3 / halt
        var result = Machine.Run([0x7205, 0x647D, 0x0000]);
        Assert.Equal([0, 5, 2, 0, 0, 0, 0, 0], result.Registers);
        Assert.Equal((3, 3), (result.Instructions, result.Cycles));
    }
}
