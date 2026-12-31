package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.security.GeneralSecurityException;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.Signature;
import java.time.Instant;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TrustGradingTest {
    static final Instant FROM = Instant.parse("2030-01-01T00:00:00Z");
    static final Instant UNTIL = Instant.parse("2031-01-01T00:00:00Z");
    static final Instant NOW = Instant.parse("2030-06-01T00:00:00Z");
    static final KeyPair ROOT = keys();
    static final KeyPair MIDDLE = keys();
    static final KeyPair SITE = keys();

    static KeyPair keys() {
        try {
            return KeyPairGenerator.getInstance("Ed25519").generateKeyPair();
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    static Certificate cert(String name, KeyPair keys, boolean mayIssue, Instant until, String issuer, KeyPair signer) {
        var draft = new Certificate(name, keys.getPublic(), mayIssue, FROM, until, issuer, new byte[0]);
        try {
            Signature signature = Signature.getInstance("Ed25519");
            signature.initSign(signer.getPrivate());
            signature.update(draft.body());
            return new Certificate(name, keys.getPublic(), mayIssue, FROM, until, issuer, signature.sign());
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    static Certificate site(String name) {
        return cert(name, SITE, false, UNTIL, "Middle", MIDDLE);
    }

    static final Certificate GOOD_MIDDLE = cert("Middle", MIDDLE, true, UNTIL, "Root", ROOT);
    final Trust trust = new Trust(Map.of("Root", ROOT.getPublic()));

    void check(String expected, String host, Instant now, Certificate... chain) {
        assertEquals(expected, trust.problem(List.of(chain), host, now).orElse("ok"));
    }

    @Test
    void a_good_chain() {
        check("ok", "dojo.example", NOW, site("dojo.example"), GOOD_MIDDLE);
        check("ok", "dojo.example", NOW, cert("dojo.example", SITE, false, UNTIL, "Root", ROOT));
        KeyPair second = keys();
        check("ok", "dojo.example", NOW, cert("dojo.example", SITE, false, UNTIL, "Second", second),
                cert("Second", second, true, UNTIL, "Middle", MIDDLE), GOOD_MIDDLE);
    }

    @Test
    void hosts_and_stars() {
        check("ok", "Dojo.Example", NOW, site("dojo.example"), GOOD_MIDDLE);
        check("wrong host", "evil.example", NOW, site("dojo.example"), GOOD_MIDDLE);
        check("ok", "www.dojo.example", NOW, site("*.dojo.example"), GOOD_MIDDLE);
        for (String host : List.of("dojo.example", "a.b.dojo.example", ".dojo.example", "wwwdojo.example")) {
            check("wrong host", host, NOW, site("*.dojo.example"), GOOD_MIDDLE);
        }
        check("wrong host", "www.dojo.example", NOW, site("www.*.example"), GOOD_MIDDLE);
        check("wrong host", "dojo", NOW, site("*"), GOOD_MIDDLE);
    }

    @Test
    void the_time() {
        check("ok", "a", FROM, site("a"), GOOD_MIDDLE);
        check("a is not valid now", "a", FROM.minusNanos(1), site("a"), GOOD_MIDDLE);
        check("a is not valid now", "a", UNTIL, site("a"), GOOD_MIDDLE);
        check("Middle is not valid now", "a", NOW, site("a"), cert("Middle", MIDDLE, true, NOW, "Root", ROOT));
    }

    @Test
    void a_website_cannot_sign_for_your_bank() {
        KeyPair thief = keys();
        Certificate shop = cert("shop.example", thief, false, UNTIL, "Root", ROOT);
        check("shop.example may not sign", "bank.example", NOW, cert("bank.example", SITE, false, UNTIL, "shop.example", thief), shop);
    }

    @Test
    void who_signed_it() {
        check("a comes from an unknown issuer", "a", NOW, site("a"));
        check("a comes from an unknown issuer", "a", NOW, cert("a", SITE, false, UNTIL, "Root", ROOT), GOOD_MIDDLE);
        KeyPair liar = keys();
        check("Middle has a bad signature", "a", NOW, cert("a", SITE, false, UNTIL, "Middle", liar), cert("Middle", liar, true, UNTIL, "Root", liar));
        check("a has a bad signature", "a", NOW, cert("a", SITE, false, UNTIL, "Middle", liar), GOOD_MIDDLE);
    }

    @Test
    void a_changed_certificate() {
        Certificate real = site("a");
        check("b has a bad signature", "b", NOW, new Certificate("b", real.key(), false, FROM, UNTIL, "Middle", real.signature()), GOOD_MIDDLE);
        check("a has a bad signature", "a", NOW,
                new Certificate("a", real.key(), false, FROM, UNTIL.plusSeconds(1), "Middle", real.signature()), GOOD_MIDDLE);
        for (byte[] broken : List.of(new byte[0], new byte[64], new byte[7])) {
            check("a has a bad signature", "a", NOW, new Certificate("a", real.key(), false, FROM, UNTIL, "Middle", broken), GOOD_MIDDLE);
        }
    }
}
