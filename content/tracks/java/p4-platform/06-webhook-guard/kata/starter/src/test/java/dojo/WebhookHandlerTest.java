package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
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
    void a_forged_request_is_rejected_and_paged() {
        when(verifier.verify("{}", "bad")).thenReturn(Verdict.FORGED);

        assertEquals(Outcome.REJECTED, handler.handle("{}", "bad"));
        verify(alerts).forgery("bad");
        verifyNoInteractions(log);
    }

    // Yours: pin down every other path. See README.md.
}
