"""How a TCP sender decides when to resend and how much to send. See README.md."""

import math


class RttEstimator:
    def __init__(self, min_rto: float = 1.0, max_rto: float = 60.0, granularity: float = 0.001):
        self.srtt: float | None = None
        self.rttvar: float | None = None
        self.rto = 1.0
        self._min, self._max, self._granularity = min_rto, max_rto, granularity

    def sample(self, rtt: float, retransmitted: bool = False) -> None:
        if retransmitted:
            return
        if self.srtt is None or self.rttvar is None:
            self.srtt, self.rttvar = rtt, rtt / 2
        else:
            self.rttvar = 0.75 * self.rttvar + 0.25 * abs(self.srtt - rtt)
            self.srtt = 0.875 * self.srtt + 0.125 * rtt
        rto = self.srtt + max(self._granularity, 4 * self.rttvar)
        self.rto = min(max(rto, self._min), self._max)

    def backoff(self) -> None:
        self.rto = min(self.rto * 2, self._max)


class CongestionWindow:
    def __init__(self, mss: int = 1460):
        self.mss = mss
        self.cwnd = 10 * mss
        self.ssthresh: float = math.inf
        self.in_recovery = False
        self._duplicates = 0

    def on_ack(self, acked: int) -> None:
        self._duplicates = 0
        if self.in_recovery:
            self.in_recovery = False
            self.cwnd = int(self.ssthresh)
        elif self.cwnd < self.ssthresh:
            self.cwnd += min(acked, self.mss)
        else:
            self.cwnd += max(1, self.mss * self.mss // self.cwnd)

    def on_duplicate_ack(self, in_flight: int) -> bool:
        if self.in_recovery:
            self.cwnd += self.mss
            return False
        self._duplicates += 1
        if self._duplicates < 3:
            return False
        self.ssthresh = max(in_flight // 2, 2 * self.mss)
        self.cwnd = int(self.ssthresh) + 3 * self.mss
        self.in_recovery = True
        return True

    def on_timeout(self, in_flight: int) -> None:
        self.ssthresh = max(in_flight // 2, 2 * self.mss)
        self.cwnd = self.mss
        self.in_recovery = False
        self._duplicates = 0


def rounds(size: int, mss: int = 1460, initial: int = 10) -> int:
    count, window = 0, initial * mss
    while size > 0:
        size -= window
        window *= 2
        count += 1
    return count


def throughput(window: int, rtt: float, bandwidth: float) -> float:
    return min(window * 8 / rtt, bandwidth)
