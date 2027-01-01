package dojo;

/** An IPv4 network such as 10.0.0.0/8; a bare address is a /32. */
public record Cidr(long network, int prefix) {
    public static Cidr parse(String text) {
        var parts = text.trim().split("/", -1);
        if (parts.length > 2) {
            throw new IllegalArgumentException("not a CIDR: " + text);
        }
        var address = ipv4(parts[0]);
        if (address < 0) {
            throw new IllegalArgumentException("not an IPv4 address: " + text);
        }
        int prefix = 32;
        if (parts.length == 2) {
            if (!parts[1].matches("\\d{1,2}") || Integer.parseInt(parts[1]) > 32) {
                throw new IllegalArgumentException("not a prefix length: " + text);
            }
            prefix = Integer.parseInt(parts[1]);
        }
        return new Cidr(address & mask(prefix), prefix);
    }

    public boolean contains(String ip) {
        var address = ipv4(ip);
        return address >= 0 && (address & mask(prefix)) == network;
    }

    private static long mask(int prefix) {
        return prefix == 0 ? 0 : (0xFFFFFFFFL << (32 - prefix)) & 0xFFFFFFFFL;
    }

    /** The address as an unsigned 32-bit number, or -1 when it is not a dotted IPv4 address. */
    static long ipv4(String text) {
        var octets = text.trim().split("\\.", -1);
        if (octets.length != 4) {
            return -1;
        }
        long value = 0;
        for (var octet : octets) {
            if (!octet.matches("\\d{1,3}") || Integer.parseInt(octet) > 255) {
                return -1;
            }
            value = value << 8 | Integer.parseInt(octet);
        }
        return value;
    }
}
