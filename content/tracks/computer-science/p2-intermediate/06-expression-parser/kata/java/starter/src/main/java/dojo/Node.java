package dojo;

import java.util.List;

/** A node of the syntax tree. */
public sealed interface Node {
    record Num(double value) implements Node {}

    record Var(String name) implements Node {}

    record Neg(Node operand) implements Node {}

    record Binary(String op, Node left, Node right) implements Node {}

    record Call(String name, List<Node> args) implements Node {}
}
