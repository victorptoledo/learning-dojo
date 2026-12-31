"""Send the data over the network, or drive it there?"""


def network_seconds(size: int, bits_per_second: float) -> float:
    raise NotImplementedError("todo network_seconds")


def truck_seconds(size: int, distance_km: float, copy_rate: float) -> float:
    raise NotImplementedError("todo truck_seconds")


def faster(size: int, distance_km: float, bits_per_second: float, copy_rate: float) -> str:
    raise NotImplementedError("todo faster")


def truck_bits_per_second(size: int, distance_km: float) -> float:
    raise NotImplementedError("todo truck_bits_per_second")


def human(seconds: float) -> str:
    raise NotImplementedError("todo human")
