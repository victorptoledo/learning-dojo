package dojo.sessions;

import static dojo.sessions.Fakes.START;
import static dojo.sessions.Fakes.reason;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import dojo.sessions.Fakes.FakeUsers;
import dojo.sessions.Fakes.TestClock;
import java.time.Duration;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class Stage2RefreshTest {

    private final TestClock clock = new TestClock();
    private final Auth auth = new Auth(new FakeUsers(), clock);

    @Test
    void aRefreshGivesANewPairInTheSameSession() {
        TokenPair first = auth.login("ana", "correct horse");
        clock.advance(Duration.ofMinutes(20));
        TokenPair second = auth.refresh(first.refreshToken());
        assertNotEquals(first.accessToken(), second.accessToken());
        assertNotEquals(first.refreshToken(), second.refreshToken());
        assertEquals(clock.instant().plus(Duration.ofMinutes(15)), second.accessExpiresAt());
        assertEquals(clock.instant().plus(Duration.ofDays(7)), second.refreshExpiresAt());
        assertEquals(Optional.of(new Principal("ana", "s1")), auth.authenticate(second.accessToken()));
    }

    @Test
    void aRefreshTokenIsCheckedBeforeAnythingElse() {
        TokenPair pair = auth.login("ana", "correct horse");
        assertEquals("invalid token", reason(() -> auth.refresh(null)));
        assertEquals("invalid token", reason(() -> auth.refresh("made-up")));
        assertEquals("invalid token", reason(() -> auth.refresh(pair.accessToken())));
    }

    @Test
    void aRefreshTokenExpiresAfterSevenDaysUnused() {
        TokenPair pair = auth.login("ana", "correct horse");
        clock.advance(Duration.ofDays(7));
        assertEquals("expired", reason(() -> auth.refresh(pair.refreshToken())));
    }

    @Test
    void refreshingEveryDayCannotKeepASessionPastThirtyDays() {
        TokenPair pair = auth.login("ana", "correct horse");
        for (int day = 1; day <= 29; day++) {
            clock.advance(Duration.ofDays(1));
            pair = auth.refresh(pair.refreshToken());
        }
        // day 29: the new refresh token ends with the session, one day later
        assertEquals(START.plus(Duration.ofDays(30)), pair.refreshExpiresAt());
        clock.advance(Duration.ofDays(1));
        TokenPair last = pair;
        assertEquals("expired", reason(() -> auth.refresh(last.refreshToken())));
    }

    @Test
    void theOldAccessTokenKeepsWorkingUntilItExpires() {
        TokenPair first = auth.login("ana", "correct horse");
        clock.advance(Duration.ofMinutes(5));
        auth.refresh(first.refreshToken());
        assertTrue(auth.authenticate(first.accessToken()).isPresent());
    }

    @Test
    void reusingARefreshTokenRevokesTheWholeSession() {
        TokenPair stolen = auth.login("ana", "correct horse");
        clock.advance(Duration.ofMinutes(1));
        TokenPair rotated = auth.refresh(stolen.refreshToken()); // the real client rotates
        clock.advance(Duration.ofMinutes(1));

        assertEquals("reuse detected", reason(() -> auth.refresh(stolen.refreshToken()))); // the thief tries
        assertEquals(Optional.empty(), auth.authenticate(rotated.accessToken()));
        assertEquals(Optional.empty(), auth.authenticate(stolen.accessToken()));
        assertEquals("session revoked", reason(() -> auth.refresh(rotated.refreshToken())));
        assertEquals("session revoked", reason(() -> auth.refresh(stolen.refreshToken())));
    }

    @Test
    void reuseIsDetectedEvenAfterTheOldTokenWouldHaveExpired() {
        TokenPair first = auth.login("ana", "correct horse");
        clock.advance(Duration.ofDays(1));
        TokenPair second = auth.refresh(first.refreshToken());
        clock.advance(Duration.ofDays(7));
        assertEquals("reuse detected", reason(() -> auth.refresh(first.refreshToken())));
        assertEquals("session revoked", reason(() -> auth.refresh(second.refreshToken())));
    }

    @Test
    void aRevokedSessionLeavesTheOtherSessionsAlone() {
        TokenPair phone = auth.login("ana", "correct horse");
        TokenPair laptop = auth.login("ana", "correct horse");
        auth.refresh(phone.refreshToken());
        reason(() -> auth.refresh(phone.refreshToken()));
        assertEquals(Optional.of(new Principal("ana", "s2")), auth.authenticate(laptop.accessToken()));
        auth.refresh(laptop.refreshToken());
    }
}
