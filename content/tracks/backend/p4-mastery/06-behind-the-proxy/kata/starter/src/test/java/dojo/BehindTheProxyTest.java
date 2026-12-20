package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class BehindTheProxyTest {
    @Test
    void defaults_apply_when_only_the_database_is_set() {
        var settings = Settings.fromEnv(Map.of("DATABASE_URL", "postgres://shop@db:5432/shop"));
        assertEquals(8080, settings.port());
        assertEquals("INFO", settings.logLevel());
    }

    @Test
    void the_client_is_the_address_before_the_trusted_proxy() {
        var client = Forwarding.resolve("10.0.0.5",
                Map.of("Host", List.of("internal:8080"), "X-Forwarded-For", List.of("203.0.113.7"),
                        "X-Forwarded-Proto", List.of("https"), "X-Forwarded-Host", List.of("shop.example.com")),
                List.of(Cidr.parse("10.0.0.0/8")));
        assertEquals(new ClientInfo("203.0.113.7", "https", "shop.example.com"), client);
    }
}
