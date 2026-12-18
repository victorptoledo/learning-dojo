package dojo;

import java.util.Iterator;
import java.util.NoSuchElementException;
import java.util.regex.Pattern;

/** A rectangle of cells such as A1:C2, walked row by row without building a list (Iterator). */
public final class Range implements Iterable<String> {
    private static final Pattern SHAPE = Pattern.compile("([A-Z])([1-9][0-9]?):([A-Z])([1-9][0-9]?)");

    private final char firstColumn;
    private final char lastColumn;
    private final int firstRow;
    private final int lastRow;

    private Range(char firstColumn, int firstRow, char lastColumn, int lastRow) {
        this.firstColumn = firstColumn;
        this.firstRow = firstRow;
        this.lastColumn = lastColumn;
        this.lastRow = lastRow;
    }

    public static Range parse(String text) {
        var match = SHAPE.matcher(text);
        if (!match.matches()) {
            throw new IllegalArgumentException("not a range: " + text);
        }
        char c1 = match.group(1).charAt(0);
        char c2 = match.group(3).charAt(0);
        int r1 = Integer.parseInt(match.group(2));
        int r2 = Integer.parseInt(match.group(4));
        if (c1 > c2 || r1 > r2) {
            throw new IllegalArgumentException("a range goes from its top-left to its bottom-right cell: " + text);
        }
        return new Range(c1, r1, c2, r2);
    }

    @Override
    public Iterator<String> iterator() {
        return new Iterator<>() {
            private char column = firstColumn;
            private int row = firstRow;

            @Override
            public boolean hasNext() {
                return row <= lastRow;
            }

            @Override
            public String next() {
                if (!hasNext()) {
                    throw new NoSuchElementException();
                }
                String name = "" + column + row;
                if (column == lastColumn) {
                    column = firstColumn;
                    row++;
                } else {
                    column++;
                }
                return name;
            }
        };
    }
}
