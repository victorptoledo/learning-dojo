package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class BehindTheProxyGradingTest {
    private static final String DB = "postgres://shop:s3cret@db.internal:5432/shop";

    // ---- Cidr ---------------------------------------------------------------------------

    @Test
    void a_network_contains_its_addresses() {
        var net = Cidr.parse("10.1.0.0/16");
        assertTrue(net.contains("10.1.0.0"));
        assertTrue(net.contains("10.1.255.254"));
        assertFalse(net.contains("10.2.0.1"));
        assertFalse(net.contains("9.1.0.1"));
    }

    @Test
    void host_bits_are_cleared_and_a_bare_address_is_one_host() {
        assertEquals(Cidr.parse("192.168.1.0/24"), Cidr.parse("192.168.1.77/24"));
        var one = Cidr.parse("172.16.0.9");
        assertTrue(one.contains("172.16.0.9"));
        assertFalse(one.contains("172.16.0.10"));
    }

    @Test
    void prefixes_zero_and_thirty_two() {
        assertTrue(Cidr.parse("0.0.0.0/0").contains("255.255.255.255"));
        assertTrue(Cidr.parse("8.8.8.8/32").contains("8.8.8.8"));
        assertFalse(Cidr.parse("8.8.8.8/32").contains("8.8.8.9"));
        assertTrue(Cidr.parse("128.0.0.0/1").contains("200.1.1.1"));
        assertFalse(Cidr.parse("128.0.0.0/1").contains("127.255.255.255"));
    }

    @ParameterizedTest
    @ValueSource(strings = {"10.0.0.0/33", "10.0.0/8", "256.0.0.1", "10.0.0.0/", "fe80::1", "proxy", "10.0.0.0/8/1"})
    void invalid_networks_are_rejected(String text) {
        assertThrows(IllegalArgumentException.class, () -> Cidr.parse(text));
    }

    @Test
    void contains_is_false_for_anything_that_is_not_an_ipv4_address() {
        var all = Cidr.parse("0.0.0.0/0");
        assertFalse(all.contains("unknown"));
        assertFalse(all.contains("::1"));
        assertFalse(all.contains("1.2.3"));
    }

    // ---- Settings -----------------------------------------------------------------------

    private static Map<String, String> env(String... pairs) {
        var env = new HashMap<String, String>();
        env.put("DATABASE_URL", DB);
        for (int i = 0; i < pairs.length; i += 2) {
            env.put(pairs[i], pairs[i + 1]);
        }
        return env;
    }

    private static List<String> problems(Map<String, String> env) {
        return assertThrows(ConfigException.class, () -> Settings.fromEnv(env)).problems();
    }

    @Test
    void reads_every_setting() {
        var settings = Settings.fromEnv(env("PORT", "9090", "LOG_LEVEL", "warn",
                "TRUSTED_PROXIES", " 10.0.0.0/8 , ,192.168.0.1", "SHUTDOWN_GRACE_SECONDS", "45"));
        assertEquals(9090, settings.port());
        assertEquals(DB, settings.databaseUrl());
        assertEquals("WARN", settings.logLevel());
        assertEquals(List.of(Cidr.parse("10.0.0.0/8"), Cidr.parse("192.168.0.1/32")), settings.trustedProxies());
        assertEquals(Duration.ofSeconds(45), settings.shutdownGrace());
    }

    @Test
    void defaults_and_blank_values() {
        var settings = Settings.fromEnv(env("PORT", "", "LOG_LEVEL", "  "));
        assertEquals(new Settings(8080, DB, "INFO", List.of(), Duration.ofSeconds(20)), settings);
    }

    @Test
    void the_database_url_is_required() {
        assertEquals(List.of("DATABASE_URL is required"), problems(Map.of()));
        assertEquals(List.of("DATABASE_URL must be a postgres:// or postgresql:// URL"),
                problems(Map.of("DATABASE_URL", "mysql://db/shop")));
        assertEquals("postgresql://db/shop", Settings.fromEnv(Map.of("DATABASE_URL", "postgresql://db/shop")).databaseUrl());
    }

    @ParameterizedTest
    @ValueSource(strings = {"0", "65536", "http", "80.5"})
    void a_bad_port_is_a_problem(String port) {
        assertEquals(List.of("PORT must be a number from 1 to 65535, got \"" + port + "\""), problems(env("PORT", port)));
    }

    @Test
    void the_port_limits_are_valid() {
        assertEquals(1, Settings.fromEnv(env("PORT", "1")).port());
        assertEquals(65535, Settings.fromEnv(env("PORT", "65535")).port());
    }

    @Test
    void every_problem_is_reported_at_once_in_order() {
        var env = new HashMap<String, String>();
        env.put("PORT", "-1");
        env.put("LOG_LEVEL", "verbose");
        env.put("TRUSTED_PROXIES", "10.0.0.0/8, lb, 300.1.1.1");
        env.put("SHUTDOWN_GRACE_SECONDS", "600");
        assertEquals(List.of(
                "PORT must be a number from 1 to 65535, got \"-1\"",
                "DATABASE_URL is required",
                "LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got \"verbose\"",
                "TRUSTED_PROXIES has an invalid entry \"lb\"",
                "TRUSTED_PROXIES has an invalid entry \"300.1.1.1\"",
                "SHUTDOWN_GRACE_SECONDS must be a number from 0 to 300, got \"600\""), problems(env));
    }

    @Test
    void a_grace_of_zero_is_allowed() {
        assertEquals(Duration.ZERO, Settings.fromEnv(env("SHUTDOWN_GRACE_SECONDS", "0")).shutdownGrace());
    }

    @Test
    void the_description_hides_the_password() {
        var text = Settings.fromEnv(env()).toString();
        assertTrue(text.contains("postgres://shop:***@db.internal:5432/shop"), text);
        assertFalse(text.contains("s3cret"), text);
    }

    @Test
    void a_url_without_a_password_is_shown_as_is() {
        var text = Settings.fromEnv(Map.of("DATABASE_URL", "postgres://shop@db/shop")).toString();
        assertTrue(text.contains("postgres://shop@db/shop"), text);
    }

    // ---- Forwarding ---------------------------------------------------------------------

    private static final List<Cidr> PROXIES = List.of(Cidr.parse("10.0.0.0/8"), Cidr.parse("192.168.1.10"));

    @Test
    void a_direct_client_cannot_fake_its_address() {
        var client = Forwarding.resolve("198.51.100.4", Map.of(
                "Host", List.of("shop.example.com"),
                "X-Forwarded-For", List.of("1.2.3.4"),
                "X-Forwarded-Proto", List.of("https"),
                "X-Forwarded-Host", List.of("evil.example")), PROXIES);
        assertEquals(new ClientInfo("198.51.100.4", "http", "shop.example.com"), client);
    }

    @Test
    void a_chain_of_proxies_is_walked_from_the_right() {
        var client = Forwarding.resolve("10.0.0.2", Map.of(
                "X-Forwarded-For", List.of("1.2.3.4, 203.0.113.9, 192.168.1.10, 10.4.4.4")), PROXIES);
        assertEquals("203.0.113.9", client.ip());
    }

    @Test
    void a_spoofed_entry_on_the_left_is_ignored() {
        var client = Forwarding.resolve("10.0.0.2", Map.of(
                "X-Forwarded-For", List.of("10.9.9.9, 203.0.113.9")), PROXIES);
        assertEquals("203.0.113.9", client.ip());
    }

    @Test
    void several_header_lines_and_any_case() {
        var client = Forwarding.resolve("10.0.0.2", Map.of(
                "x-forwarded-for", List.of("198.51.100.1", " 10.1.1.1 ,"),
                "HOST", List.of("api.shop.example.com")), PROXIES);
        assertEquals(new ClientInfo("198.51.100.1", "http", "api.shop.example.com"), client);
    }

    @Test
    void when_everything_is_trusted_the_leftmost_wins() {
        var client = Forwarding.resolve("10.0.0.2", Map.of("X-Forwarded-For", List.of("10.3.3.3, 192.168.1.10")), PROXIES);
        assertEquals("10.3.3.3", client.ip());
        assertEquals("10.0.0.2", Forwarding.resolve("10.0.0.2", Map.of(), PROXIES).ip());
    }

    @Test
    void scheme_and_host_come_from_the_nearest_proxy() {
        var client = Forwarding.resolve("10.0.0.2", Map.of(
                "Host", List.of("internal:8080"),
                "X-Forwarded-For", List.of("203.0.113.9"),
                "X-Forwarded-Proto", List.of("http, HTTPS"),
                "X-Forwarded-Host", List.of("old.example, shop.example.com")), PROXIES);
        assertEquals(new ClientInfo("203.0.113.9", "https", "shop.example.com"), client);
    }

    @Test
    void an_odd_scheme_falls_back_to_http_and_no_host_is_null() {
        var client = Forwarding.resolve("10.0.0.2", Map.of(
                "X-Forwarded-For", List.of("203.0.113.9"), "X-Forwarded-Proto", List.of("gopher")), PROXIES);
        assertEquals(new ClientInfo("203.0.113.9", "http", null), client);
    }

    @Test
    void without_trusted_proxies_nothing_is_forwarded() {
        var client = Forwarding.resolve("10.0.0.2", Map.of("X-Forwarded-For", List.of("203.0.113.9")), List.of());
        assertEquals("10.0.0.2", client.ip());
    }
}
