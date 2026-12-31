package dojo;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.RecordComponent;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/** Prints any record as text. */
public final class RecordCard {
    private static final Set<Class<?>> NUMBERS =
            Set.of(int.class, long.class, double.class, Integer.class, Long.class, Double.class);

    private RecordCard() {}

    /** One "label: value" line for each visible component. */
    public static String print(Object object) {
        if (object == null || !object.getClass().isRecord()) {
            throw new IllegalArgumentException("not a record: " + object);
        }
        List<String> lines = new ArrayList<>();
        for (RecordComponent component : object.getClass().getRecordComponents()) {
            Unit unit = component.getAnnotation(Unit.class);
            if (unit != null && !NUMBERS.contains(component.getType())) {
                throw new IllegalStateException(object.getClass().getSimpleName() + "." + component.getName());
            }
            if (component.isAnnotationPresent(Hidden.class)) {
                continue;
            }
            Label label = component.getAnnotation(Label.class);
            Object value = read(component, object);
            String text = value == null ? "-" : unit == null ? value.toString() : value + " " + unit.value();
            lines.add((label == null ? component.getName() : label.value()) + ": " + text);
        }
        return String.join("\n", lines);
    }

    private static Object read(RecordComponent component, Object object) {
        try {
            Method accessor = component.getAccessor();
            accessor.setAccessible(true); // the record may be private
            return accessor.invoke(object);
        } catch (InvocationTargetException e) {
            if (e.getCause() instanceof RuntimeException real) {
                throw real;
            }
            throw new IllegalStateException(e.getCause());
        } catch (IllegalAccessException e) {
            throw new IllegalStateException(e);
        }
    }
}
