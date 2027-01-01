package dojo;

import java.util.List;
import java.util.Map;

/** Who sent a request that may have come through reverse proxies. */
public final class Forwarding {
    private Forwarding() {}

    public static ClientInfo resolve(String remoteAddr, Map<String, List<String>> headers, List<Cidr> trusted) {
        throw new UnsupportedOperationException("todo: resolve the client behind the proxies");
    }
}
