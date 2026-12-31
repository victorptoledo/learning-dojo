package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.Rule.Effect;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class PoliciesGradingTest {
    static Rule rule(String name, Effect effect, String users, String actions, String resources) {
        return new Rule(name, effect, List.of(users.split(" ")), List.of(actions.split(" ")), List.of(resources.split(" ")), Map.of());
    }

    static void check(String expected, List<Rule> rules, String user, String action, String resource) {
        Decision decision = new Policies(rules).check(new Request(user, action, resource, Map.of()));
        assertEquals(expected, (decision.allowed() ? "yes " : "no ") + decision.reason(), user + " " + action + " " + resource);
    }

    @Test
    void one_no_is_stronger() {
        var rules = List.of(rule("all", Effect.ALLOW, "*", "*", "*"), rule("more", Effect.ALLOW, "ada", "*", "*"),
                rule("legal hold", Effect.DENY, "*", "photos:delete", "album/7/*"), rule("too", Effect.DENY, "ada", "photos:delete", "*"));
        check("no legal hold", rules, "ada", "photos:delete", "album/7/photo/3");
        check("no too", rules, "ada", "photos:delete", "album/8/photo/3");
        check("yes all", rules, "ada", "photos:read", "album/7/photo/3");
    }

    @Test
    void every_list_must_fit() {
        var rules = List.of(rule("team", Effect.ALLOW, "ada bob", "photos:read photos:edit", "album/1 album/2"));
        check("yes team", rules, "bob", "photos:edit", "album/2");
        check("no no rule", rules, "eve", "photos:edit", "album/2");
        check("no no rule", rules, "bob", "photos:delete", "album/2");
        check("no no rule", rules, "bob", "photos:edit", "album/3");
        check("no no rule", List.of(), "bob", "photos:edit", "album/3");
        check("no no rule", List.of(new Rule("empty", Effect.ALLOW, List.of(), List.of("*"), List.of("*"), Map.of())), "bob", "x", "y");
    }

    @Test
    void only_the_star_is_special() {
        var rules = List.of(rule("r", Effect.ALLOW, "*@dojo.example", "photos:*", "a*c/[x].txt"));
        check("yes r", rules, "ada@dojo.example", "photos:read", "abc/[x].txt");
        check("yes r", rules, "@dojo.example", "photos:", "a/b/c/[x].txt");
        check("no no rule", rules, "ada@dojoXexample", "photos:read", "abc/[x].txt");
        check("no no rule", rules, "ada@dojo.example.evil", "photos:read", "abc/[x].txt");
        check("no no rule", rules, "ada@dojo.example", "photos:read", "abc/x.txt");
        check("no no rule", rules, "ada@dojo.example", "Photos:read", "abc/[x].txt");
    }

    @Test
    void facts_of_the_request() {
        var rules = List.of(new Rule("with mfa", Effect.ALLOW, List.of("*"), List.of("*"), List.of("*"), Map.of("mfa", "true", "net", "office")));
        var policies = new Policies(rules);
        assertEquals(true, policies.check(new Request("a", "b", "c", Map.of("mfa", "true", "net", "office", "more", "x"))).allowed());
        assertEquals(false, policies.check(new Request("a", "b", "c", Map.of("mfa", "true"))).allowed());
        assertEquals(false, policies.check(new Request("a", "b", "c", Map.of("mfa", "false", "net", "office"))).allowed());
    }

    @Test
    void a_folder_for_every_user() {
        var rules = List.of(rule("home", Effect.ALLOW, "*", "files:*", "home/{user}/* shared/{user}"));
        check("yes home", rules, "ada", "files:write", "home/ada/notes.txt");
        check("yes home", rules, "ada", "files:write", "shared/ada");
        check("no no rule", rules, "ada", "files:write", "home/bob/notes.txt");
        check("no no rule", rules, "*", "files:write", "home/bob/notes.txt");
        check("yes home", rules, "*", "files:write", "home/*/notes.txt");
        check("no no rule", rules, "a.a", "files:write", "home/aba/notes.txt");
        check("yes home", rules, "$1\\E", "files:write", "home/$1\\E/notes.txt");
    }
}
