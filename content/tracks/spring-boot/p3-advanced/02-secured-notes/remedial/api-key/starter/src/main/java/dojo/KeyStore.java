package dojo;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.stereotype.Component;

/** Knows the keys only by their SHA-256: a stolen list of hashes does not open a door. */
@Component
public class KeyStore {
    public record Client(String name, List<String> roles) {}

    private final Map<String, Client> clients = Map.of(
            sha256("reader-key"), new Client("dashboard", List.of("VIEWER")),
            sha256("robot-key"), new Client("robot", List.of("VIEWER", "OPERATOR")));

    public Optional<Client> find(String key) {
        return Optional.ofNullable(clients.get(sha256(key)));
    }

    private static String sha256(String text) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }
}
