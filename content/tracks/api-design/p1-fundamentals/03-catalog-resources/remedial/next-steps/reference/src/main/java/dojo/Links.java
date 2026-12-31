package dojo;

import dojo.Ticket.State;
import java.nio.charset.StandardCharsets;
import java.util.SortedMap;
import java.util.TreeMap;

/** What a client can do next. */
public class Links {
    private static final String PLAIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~";

    public static SortedMap<String, Link> of(Ticket ticket, User user) {
        String self = "/tickets/" + encode(ticket.id());
        boolean owner = ticket.owner().equals(user.name());
        SortedMap<String, Link> links = new TreeMap<>();
        links.put("self", new Link("GET", self));
        if (ticket.state() == State.RESERVED && owner) {
            links.put("pay", new Link("PUT", self + "/payment"));
        }
        if (ticket.state() == State.RESERVED && (owner || user.staff())) {
            links.put("cancel", new Link("DELETE", self));
        }
        if (ticket.state() == State.PAID && user.staff()) {
            links.put("refund", new Link("PUT", self + "/refund"));
        }
        if (ticket.state() == State.PAID && owner) {
            links.put("qr-code", new Link("GET", self + "/qr-code"));
        }
        if (user.staff()) {
            links.put("history", new Link("GET", self + "/events"));
        }
        return links;
    }

    public static SortedMap<String, Link> page(String path, int page, int pages) {
        SortedMap<String, Link> links = new TreeMap<>();
        links.put("self", get(path, page));
        if (pages > 0) {
            links.put("first", get(path, 1));
            links.put("last", get(path, pages));
        }
        if (page > 1) {
            links.put("prev", get(path, page - 1));
        }
        if (page < pages) {
            links.put("next", get(path, page + 1));
        }
        return links;
    }

    private static Link get(String path, int page) {
        return new Link("GET", path + "?page=" + page);
    }

    private static String encode(String text) {
        StringBuilder encoded = new StringBuilder();
        for (byte b : text.getBytes(StandardCharsets.UTF_8)) {
            encoded.append(PLAIN.indexOf(b) >= 0 ? String.valueOf((char) b) : "%%%02X".formatted(b & 0xFF));
        }
        return encoded.toString();
    }
}
