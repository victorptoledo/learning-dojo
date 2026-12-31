package dojo;

import java.io.IOException;
import java.lang.reflect.RecordComponent;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Arrays;
import java.util.List;
import java.util.function.Function;
import java.util.stream.Collectors;

/** Writes records as CSV. */
public final class Csv {
    private Csv() {}

    /** Replaces the file with a header and one line for each row. */
    public static <R extends Record> void write(Path file, Class<R> type, List<R> rows) throws IOException {
        List<RecordComponent> columns = Arrays.stream(type.getRecordComponents())
                .filter(component -> component.isAnnotationPresent(Column.class))
                .toList();
        var text = new StringBuilder(line(columns, column -> column.getAnnotation(Column.class).value()));
        for (R row : rows) {
            text.append(line(columns, column -> value(column, row)));
        }
        Path folder = file.toAbsolutePath().getParent();
        Files.createDirectories(folder);
        Path temporary = Files.createTempFile(folder, ".csv", ".tmp");
        try {
            Files.writeString(temporary, text);
            Files.move(temporary, file, StandardCopyOption.ATOMIC_MOVE);
        } finally {
            Files.deleteIfExists(temporary); // still there only when something failed
        }
    }

    private static String line(List<RecordComponent> columns, Function<RecordComponent, Object> field) {
        return columns.stream().map(field).map(Csv::quoted).collect(Collectors.joining(",", "", "\n"));
    }

    private static String quoted(Object value) {
        String text = String.valueOf(value);
        boolean special = text.chars().anyMatch(c -> c == ',' || c == '"' || c == '\n' || c == '\r');
        return special ? '"' + text.replace("\"", "\"\"") + '"' : text;
    }

    private static Object value(RecordComponent column, Record row) {
        try {
            var accessor = column.getAccessor();
            accessor.setAccessible(true); // the record may not be public
            Object value = accessor.invoke(row);
            return value == null ? "" : value;
        } catch (ReflectiveOperationException e) {
            throw new IllegalStateException("cannot read " + column, e);
        }
    }
}
