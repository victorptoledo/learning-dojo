package dojo.kernel;

import java.util.Optional;

/** What the kernel offers a starting plugin: a registry of services. */
public interface KernelContext {
    <T> void provide(Class<T> type, T service);

    <T> Optional<T> lookup(Class<T> type);
}
