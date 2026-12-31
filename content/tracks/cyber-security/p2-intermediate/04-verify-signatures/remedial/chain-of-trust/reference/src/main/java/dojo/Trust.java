package dojo;

import java.security.GeneralSecurityException;
import java.security.PublicKey;
import java.security.Signature;
import java.time.Instant;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;

/** Checks a chain of certificates up to a root. */
public class Trust {
    private final Map<String, PublicKey> roots;

    public Trust(Map<String, PublicKey> roots) {
        this.roots = Map.copyOf(roots);
    }

    /** The first problem, or empty when the chain can be trusted. */
    public Optional<String> problem(List<Certificate> chain, String host, Instant now) {
        if (chain.isEmpty()) {
            return Optional.of("the chain is empty");
        }
        if (!fits(chain.getFirst().name(), host)) {
            return Optional.of("wrong host");
        }
        for (int i = 0; i < chain.size(); i++) {
            Certificate certificate = chain.get(i);
            if (now.isBefore(certificate.from()) || !now.isBefore(certificate.until())) {
                return Optional.of(certificate.name() + " is not valid now");
            }
            if (i > 0 && !certificate.mayIssue()) {
                return Optional.of(certificate.name() + " may not sign");
            }
            PublicKey issuer = issuerKey(chain, i);
            if (issuer == null) {
                return Optional.of(certificate.name() + " comes from an unknown issuer");
            }
            if (!signedBy(certificate, issuer)) {
                return Optional.of(certificate.name() + " has a bad signature");
            }
        }
        return Optional.empty();
    }

    private PublicKey issuerKey(List<Certificate> chain, int i) {
        String issuer = chain.get(i).issuer();
        if (i == chain.size() - 1) {
            return roots.get(issuer);
        }
        Certificate next = chain.get(i + 1);
        return next.name().equals(issuer) ? next.key() : null;
    }

    private static boolean signedBy(Certificate certificate, PublicKey issuer) {
        try {
            Signature signature = Signature.getInstance("Ed25519");
            signature.initVerify(issuer);
            signature.update(certificate.body());
            return signature.verify(certificate.signature());
        } catch (GeneralSecurityException | RuntimeException e) {
            return false;
        }
    }

    private static boolean fits(String pattern, String host) {
        String name = pattern.toLowerCase(Locale.ROOT);
        String wanted = host.toLowerCase(Locale.ROOT);
        if (name.startsWith("*.")) {
            int dot = wanted.indexOf('.');
            return dot > 0 && wanted.substring(dot).equals(name.substring(1));
        }
        return name.equals(wanted) && !name.contains("*");
    }
}
