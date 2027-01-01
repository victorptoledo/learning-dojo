import pytest
from flight_network import FlightNetwork


@pytest.fixture
def net():
    net = FlightNetwork()
    net.add_route("LIS", "MAD", 40)
    net.add_route("MAD", "PAR", 60)
    net.add_route("LIS", "PAR", 150)
    net.add_route("PAR", "BER", 50)
    net.add_route("LIS", "LON", 70)
    net.add_route("LON", "BER", 120)
    net.add_airport("OSL")
    return net


def test_the_example_of_the_readme(net):
    assert net.connected("BER", "LIS")
    assert not net.connected("LIS", "OSL")
    assert net.cheapest("LIS", "BER") == 150
    assert net.cheapest("BER", "LIS") == -1
    assert net.cheapest_within("LIS", "BER", 2) == 190
    assert net.cheapest_within("LIS", "BER", 1) == -1
    assert net.suggest("L", 5) == ["LIS", "LON"]
    assert net.network_cost() == -1


def test_network_cost_once_every_airport_is_reachable(net):
    net.add_route("OSL", "BER", 90)
    assert net.network_cost() == 40 + 60 + 50 + 70 + 90


def test_bad_input_is_refused(net):
    with pytest.raises(ValueError):
        net.add_route("LIS", "LIS", 10)
    with pytest.raises(ValueError):
        net.add_route("LIS", "MAD", -1)
    with pytest.raises(ValueError):
        net.add_airport("lis")
    with pytest.raises(ValueError):
        net.cheapest("LIS", "NYC")
