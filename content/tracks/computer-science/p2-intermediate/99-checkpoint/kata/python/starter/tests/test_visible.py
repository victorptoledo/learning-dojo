from bytecode import Instr, Op
from compiler import compile_program
from vm import run


def test_multiplication_is_emitted_before_addition():
    assert compile_program("print 1 + 2 * 3") == [
        Instr(Op.PUSH, 1),
        Instr(Op.PUSH, 2),
        Instr(Op.PUSH, 3),
        Instr(Op.MUL),
        Instr(Op.ADD),
        Instr(Op.PRINT),
    ]


def test_a_loop_prints_its_counter():
    program = """
        let i = 0
        while i < 3 {
            print i
            i = i + 1
        }
    """
    assert run(compile_program(program)) == [0, 1, 2]
