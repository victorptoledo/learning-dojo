package dojo.sessions;

import static dojo.sessions.Fakes.START;
import static dojo.sessions.Fakes.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.sessions.Fakes.FakeUsers;
import dojo.sessions.Fakes.TestClock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage3SessionsTest {

    private final TestClock clock = new TestClock();
    private final Auth auth = new Auth(new FakeUsers(), clock);

    private static Instant at(int minutes) {
        return START.plus(Duration.ofMinutes(minutes));
    }

    private List<String> ids(String username) {
        return auth.sessions(username).stream().map(Session::id).toList();
    }

    @Test
    void theSessionsOfAUserAreListedMostRecentlyUsedFirst() {
        TokenPair phone = auth.login("ana", "correct horse", "phone");
        clock.advance(Duration.ofMinutes(1));
        auth.login("bea", "battery staple", "tablet");
        clock.advance(Duration.ofMinutes(1));
        auth.login("ana", "correct horse", "laptop");
        clock.advance(Duration.ofMinutes(1));
        auth.login("Ana", "correct horse");
        clock.advance(Duration.ofMinutes(10));
        auth.refresh(phone.refreshToken());

        assertEquals(List.of(
                new Session("s1", "phone", at(0), at(13)),
                new Session("s4", "unknown", at(3), at(3)),
                new Session("s3", "laptop", at(2), at(2))), auth.sessions(" ANA"));
        assertEquals(List.of("s2"), ids("bea"));
        assertEquals(List.of(), ids("zoe"));
    }

    @Test
    void sessionsUsedAtTheSameMomentListTheNewestLoginFirst() {
        auth.login("ana", "correct horse", "a");
        auth.login("ana", "correct horse", "b");
        auth.login("ana", "correct horse", "c");
        assertEquals(List.of("s3", "s2", "s1"), ids("ana"));
    }

    @Test
    void endedAndRevokedSessionsAreNotListed() {
        TokenPair old = auth.login("ana", "correct horse", "old");
        clock.advance(Duration.ofDays(29));
        TokenPair stolen = auth.login("ana", "correct horse", "stolen");
        auth.login("ana", "correct horse", "kept");
        auth.refresh(stolen.refreshToken());
        reason(() -> auth.refresh(stolen.refreshToken()));
        assertEquals(List.of("s3", "s1"), ids("ana"));
        clock.advance(Duration.ofDays(1));
        assertEquals(List.of("s3"), ids("ana"));
        assertEquals(Optional.empty(), auth.authenticate(old.accessToken()));
    }

    @Test
    void logoutEndsOnlyTheCurrentSession() {
        TokenPair phone = auth.login("ana", "correct horse", "phone");
        TokenPair laptop = auth.login("ana", "correct horse", "laptop");
        auth.logout(phone.accessToken());
        assertEquals(Optional.empty(), auth.authenticate(phone.accessToken()));
        assertEquals("session revoked", reason(() -> auth.refresh(phone.refreshToken())));
        assertTrue(auth.authenticate(laptop.accessToken()).isPresent());
        assertEquals(List.of("s2"), ids("ana"));
        assertEquals("invalid token", reason(() -> auth.logout(phone.accessToken())));
        assertEquals("invalid token", reason(() -> auth.logout(laptop.refreshToken())));
    }

    @Test
    void logoutEverywhereEndsEverySessionOfTheUserAndCountsThem() {
        TokenPair phone = auth.login("ana", "correct horse", "phone");
        TokenPair laptop = auth.login("ana", "correct horse", "laptop");
        auth.login("ana", "correct horse", "tablet");
        TokenPair bea = auth.login("bea", "battery staple", "phone");
        auth.logout(laptop.accessToken());

        assertEquals(2, auth.logoutEverywhere(phone.accessToken()));
        assertEquals(List.of(), ids("ana"));
        assertEquals(Optional.empty(), auth.authenticate(phone.accessToken()));
        assertTrue(auth.authenticate(bea.accessToken()).isPresent());
        assertEquals("invalid token", reason(() -> auth.logoutEverywhere(phone.accessToken())));
    }

    @Test
    void aUserMayEndAnotherOfTheirSessions() {
        TokenPair phone = auth.login("ana", "correct horse", "phone");
        TokenPair laptop = auth.login("ana", "correct horse", "laptop");
        auth.revokeSession(laptop.accessToken(), "s1");
        assertEquals(Optional.empty(), auth.authenticate(phone.accessToken()));
        assertEquals(List.of("s2"), ids("ana"));
    }

    @Test
    void someoneElsesSessionIsNotFoundRatherThanForbidden() {
        auth.login("ana", "correct horse", "phone");
        TokenPair bea = auth.login("bea", "battery staple", "phone");
        assertEquals("session not found", reason(() -> auth.revokeSession(bea.accessToken(), "s1")));
        assertEquals("session not found", reason(() -> auth.revokeSession(bea.accessToken(), "s99")));
        assertEquals("session not found", reason(() -> auth.revokeSession(bea.accessToken(), null)));
        assertEquals(List.of("s1"), ids("ana"));
        auth.revokeSession(bea.accessToken(), "s2");
        assertEquals("invalid token", reason(() -> auth.revokeSession(bea.accessToken(), "s2")));
    }

    @Test
    void anEndedSessionIsNotFound() {
        TokenPair phone = auth.login("ana", "correct horse", "phone");
        TokenPair laptop = auth.login("ana", "correct horse", "laptop");
        auth.logout(phone.accessToken());
        assertEquals("session not found", reason(() -> auth.revokeSession(laptop.accessToken(), "s1")));
    }

    @Test
    void aSixthLoginEndsTheLeastRecentlyUsedSession() {
        TokenPair first = auth.login("ana", "correct horse", "d1");
        clock.advance(Duration.ofMinutes(1));
        TokenPair second = auth.login("ana", "correct horse", "d2");
        for (int i = 3; i <= 5; i++) {
            clock.advance(Duration.ofMinutes(1));
            auth.login("ana", "correct horse", "d" + i);
        }
        clock.advance(Duration.ofMinutes(1));
        auth.refresh(first.refreshToken()); // d1 is now the most recently used
        clock.advance(Duration.ofMinutes(1));
        auth.login("ana", "correct horse", "d6");

        assertEquals(List.of("s6", "s1", "s5", "s4", "s3"), ids("ana"));
        assertEquals(Optional.empty(), auth.authenticate(second.accessToken()));
        assertEquals("session revoked", reason(() -> auth.refresh(second.refreshToken())));
    }

    @Test
    void endedSessionsDoNotCountTowardsTheLimit() {
        for (int i = 1; i <= 5; i++) {
            TokenPair pair = auth.login("ana", "correct horse", "d" + i);
            if (i == 1) {
                auth.logout(pair.accessToken());
            }
        }
        auth.login("ana", "correct horse", "d6");
        assertEquals(List.of("s6", "s5", "s4", "s3", "s2"), ids("ana"));
    }
}
