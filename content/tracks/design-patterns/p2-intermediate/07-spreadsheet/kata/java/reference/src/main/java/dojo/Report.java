package dojo;

import java.util.ArrayList;
import java.util.List;

/** The abstraction side of the bridge: what a report shows, written through any Format. */
public abstract class Report {
    private final Format format;

    protected Report(Format format) {
        this.format = format;
    }

    public final String render(Sheet sheet, Range range) {
        List<String> header = new ArrayList<>(List.of("#"));
        List<List<String>> rows = new ArrayList<>();
        List<String> row = null;
        String rowNumber = null;
        for (String name : range) {
            String number = name.substring(1);
            if (!number.equals(rowNumber)) {
                rowNumber = number;
                row = new ArrayList<>(List.of(number));
                rows.add(row);
            }
            if (rows.size() == 1) header.add(name.substring(0, 1));
            row.add(cell(sheet, name));
        }
        return format.table(header, rows);
    }

    protected abstract String cell(Sheet sheet, String name);
}
