from forwarding import resolve
from models import ClientInfo
from networks import parse_network
from settings import Settings


def test_defaults_apply_when_only_the_database_is_set():
    settings = Settings.from_env({"DATABASE_URL": "postgres://shop@db:5432/shop"})
    assert (settings.port, settings.log_level) == (8080, "INFO")


def test_the_client_is_the_address_before_the_trusted_proxy():
    headers = [
        ("Host", "internal:8080"),
        ("X-Forwarded-For", "203.0.113.7"),
        ("X-Forwarded-Proto", "https"),
        ("X-Forwarded-Host", "shop.example.com"),
    ]
    client = resolve("10.0.0.5", headers, [parse_network("10.0.0.0/8")])
    assert client == ClientInfo("203.0.113.7", "https", "shop.example.com")
