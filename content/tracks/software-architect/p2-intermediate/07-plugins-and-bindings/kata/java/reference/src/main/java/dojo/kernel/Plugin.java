package dojo.kernel;

import java.util.List;

/** An extension the kernel loads. Plugins never call each other directly: they share services. */
public interface Plugin {
    String id();

    /** Ids of the plugins that must start before this one. */
    List<String> requires();

    void start(KernelContext context);
}
