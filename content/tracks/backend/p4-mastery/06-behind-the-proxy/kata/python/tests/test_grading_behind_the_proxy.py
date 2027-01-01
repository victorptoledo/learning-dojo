from datetime import timedelta

import pytest
from forwarding import resolve
from models import ClientInfo, ConfigError
from networks import is_trusted, parse_network
from settings import Settings

DB = "postgres://shop:s3cret@db.internal:5432/shop"


@pytest.fixture
def proxies():
    return [parse_network("10.0.0.0/8"), parse_network("192.168.1.10")]


# Networks


@pytest.mark.parametrize(
    ("network", "ip", "expected"),
    [
        ("10.1.0.0/16", "10.1.0.0", True),
        ("10.1.0.0/16", "10.1.255.254", True),
        ("10.1.0.0/16", "10.2.0.1", False),
        ("10.1.0.0/16", "9.1.0.1", False),
        ("172.16.0.9", "172.16.0.9", True),
        ("172.16.0.9", "172.16.0.10", False),
        ("0.0.0.0/0", "255.255.255.255", True),
        ("8.8.8.8/32", "8.8.8.9", False),
        ("128.0.0.0/1", "200.1.1.1", True),
        ("128.0.0.0/1", "127.255.255.255", False),
        ("0.0.0.0/0", "unknown", False),
        ("0.0.0.0/0", "::1", False),
        ("0.0.0.0/0", "1.2.3", False),
    ],
)
def test_a_network_contains_its_addresses(network, ip, expected):
    assert is_trusted(ip, [parse_network(network)]) is expected


def test_one_of_several_networks_is_enough(proxies):
    assert is_trusted("192.168.1.10", proxies)
    assert not is_trusted("192.168.1.11", proxies)
    assert not is_trusted("10.0.0.1", [])


def test_host_bits_are_cleared():
    assert parse_network("192.168.1.77/24") == parse_network("192.168.1.0/24")


@pytest.mark.parametrize(
    "text",
    [
        "10.0.0.0/33",
        "10.0.0/8",
        "256.0.0.1",
        "10.0.0.0/",
        "fe80::1",
        "proxy",
        "10.0.0.0/8/1",
        "10.0.0.0/255.0.0.0",
    ],
)
def test_invalid_networks_are_rejected(text):
    with pytest.raises(ValueError):  # noqa: PT011
        parse_network(text)


# Settings


def problems(env):
    with pytest.raises(ConfigError) as raised:
        Settings.from_env(env)
    return raised.value.problems


def test_reads_every_setting():
    settings = Settings.from_env(
        {
            "DATABASE_URL": DB,
            "PORT": "9090",
            "LOG_LEVEL": "warn",
            "TRUSTED_PROXIES": " 10.0.0.0/8 , ,192.168.0.1",
            "SHUTDOWN_GRACE_SECONDS": "45",
        }
    )
    assert (settings.port, settings.database_url, settings.log_level) == (9090, DB, "WARN")
    networks = [parse_network("10.0.0.0/8"), parse_network("192.168.0.1/32")]
    assert list(settings.trusted_proxies) == networks
    assert settings.shutdown_grace == timedelta(seconds=45)


def test_defaults_and_blank_values():
    settings = Settings.from_env({"DATABASE_URL": DB, "PORT": "", "LOG_LEVEL": "  "})
    assert settings == Settings(8080, DB, "INFO", (), timedelta(seconds=20))


def test_the_database_url_is_required():
    assert problems({}) == ["DATABASE_URL is required"]
    wrong = "DATABASE_URL must be a postgres:// or postgresql:// URL"
    assert problems({"DATABASE_URL": "mysql://db/shop"}) == [wrong]
    url = "postgresql://db/shop"
    assert Settings.from_env({"DATABASE_URL": url}).database_url == url


@pytest.mark.parametrize("port", ["0", "65536", "http", "80.5", "8_080"])
def test_a_bad_port_is_a_problem(port):
    expected = [f'PORT must be a number from 1 to 65535, got "{port}"']
    assert problems({"DATABASE_URL": DB, "PORT": port}) == expected


