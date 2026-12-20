package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class WebhookHandlerTest {
    @Mock
    WebhookVerifier verifier;

    @Mock
    EventLog log;

    @Mock
    Alerts alerts;

    Handler handler;

    @BeforeEach
    void setUp() {
        handler = HandlerFactory.create(verifier, log, alerts);
    }

    @Test
    void a_new_valid_event_is_recorded_under_the_digest_of_its_payload() {
        when(verifier.verify("{\"id\":1}", "h")).thenReturn(Verdict.VALID);
        String id = Digests.sha256Hex("{\"id\":1}");
        when(log.seen(id)).thenReturn(false);

        assertEquals(Outcome.ACCEPTED, handler.handle("{\"id\":1}", "h"));
        verify(log).record(id, "{\"id\":1}");
        verifyNoInteractions(alerts);
    }

    @Test
    void a_seen_event_is_a_duplicate_and_is_not_recorded_again() {
        when(verifier.verify("{}", "h")).thenReturn(Verdict.VALID);
        when(log.seen(Digests.sha256Hex("{}"))).thenReturn(true);

        assertEquals(Outcome.DUPLICATE, handler.handle("{}", "h"));
        verify(log, never()).record(any(), any());
    }

    @Test
    void a_forged_request_is_rejected_and_paged() {
        when(verifier.verify("{}", "bad")).thenReturn(Verdict.FORGED);

        assertEquals(Outcome.REJECTED, handler.handle("{}", "bad"));
        verify(alerts).forgery("bad");
        verifyNoInteractions(log);
    }

    @Test
    void a_stale_request_is_rejected_quietly() {
        when(verifier.verify("{}", "old")).thenReturn(Verdict.STALE);

        assertEquals(Outcome.REJECTED, handler.handle("{}", "old"));
        verifyNoInteractions(log, alerts);
    }

    @Test
    void a_malformed_request_is_rejected_quietly() {
        when(verifier.verify("{}", "???")).thenReturn(Verdict.MALFORMED);

        assertEquals(Outcome.REJECTED, handler.handle("{}", "???"));
        verifyNoInteractions(log, alerts);
    }
}
