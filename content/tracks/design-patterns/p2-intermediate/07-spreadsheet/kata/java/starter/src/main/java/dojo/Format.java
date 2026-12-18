package dojo;

import java.util.List;

/** How a table is written: CSV, Markdown, or anything else. */
public interface Format {
    String table(List<String> header, List<List<String>> rows);
}
