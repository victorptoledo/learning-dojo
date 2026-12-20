package dojo;

import java.util.Collections;
import java.util.List;

public final class MarkdownFormat implements Format {
    @Override
    public String table(List<String> header, List<List<String>> rows) {
        var out = new StringBuilder();
        line(out, header);
        line(out, Collections.nCopies(header.size(), "---"));
        for (List<String> row : rows) line(out, row);
        return out.toString();
    }

    private static void line(StringBuilder out, List<String> cells) {
        out.append('|');
        for (String cell : cells) out.append(' ').append(cell.replace("|", "\\|")).append(" |");
        out.append('\n');
    }
}
