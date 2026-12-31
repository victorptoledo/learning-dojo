package dojo;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** A trip that is always complete. */
public record Trip(String from, String to, LocalDate day, List<String> stops, int seats) {
    public Trip {
        stops = List.copyOf(stops);
    }

    public static Builder builder(String from, String to) {
        return new Builder(from, to);
    }

    /** A builder that starts with the values of this trip. */
    public Builder toBuilder() {
        Builder builder = new Builder(from, to).on(day).seats(seats);
        stops.forEach(builder::stop);
        return builder;
    }

    public static final class Builder {
        private final String from;
        private final String to;
        private final List<String> stops = new ArrayList<>();
        private LocalDate day;
        private int seats = 1;

        private Builder(String from, String to) {
            this.from = from;
            this.to = to;
        }

        public Builder on(LocalDate day) {
            this.day = day;
            return this;
        }

        public Builder stop(String town) {
            stops.add(town);
            return this;
        }

        public Builder seats(int seats) {
            this.seats = seats;
            return this;
        }

        public Trip build() {
            List<String> problems = problems();
            if (!problems.isEmpty()) {
                throw new IllegalStateException(String.join("; ", problems));
            }
            return new Trip(from, to, day, stops, seats);
        }

        private List<String> problems() {
            List<String> problems = new ArrayList<>();
            if (from.equals(to)) {
                problems.add("from and to are the same");
            }
            if (day == null) {
                problems.add("day is missing");
            }
            if (seats < 1 || seats > 8) {
                problems.add("seats must be 1 to 8");
            }
            Set<String> towns = new HashSet<>(List.of(from));
            towns.add(to);
            for (String stop : stops) {
                if (!towns.add(stop)) {
                    problems.add("stop " + stop + " is there twice");
                }
            }
            return problems;
        }
    }
}
