"""Send the data over the network, or drive it there?"""

BITS_PER_BYTE = 8
USEFUL_PART = 0.8
KM_PER_HOUR = 80
UNITS = [("days", 86_400), ("hours", 3_600), ("minutes", 60)]


def network_seconds(size: int, bits_per_second: float) -> float:
    return size * BITS_PER_BYTE / (bits_per_second * USEFUL_PART)


def _drive_seconds(distance_km: float) -> float:
    return distance_km / KM_PER_HOUR * 3_600


def truck_seconds(size: int, distance_km: float, copy_rate: float) -> float:
    return 2 * size / copy_rate + _drive_seconds(distance_km)


def faster(size: int, distance_km: float, bits_per_second: float, copy_rate: float) -> str:
    by_truck = truck_seconds(size, distance_km, copy_rate)
    return "truck" if by_truck < network_seconds(size, bits_per_second) else "network"


def truck_bits_per_second(size: int, distance_km: float) -> float:
    return size * BITS_PER_BYTE / _drive_seconds(distance_km)


def human(seconds: float) -> str:
    for name, length in UNITS:
        if seconds >= length:
            return f"{seconds / length:.1f} {name}"
    return f"{seconds:.1f} seconds"
