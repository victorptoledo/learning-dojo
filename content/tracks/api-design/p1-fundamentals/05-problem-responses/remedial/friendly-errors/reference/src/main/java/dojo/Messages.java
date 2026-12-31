package dojo;

import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.SortedMap;
import java.util.TreeMap;

/** Turns error answers into sentences. */
public class Messages {
    private static final String TYPES = "https://bank.example/problems/";

    /** contentType and body can be null. */
    public static Message of(int status, String contentType, Map<String, Object> body) {
        Map<String, Object> problem = isProblem(contentType) && body != null ? body : Map.of();
        return new Message(text(status, problem), fields(problem.get("errors")));
    }

    private static boolean isProblem(String contentType) {
        return contentType != null && contentType.split(";", 2)[0].strip().toLowerCase(Locale.ROOT).equals("application/problem+json");
    }

    private static String text(int status, Map<String, Object> problem) {
        if ((TYPES + "no-funds").equals(problem.get("type"))) {
            return problem.get("missing") instanceof Number missing ? "You need " + missing + " more euros." : "There is not enough money.";
        }
        if ((TYPES + "locked").equals(problem.get("type"))) {
            return "Your card is locked. Please call us.";
        }
        if (status < 500 && problem.get("title") instanceof String title && !title.isBlank()) {
            return title;
        }
        return switch (status) {
            case 400, 422 -> "Please check your input.";
            case 401 -> "Please log in again.";
            case 403 -> "You are not allowed to do that.";
            case 404 -> "We could not find that.";
            case 429 -> "Too fast! Please wait a moment.";
            default -> status >= 500 ? "Something went wrong on our side." : "That did not work.";
        };
    }

    private static SortedMap<String, String> fields(Object errors) {
        SortedMap<String, String> fields = new TreeMap<>();
        if (errors instanceof List<?> list) {
            for (Object error : list) {
                if (error instanceof Map<?, ?> map && map.get("pointer") instanceof String pointer && pointer.startsWith("#/")
                        && map.get("detail") instanceof String detail) {
                    fields.putIfAbsent(pointer.substring(2).replace('/', '.'), detail);
                }
            }
        }
        return fields;
    }
}
