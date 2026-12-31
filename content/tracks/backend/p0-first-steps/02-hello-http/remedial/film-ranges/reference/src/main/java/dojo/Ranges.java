package dojo;

import java.math.BigInteger;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Decides which part of a file to send. */
public class Ranges {
    private static final Pattern RANGE = Pattern.compile("bytes=([0-9]*)-([0-9]*)");

    public static Answer answer(String range, long size) {
        Matcher parts = RANGE.matcher(range == null ? "" : range.strip());
        if (!parts.matches() || parts.group(1).isEmpty() && parts.group(2).isEmpty()) {
            return send(200, 0, size - 1, size);
        }
        if (parts.group(1).isEmpty()) {
            long last = Math.min(number(parts.group(2)), size);
            return last == 0 ? nothing(size) : send(206, size - last, size - 1, size);
        }
        long from = number(parts.group(1));
        long to = parts.group(2).isEmpty() ? Long.MAX_VALUE : number(parts.group(2));
        if (to < from) {
            return send(200, 0, size - 1, size);
        }
        return from >= size ? nothing(size) : send(206, from, Math.min(to, size - 1), size);
    }

    /** A number that is too large becomes the largest one. */
    private static long number(String digits) {
        return new BigInteger(digits).min(BigInteger.valueOf(Long.MAX_VALUE)).longValue();
    }

    private static Answer nothing(long size) {
        return new Answer(416, 0, -1, headers(0, "bytes */" + size));
    }

    private static Answer send(int status, long from, long to, long size) {
        return new Answer(status, from, to, headers(to - from + 1, status == 206 ? "bytes " + from + "-" + to + "/" + size : null));
    }

    private static Map<String, String> headers(long length, String contentRange) {
        Map<String, String> headers = new HashMap<>();
        headers.put("Accept-Ranges", "bytes");
        headers.put("Content-Length", Long.toString(length));
        if (contentRange != null) {
            headers.put("Content-Range", contentRange);
        }
        return headers;
    }
}
