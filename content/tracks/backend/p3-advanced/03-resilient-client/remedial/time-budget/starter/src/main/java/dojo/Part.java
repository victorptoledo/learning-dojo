package dojo;

import java.time.Duration;
import java.util.function.Function;

/** A part of a page. The loader gets the time that it may use. */
public record Part(String name, boolean required, Duration usual, Function<Duration, String> loader) {}
