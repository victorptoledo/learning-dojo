package dojo;

import java.time.LocalDate;
import java.util.List;

/** A trip that is always complete. */
public record Trip(String from, String to, LocalDate day, List<String> stops, int seats) {
    // todo: keep a copy of the stops

    public static Builder builder(String from, String to) {
        throw new UnsupportedOperationException("todo builder");
    }

    /** A builder that starts with the values of this trip. */
    public Builder toBuilder() {
        throw new UnsupportedOperationException("todo toBuilder");
    }

    public static final class Builder {
        private Builder() {}

        public Builder on(LocalDate day) {
            throw new UnsupportedOperationException("todo on");
        }

        public Builder stop(String town) {
            throw new UnsupportedOperationException("todo stop");
        }

        public Builder seats(int seats) {
            throw new UnsupportedOperationException("todo seats");
        }

        public Trip build() {
            throw new UnsupportedOperationException("todo build");
        }
    }
}
