package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class MachineTest {
    @Test
    void decode_an_addi_with_a_negative_immediate() {
        // 0110 001 000 111101: addi r1, r0, -3
        assertEquals(new Instruction(Op.ADDI, 1, 0, 0, -3), Machine.decode(0x623D));
        assertEquals("addi r1, r0, -3", Machine.disassemble(0x623D));
    }

    @Test
    void run_a_tiny_program() {
        // li r1, 5 / addi r2, r1, -3 / halt
        Result result = Machine.run(new int[] {0x7205, 0x647D, 0x0000});
        assertEquals(List.of(5, 2), result.registers().subList(1, 3));
        assertEquals(3, result.instructions());
        assertEquals(3, result.cycles());
    }
}