@pytest.mark.parametrize("port", [1, 65535])
def test_the_port_limits_are_valid(port):
    assert Settings.from_env({"DATABASE_URL": DB, "PORT": str(port)}).port == port


def test_every_problem_is_reported_at_once_in_order():
    env = {
        "SHUTDOWN_GRACE_SECONDS": "600",
        "TRUSTED_PROXIES": "10.0.0.0/8, lb, 300.1.1.1",
        "LOG_LEVEL": "verbose",
        "PORT": "-1",
    }
    assert problems(env) == [
        'PORT must be a number from 1 to 65535, got "-1"',
        "DATABASE_URL is required",
        'LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got "verbose"',
        'TRUSTED_PROXIES has an invalid entry "lb"',
        'TRUSTED_PROXIES has an invalid entry "300.1.1.1"',
        'SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got "600"',
    ]


def test_a_grace_of_zero_is_allowed():
    settings = Settings.from_env({"DATABASE_URL": DB, "SHUTDOWN_GRACE_SECONDS": "0"})
    assert settings.shutdown_grace == timedelta(0)


@pytest.mark.parametrize("password", ["s3cret", "s3@cret"])
def test_the_description_hides_the_password(password):
    url = DB.replace("s3cret", password)
    settings = Settings.from_env({"DATABASE_URL": url})
    for text in str(settings), repr(settings), f"{settings}":
        assert "postgres://shop:***@db.internal:5432/shop" in text
        assert "cret" not in text


def test_a_url_without_a_password_is_shown_as_it_is():
    url = "postgres://shop@db:5432/shop"
    assert url in str(Settings.from_env({"DATABASE_URL": url}))


# Forwarding


def test_a_direct_client_cannot_fake_its_address(proxies):
    headers = [
        ("Host", "shop.example.com"),
        ("X-Forwarded-For", "1.2.3.4"),
        ("X-Forwarded-Proto", "https"),
        ("X-Forwarded-Host", "evil.example"),
    ]
    client = resolve("198.51.100.4", headers, proxies)
    assert client == ClientInfo("198.51.100.4", "http", "shop.example.com")


@pytest.mark.parametrize(
    ("forwarded", "expected"),
    [
        ("1.2.3.4, 203.0.113.9, 192.168.1.10, 10.4.4.4", "203.0.113.9"),
        ("10.9.9.9, 203.0.113.9", "203.0.113.9"),
        ("10.3.3.3, 192.168.1.10", "10.3.3.3"),
        ("", "10.0.0.2"),
    ],
    ids=["several proxies", "a spoofed entry on the left", "all trusted", "no header"],
)
def test_the_chain_is_walked_from_the_right(proxies, forwarded, expected):
    assert resolve("10.0.0.2", [("X-Forwarded-For", forwarded)], proxies).ip == expected


def test_several_header_lines_and_any_case(proxies):
    headers = [
        ("x-forwarded-for", "198.51.100.1"),
        ("HOST", "api.shop.example.com"),
        ("X-FORWARDED-FOR", " 10.1.1.1 ,"),
    ]
    client = resolve("10.0.0.2", headers, proxies)
    assert client == ClientInfo("198.51.100.1", "http", "api.shop.example.com")


def test_the_scheme_and_the_host_come_from_the_nearest_proxy(proxies):
    headers = [
        ("Host", "internal:8080"),
        ("X-Forwarded-For", "203.0.113.9"),
        ("X-Forwarded-Proto", "http, HTTPS"),
        ("X-Forwarded-Host", "old.example, shop.example.com"),
    ]
    client = resolve("10.0.0.2", headers, proxies)
    assert client == ClientInfo("203.0.113.9", "https", "shop.example.com")


def test_an_odd_scheme_falls_back_to_http_and_no_host_is_none(proxies):
    headers = [("X-Forwarded-For", "203.0.113.9"), ("X-Forwarded-Proto", "gopher")]
    assert resolve("10.0.0.2", headers, proxies) == ClientInfo("203.0.113.9", "http", None)


def test_without_trusted_proxies_nothing_is_forwarded():
    assert resolve("10.0.0.2", [("X-Forwarded-For", "203.0.113.9")], []).ip == "10.0.0.2"
