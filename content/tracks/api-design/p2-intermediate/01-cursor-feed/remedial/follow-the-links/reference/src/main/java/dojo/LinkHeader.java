package dojo;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Reads the Link header. */
public class LinkHeader {
    private static final String VALUE = "(?:\"[^\"]*\"|[^\\s;,\"]*)";
    private static final Pattern LINK = Pattern.compile("<([^>]*)>((?:\\s*;\\s*[\\w*-]+\\s*(?:=\\s*" + VALUE + ")?)*)");
    private static final Pattern PARAMETER = Pattern.compile(";\\s*([\\w*-]+)\\s*(?:=\\s*(" + VALUE + "))?");

    /** The address for each relation, such as "next". */
    public static Map<String, String> parse(String header) {
        Map<String, String> links = new HashMap<>();
        Matcher link = LINK.matcher(header == null ? "" : header);
        while (link.find()) {
            Matcher parameter = PARAMETER.matcher(link.group(2));
            while (parameter.find()) {
                if (parameter.group(1).equalsIgnoreCase("rel") && parameter.group(2) != null) {
                    String relations = parameter.group(2).replace("\"", "").strip().toLowerCase(Locale.ROOT);
                    for (String relation : relations.split("\\s+")) {
                        links.putIfAbsent(relation, link.group(1));
                    }
                }
            }
        }
        return links;
    }
}
