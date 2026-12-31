TABLE = "Votes"


def vote(client, poll: str, voter: str, option: str) -> bool:
    raise NotImplementedError("todo: a conditional put, then an atomic counter")


def results(client, poll: str) -> dict[str, int]:
    raise NotImplementedError("todo: one query over the COUNT# items")
