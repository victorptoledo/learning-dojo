package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;

class MovieNightGradingTest {
    static final Movie COMEDY = new Movie("Null Island", 95, Set.of("comedy"));
    static final Movie SCARY = new Movie("The Thread", 150, Set.of("horror", "comedy"));
    static final Movie LONG = new Movie("Eleven Rings", 200, Set.of("fantasy"));
    static final List<Movie> ALL = List.of(COMEDY, SCARY, LONG);

    static final Wish FUNNY = Wishes.genre("comedy");
    static final Wish CALM = Wishes.genre("horror").not();
    static final Wish SHORT = Wishes.shorterThan(120);

    static List<Movie> which(Wish wish) {
        return ALL.stream().filter(wish::fits).toList();
    }

    @Test
    void the_simple_rules() {
        assertEquals(List.of(COMEDY, SCARY), which(FUNNY));
        assertEquals(List.of(COMEDY), which(Wishes.shorterThan(150)));
        assertEquals(List.of(COMEDY, SCARY), which(Wishes.shorterThan(151)));
        assertEquals("under 151 min", Wishes.shorterThan(151).text());
    }

    @Test
    void combinations() {
        assertEquals(List.of(COMEDY), which(FUNNY.and(CALM)));
        assertEquals(ALL, which(FUNNY.or(CALM)));
        assertEquals(List.of(LONG), which(FUNNY.not()));
        assertEquals(List.of(COMEDY, SCARY), which(FUNNY.not().not()));
        assertEquals(List.of(SCARY, LONG), which(SHORT.and(FUNNY).not()));
    }

    @Test
    void combinations_in_words() {
        assertEquals("(under 120 min and (genre comedy or not genre horror))", SHORT.and(FUNNY.or(CALM)).text());
        assertEquals("not (genre comedy or under 120 min)", FUNNY.or(SHORT).not().text());
    }

    @Test
    void why_a_movie_does_not_fit() {
        Wish tonight = SHORT.and(CALM).and(FUNNY.or(Wishes.genre("animation")));
        assertEquals(List.of(), tonight.missing(COMEDY));
        assertEquals(List.of("under 120 min", "not genre horror"), tonight.missing(SCARY));
        assertEquals(List.of("under 120 min", "(genre comedy or genre animation)"), tonight.missing(LONG));
        assertEquals(List.of("not (genre comedy and genre horror)"), FUNNY.and(CALM.not()).not().missing(SCARY).stream()
                .map(text -> text.replace("not not ", "")).toList());
    }

    @Test
    void a_wish_from_somebody_else_fits_in() {
        Wish shortTitle = new Wish() {
            @Override
            public boolean fits(Movie movie) {
                return movie.title().length() < 11;
            }

            @Override
            public String text() {
                return "a short title";
            }
        };
        assertEquals(List.of(SCARY), which(shortTitle));
        assertEquals("(a short title and genre comedy)", shortTitle.and(FUNNY).text());
        assertEquals(List.of("a short title", "genre comedy"), shortTitle.and(FUNNY).missing(LONG));
        assertEquals(List.of("a short title"), shortTitle.missing(COMEDY));
    }
}
