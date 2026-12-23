"""The path of an alert from a rule to a person. Every method gets the time as `now`. See README.md."""


class Evaluator:
    """Turns the results of rules into alerts that are pending, firing or resolved."""

    def __init__(self, rules):
        self.rules = rules

    def evaluate(self, results, now):
        """The alerts after this evaluation, sorted by their labels."""
        raise NotImplementedError("todo: write evaluate")
