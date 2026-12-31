from verify import Cert, check, matches

ROOT = Cert("Root", "Root", "k0", "k0", is_ca=True)
MIDDLE = Cert("R3", "Root", "k3", "k0", is_ca=True)
SHOP = Cert("shop", "R3", "k9", "k3", names=("shop.example.com", "*.shop.example.com"))


def test_a_normal_visit():
    assert matches("*.example.com", "www.example.com")
    assert check([SHOP, MIDDLE], "shop.example.com", 100, [ROOT]) == "ok"
    assert check([SHOP, MIDDLE], "example.com", 100, [ROOT]) == "wrong name"
    assert check([SHOP], "shop.example.com", 100, [ROOT]) == "unknown issuer: R3"
