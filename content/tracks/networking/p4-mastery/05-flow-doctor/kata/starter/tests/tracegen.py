"""Writes tcpdump lines for one connection, keeping track of sequence numbers."""

CLIENT, SERVER = "10.0.0.5.51000", "203.0.113.9.443"


class Trace:
    def __init__(self):
        self._lines = []
        self._next = {CLIENT: 0, SERVER: 0}
        self._last = {}

    def client(self, time, flags, length=0, **more):
        return self._add(CLIENT, SERVER, time, flags, length, **more)

    def server(self, time, flags, length=0, **more):
        return self._add(SERVER, CLIENT, time, flags, length, **more)

    def handshake(self, rtt=0.04):
        return self.client(0, "S").server(rtt, "S.").client(rtt, ".")

    def _add(self, src, dst, time, flags, length, win=64240, again=False):
        """`again` repeats the last data segment of this side: the same sequence number."""
        text = f"{time:.6f} IP {src} > {dst}: Flags [{flags}]"
        if "S" in flags:
            text += ", seq 0"
            self._next[src] = 1
        elif length:
            seq = self._last[src] if again else self._next[src]
            self._last[src] = seq
            self._next[src] = max(self._next[src], seq + length)
            text += f", seq {seq}:{seq + length}"
        if "." in flags:
            text += f", ack {self._next[dst]}"
        text += f", win {win}"
        if "S" in flags:
            text += ", options [mss 1460]"
        self._lines.append(f"{text}, length {length}")
        return self

    def text(self):
        return "\n".join(self._lines)
