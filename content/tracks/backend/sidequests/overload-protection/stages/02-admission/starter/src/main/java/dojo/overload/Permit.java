package dojo.overload;

/** A place in the service and in one dependency's bulkhead, held until it is closed. */
public interface Permit extends AutoCloseable {

    /** Gives the places back. Closing twice gives them back once. */
    @Override
    void close();
}
