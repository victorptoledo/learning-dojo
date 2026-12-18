from formula import Expr


class Cell:
    """One cell: what was typed, its parsed formula and its value. It knows no other cell."""

    def __init__(self, text: str, formula: Expr) -> None:
        self.text = text
        self.formula = formula
        self.value = 0.0
