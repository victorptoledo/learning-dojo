package dojo.library;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/** A tiny dependency-injection container: factories by type, two scopes, and clear errors. See README.md. */
public final class Container {

    public enum Scope { SINGLETON, TRANSIENT }

    private record Registration(Function<Container, ?> factory, Scope scope) {}

    private final Map<Class<?>, Registration> registrations = new HashMap<>();
    private final Map<Class<?>, Object> singletons = new HashMap<>();
    private final Deque<Class<?>> resolving = new ArrayDeque<>();
    public int created;

    public <T> void register(Class<T> type, Function<Container, T> factory, Scope scope) {
        if (registrations.putIfAbsent(type, new Registration(factory, scope)) != null) {
            throw new IllegalStateException(type.getSimpleName() + " is already registered");
        }
    }

    public <T> T get(Class<T> type) {
        Registration registration = registrations.get(type);
        if (registration == null) {
            String message = "no registration for " + type.getSimpleName();
            if (!resolving.isEmpty()) {
                message += " (needed by " + path() + ")";
            }
            throw new IllegalStateException(message);
        }
        if (registration.scope() == Scope.SINGLETON && singletons.containsKey(type)) {
            return type.cast(singletons.get(type));
        }
        if (resolving.contains(type)) {
            throw new IllegalStateException("cycle: " + path() + " -> " + type.getSimpleName());
        }
        resolving.addLast(type);
        try {
            T instance = type.cast(registration.factory().apply(this));
            created++;
            if (registration.scope() == Scope.SINGLETON) {
                singletons.put(type, instance);
            }
            return instance;
        } finally {
            resolving.removeLast();
        }
    }

    private String path() {
        return resolving.stream().map(Class::getSimpleName).collect(Collectors.joining(" -> "));
    }
}
