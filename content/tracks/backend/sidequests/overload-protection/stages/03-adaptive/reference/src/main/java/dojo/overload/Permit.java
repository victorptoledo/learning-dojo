package dojo.overload;

import java.time.Duration;

/** A place in the service and in one dependency's bulkhead, held until it is closed. */
public interface Permit extends AutoCloseable {

    /** Gives the places back. Closing twice gives them back once. */
    @Override
    void close();

    /** Closes the permit and tells the limit how the request went. Ignored once the permit is closed. */
    void record(Duration latency, boolean ok);
}
