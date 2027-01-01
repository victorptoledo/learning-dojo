package dojo;

/** An IPv4 network such as 10.0.0.0/8; a bare address is a /32. */
public record Cidr(long network, int prefix) {
    /** The network, with the host bits cleared; IllegalArgumentException when it is not valid. */
    public static Cidr parse(String text) {
        throw new UnsupportedOperationException("todo: parse a CIDR");
    }

    /** Whether the dotted IPv4 address is in this network; false for anything else. */
    public boolean contains(String ip) {
        throw new UnsupportedOperationException("todo: test membership");
    }
}
