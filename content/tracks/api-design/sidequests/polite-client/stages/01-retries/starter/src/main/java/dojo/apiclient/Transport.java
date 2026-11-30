package dojo.apiclient;

/** Sends one request. A network failure is an {@link java.io.UncheckedIOException}. */
@FunctionalInterface
public interface Transport {
    Response send(Request request);
}
