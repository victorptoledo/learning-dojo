package dojo;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.Optional;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Makes and checks coupon codes with a secret. */
public final class CouponSigner implements CouponChecker {
    private final byte[] secret;

    public CouponSigner(byte[] secret) {
        this.secret = secret.clone();
    }

    /** The whole code of a new coupon. */
    public String issue(String name, int percent) {
        return name + "-" + percent + "-" + signature(name, percent);
    }

    @Override
    public Optional<Coupon> check(String code) {
        return Coupon.parse(code).filter(coupon -> MessageDigest.isEqual(
                bytes(coupon.signature()), bytes(signature(coupon.name(), coupon.percent()))));
    }

    private String signature(String name, int percent) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            return HexFormat.of().formatHex(mac.doFinal(bytes(name + "-" + percent))).substring(0, 8);
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException("every JDK has HmacSHA256", e);
        }
    }

    private static byte[] bytes(String text) {
        return text.getBytes(StandardCharsets.UTF_8);
    }
}
