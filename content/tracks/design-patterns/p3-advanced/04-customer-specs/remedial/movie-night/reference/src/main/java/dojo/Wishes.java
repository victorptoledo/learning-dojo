package dojo;

/** The simple rules. */
public class Wishes {
    private record Genre(String genre) implements Wish {
        @Override
        public boolean fits(Movie movie) {
            return movie.genres().contains(genre);
        }

        @Override
        public String text() {
            return "genre " + genre;
        }
    }

    private record ShorterThan(int minutes) implements Wish {
        @Override
        public boolean fits(Movie movie) {
            return movie.minutes() < minutes;
        }

        @Override
        public String text() {
            return "under " + minutes + " min";
        }
    }

    public static Wish genre(String genre) {
        return new Genre(genre);
    }

    public static Wish shorterThan(int minutes) {
        return new ShorterThan(minutes);
    }
}
