package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Who sent a request that may have come through reverse proxies. */
public final class Forwarding {
    private Forwarding() {}

    public static ClientInfo resolve(String remoteAddr, Map<String, List<String>> headers, List<Cidr> trusted) {
        var host = last(header(headers, "Host"));
        if (!isTrusted(remoteAddr, trusted)) {
            return new ClientInfo(remoteAddr, "http", host);
        }
        var chain = new ArrayList<>(header(headers, "X-Forwarded-For"));
        chain.add(remoteAddr);
        var client = chain.getFirst();
        for (int i = chain.size() - 1; i >= 0; i--) {
            if (!isTrusted(chain.get(i), trusted)) {
                client = chain.get(i);
                break;
            }
        }
        var proto = last(header(headers, "X-Forwarded-Proto"));
        var scheme = proto != null && (proto.equalsIgnoreCase("http") || proto.equalsIgnoreCase("https"))
                ? proto.toLowerCase()
                : "http";
        var forwardedHost = last(header(headers, "X-Forwarded-Host"));
        return new ClientInfo(client, scheme, forwardedHost != null ? forwardedHost : host);
    }

    private static boolean isTrusted(String ip, List<Cidr> trusted) {
        return trusted.stream().anyMatch(cidr -> cidr.contains(ip));
    }

    /** Every comma-separated value of the header, over all its lines, trimmed, empties dropped. */
    private static List<String> header(Map<String, List<String>> headers, String name) {
        var values = new ArrayList<String>();
        headers.forEach((key, lines) -> {
            if (key.equalsIgnoreCase(name)) {
                for (var line : lines) {
                    for (var value : line.split(",")) {
                        if (!value.isBlank()) {
                            values.add(value.trim());
                        }
                    }
                }
            }
        });
        return values;
    }

    private static String last(List<String> values) {
        return values.isEmpty() ? null : values.getLast();
    }
}
