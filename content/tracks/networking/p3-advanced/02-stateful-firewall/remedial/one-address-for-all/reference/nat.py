from dataclasses import dataclass, field, replace

Place = tuple[str, int]


@dataclass(frozen=True)
class Packet:
    src: str
    sport: int
    dst: str
    dport: int


@dataclass
class _Entry:
    inside: Place
    last_use: float = 0.0
    targets: set[Place] = field(default_factory=set)
    fixed: bool = False


class Nat:
    def __init__(self, public: str, ports: range, timeout: float = 120) -> None:
        self._public = public
        self._ports = ports
        self._timeout = timeout
        self._by_port: dict[int, _Entry] = {}
        self._port_of: dict[Place, int] = {}

    def _forget_old(self, now: float) -> None:
        old = [port for port, e in self._by_port.items() if not e.fixed and now >= e.last_use + self._timeout]
        for port in old:
            del self._port_of[self._by_port.pop(port).inside]

    def _free_port(self, wish: int) -> int | None:
        if wish in self._ports and wish not in self._by_port:
            return wish
        return next((port for port in self._ports if port not in self._by_port), None)

    def _add(self, port: int, entry: _Entry) -> None:
        self._by_port[port] = entry
        self._port_of[entry.inside] = port

    def out(self, packet: Packet, now: float) -> Packet | None:
        self._forget_old(now)
        inside = (packet.src, packet.sport)
        if inside not in self._port_of:
            free = self._free_port(packet.sport)
            if free is None:
                return None
            self._add(free, _Entry(inside))
        port = self._port_of[inside]
        entry = self._by_port[port]
        entry.last_use = now
        entry.targets.add((packet.dst, packet.dport))
        return replace(packet, src=self._public, sport=port)

    def back(self, packet: Packet, now: float) -> Packet | None:
        self._forget_old(now)
        entry = self._by_port.get(packet.dport)
        if packet.dst != self._public or entry is None:
            return None
        if not entry.fixed and (packet.src, packet.sport) not in entry.targets:
            return None
        entry.last_use = now
        return replace(packet, dst=entry.inside[0], dport=entry.inside[1])

    def forward(self, port: int, src: str, sport: int) -> None:
        if port in self._by_port:
            raise ValueError(f"port {port} is in use")
        if (src, sport) in self._port_of:
            del self._by_port[self._port_of[src, sport]]
        self._add(port, _Entry((src, sport), fixed=True))
