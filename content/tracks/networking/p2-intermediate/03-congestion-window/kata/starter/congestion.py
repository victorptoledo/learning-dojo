"""How a TCP sender decides when to resend and how much to send. See README.md."""

import math


class RttEstimator:
    def __init__(self, min_rto: float = 1.0, max_rto: float = 60.0, granularity: float = 0.001):
        self.srtt: float | None = None
        self.rttvar: float | None = None
        self.rto = 1.0
        self._min, self._max, self._granularity = min_rto, max_rto, granularity

    def sample(self, rtt: float, retransmitted: bool = False) -> None:
        raise NotImplementedError("todo: update srtt, rttvar and rto")

    def backoff(self) -> None:
        raise NotImplementedError("todo: double the timeout, up to the maximum")


class CongestionWindow:
    def __init__(self, mss: int = 1460):
        self.mss = mss
        self.cwnd = 10 * mss
        self.ssthresh: float = math.inf
        self.in_recovery = False
        self._duplicates = 0

    def on_ack(self, acked: int) -> None:
        raise NotImplementedError("todo: grow the window, or leave recovery")

    def on_duplicate_ack(self, in_flight: int) -> bool:
        raise NotImplementedError("todo: count duplicates and start fast retransmit at the third")

    def on_timeout(self, in_flight: int) -> None:
        raise NotImplementedError("todo: start again from one segment")


def rounds(size: int, mss: int = 1460, initial: int = 10) -> int:
    raise NotImplementedError("todo: count the round trips of slow start")


def throughput(window: int, rtt: float, bandwidth: float) -> float:
    raise NotImplementedError("todo: apply the window limit and the link limit")
