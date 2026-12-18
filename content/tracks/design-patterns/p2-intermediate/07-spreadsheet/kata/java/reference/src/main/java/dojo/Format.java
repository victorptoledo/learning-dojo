package dojo;

import java.util.List;

/** The implementation side of the bridge: how a table is written. */
public interface Format {
    String table(List<String> header, List<List<String>> rows);
}
