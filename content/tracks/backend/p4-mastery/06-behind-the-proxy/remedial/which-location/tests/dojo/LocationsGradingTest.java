package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Location.Kind;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;

class LocationsGradingTest {
    /** Lines as in nginx. The target is the line itself. */
    static Locations nginx(String... lines) {
        return new Locations(Stream.of(lines).map(line -> {
            String[] parts = line.split(" ");
            Kind kind = parts.length == 1 ? Kind.PREFIX : switch (parts[0]) {
                case "=" -> Kind.EXACT;
                case "^~" -> Kind.STRONG_PREFIX;
                case "~" -> Kind.REGEX;
                default -> Kind.REGEX_ANY_CASE;
            };
            return new Location(kind, parts[parts.length - 1], line);
        }).toList());
    }

    static void goes(Locations locations, String url, String expected) {
        assertEquals(expected, locations.target(url).orElse("nowhere"), url);
    }

    @Test
    void the_example_of_the_nginx_documentation() {
        var locations = nginx("= /", "/", "/documents/", "^~ /images/", "~* \\.(gif|jpg|jpeg)$");
        goes(locations, "/", "= /");
        goes(locations, "/index.html", "/");
        goes(locations, "/documents/document.html", "/documents/");
        goes(locations, "/images/1.gif", "^~ /images/");
        goes(locations, "/documents/1.JPG", "~* \\.(gif|jpg|jpeg)$");
    }

    @Test
    void the_longest_prefix_and_the_first_expression() {
        var locations = nginx("/a/b/", "/a/", "~ \\.png$", "~ ^/a/.*\\.png$", "/a/b/c");
        goes(locations, "/a/b/x", "/a/b/");
        goes(locations, "/a/b/cd", "/a/b/c");
        goes(locations, "/a/b/x.png", "~ \\.png$");
        goes(locations, "/a/b/x.PNG", "/a/b/");
        goes(locations, "/b", "nowhere");
    }

    @Test
    void a_strong_prefix_must_be_the_longest_one() {
        var locations = nginx("^~ /static/", "/static/special/", "~ \\.js$");
        goes(locations, "/static/app.js", "^~ /static/");
        goes(locations, "/static/special/app.js", "~ \\.js$");
        goes(locations, "/static/special/app.css", "/static/special/");
    }

    @Test
    void an_exact_one_beats_everything() {
        var locations = nginx("~ .", "^~ /login", "= /login");
        goes(locations, "/login", "= /login");
        goes(locations, "/login#top", "= /login");
        goes(locations, "/login?next=/a", "= /login");
        goes(locations, "/login/", "^~ /login");
        goes(locations, "/x", "~ .");
    }

    @Test
    void nobody_sneaks_around_a_rule() {
        var locations = nginx("/", "/admin", "^~ /static/", "= /a/");
        for (String url : List.of("/static/../admin", "//admin", "/./admin", "/static/./../admin/users", "/x/y/../../admin?x=/../")) {
            goes(locations, url, "/admin");
        }
        goes(locations, "/a/b/..", "= /a/");
        goes(locations, "/a/.", "= /a/");
        goes(locations, "/static/..", "/");
        goes(locations, "/../admin", "nowhere");
        goes(locations, "/static/../../admin", "nowhere");
        goes(locations, "admin", "nowhere");
        goes(locations, "", "nowhere");
    }

    @Test
    void the_same_rule_twice() {
        assertThrows(IllegalArgumentException.class, () -> nginx("= /a", "= /a"));
        assertThrows(IllegalArgumentException.class, () -> nginx("/a", "^~ /a"));
        goes(nginx("= /a", "/a"), "/a", "= /a");
    }
}
