package dojo;

import java.time.Clock;
import java.time.Duration;

public final class ValetKeys {
    public static final Duration MAX_TTL = Duration.ofHours(1);

    private final byte[] secret;
    private final Clock clock;

    public ValetKeys(byte[] secret, Clock clock) {
        this.secret = secret;
        this.clock = clock;
    }

    public String issue(String objectKey, Permission permission, Duration ttl, long maxBytes) {
        long exp = clock.instant().plus(ttl).getEpochSecond();
        return "/objects/" + objectKey + "?perm=" + permission.name().toLowerCase() + "&exp=" + exp + "&max=" + maxBytes
                + "&sig=" + Integer.toHexString((objectKey + permission + exp).hashCode());
    }

    public Check verify(String url, Permission needed, long contentLength) {
        return Check.OK;
    }
}
