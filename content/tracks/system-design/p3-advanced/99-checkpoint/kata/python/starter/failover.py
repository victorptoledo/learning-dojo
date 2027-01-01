from typing import NamedTuple


class Failover(NamedTuple):
    """What a failover did, and how many acknowledged writes were lost."""

    partition: int
    old_leader: str
    new_leader: str
    epoch: int
    lost_writes: int
