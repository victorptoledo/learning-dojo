package dojo.sessions;

import static dojo.sessions.Fakes.START;
import static dojo.sessions.Fakes.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.sessions.Fakes.FakeUsers;
import dojo.sessions.Fakes.TestClock;
import java.time.Duration;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.junit.jupiter.api.Test;

class Stage1LoginTest {

    private final TestClock clock = new TestClock();
    private final FakeUsers users = new FakeUsers();
    private final Auth auth = new Auth(users, clock);

    @Test
    void aLoginGivesTwoDifferentRandomTokensWithTheirExpiries() {
        TokenPair pair = auth.login("ana", "correct horse");
        assertTrue(pair.accessToken().matches("[A-Za-z0-9_-]{43}"), pair.accessToken());
        assertTrue(pair.refreshToken().matches("[A-Za-z0-9_-]{43}"), pair.refreshToken());
        assertNotEquals(pair.accessToken(), pair.refreshToken());
        assertEquals(START.plus(Duration.ofMinutes(15)), pair.accessExpiresAt());
        assertEquals(START.plus(Duration.ofDays(7)), pair.refreshExpiresAt());
    }

    @Test
    void tokensAreNeverRepeated() {
        Set<String> seen = new HashSet<>();
        for (int i = 0; i < 50; i++) {
            TokenPair pair = auth.login("ana", "correct horse");
            assertTrue(seen.add(pair.accessToken()));
            assertTrue(seen.add(pair.refreshToken()));
        }
    }

    @Test
    void theAccessTokenNamesTheUserAndTheSession() {
        TokenPair first = auth.login("ana", "correct horse");
        TokenPair second = auth.login("bea", "battery staple");
        assertEquals(Optional.of(new Principal("ana", "s1")), auth.authenticate(first.accessToken()));
        assertEquals(Optional.of(new Principal("bea", "s2")), auth.authenticate(second.accessToken()));
    }

    @Test
    void theAccessTokenStopsWorkingWhenItExpires() {
        TokenPair pair = auth.login("ana", "correct horse");
        clock.advance(Duration.ofMinutes(15).minusSeconds(1));
        assertTrue(auth.authenticate(pair.accessToken()).isPresent());
        clock.advance(Duration.ofSeconds(1));
        assertEquals(Optional.empty(), auth.authenticate(pair.accessToken()));
    }

    @Test
    void unknownTokensAndRefreshTokensAreNotAccessTokens() {
        TokenPair pair = auth.login("ana", "correct horse");
        assertEquals(Optional.empty(), auth.authenticate(null));
        assertEquals(Optional.empty(), auth.authenticate(""));
        assertEquals(Optional.empty(), auth.authenticate("not-a-token"));
        assertEquals(Optional.empty(), auth.authenticate(pair.refreshToken()));
    }

    @Test
    void anUnknownUserAndAWrongPasswordGetTheSameAnswer() {
        assertEquals("invalid credentials", reason(() -> auth.login("ana", "wrong")));
        assertEquals("invalid credentials", reason(() -> auth.login("zoe", "correct horse")));
        assertEquals("invalid credentials", reason(() -> auth.login(null, "x")));
        assertEquals("invalid credentials", reason(() -> auth.login("ana", null)));
    }

    @Test
    void usernamesAreTrimmedAndLowerCased() {
        TokenPair pair = auth.login("  Ana ", "correct horse");
        assertEquals("ana", auth.authenticate(pair.accessToken()).orElseThrow().username());
        assertEquals(List.of("ana"), users.calls);
    }

    @Test
    void fiveFailuresLockTheUsernameWithoutAskingTheDirectory() {
        for (int i = 0; i < 5; i++) {
            assertEquals("invalid credentials", reason(() -> auth.login("ana", "guess")));
            clock.advance(Duration.ofMinutes(1));
        }
        int calls = users.calls.size();
        assertEquals("locked", reason(() -> auth.login("ana", "correct horse")));
        assertEquals("locked", reason(() -> auth.login("ANA", "guess")));
        assertEquals(calls, users.calls.size(), "a locked login must not reach the password check");
        // another user is not affected
        auth.login("bea", "battery staple");
    }

    @Test
    void theLockSlidesWithTheFifteenMinuteWindow() {
        for (int i = 0; i < 5; i++) {
            reason(() -> auth.login("ana", "guess"));
            clock.advance(Duration.ofMinutes(1));
        }
        // failures at 0, 1, 2, 3 and 4 minutes; now it is 5 minutes after the first
        clock.set(START.plus(Duration.ofMinutes(15)).minusSeconds(1));
        assertEquals("locked", reason(() -> auth.login("ana", "correct horse")));
        clock.set(START.plus(Duration.ofMinutes(15)));
        // the first failure left the window: four remain, so one more attempt is allowed
        assertEquals("invalid credentials", reason(() -> auth.login("ana", "guess")));
        assertEquals("locked", reason(() -> auth.login("ana", "correct horse")));
    }

    @Test
    void aSuccessfulLoginForgetsThePastFailures() {
        for (int i = 0; i < 4; i++) {
            reason(() -> auth.login("ana", "guess"));
        }
        auth.login("ana", "correct horse");
        for (int i = 0; i < 4; i++) {
            assertEquals("invalid credentials", reason(() -> auth.login("ana", "guess")));
        }
        auth.login("ana", "correct horse");
    }
}
