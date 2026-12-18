package dojo;

/** One cell: what was typed, its parsed formula and its value. It knows no other cell. */
final class Cell {
    final String input;
    final Expr formula;
    double value;

    Cell(String input, Expr formula) {
        this.input = input;
        this.formula = formula;
    }
}
