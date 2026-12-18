package dojo.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;

import dojo.webhooks.Signature.Result;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class Stage1SignatureTest {

    private static final String BODY = "{\"id\":\"evt_1\"}";
    private static final long T = 1_700_000_000L;
    private static final String OLD = "c89214b5b5da833daed6f0b8c5bb6bd58cea9022bd80ccc78230f3942d632925";
    private static final String NEW = "f3ac0c93c23f69e2e6046d7f0e2c82c93d0403de0f8651457189ab70fbbfcaae";

    @Test
    void signIsHmacSha256OverTimestampDotBody() {
        assertEquals("t=1700000000,v1=" + OLD, Signature.sign("whsec_test", T, BODY));
    }

    @Test
    void aFreshCorrectSignatureIsValid() {
        assertEquals(Result.VALID, Signature.verify("t=1700000000,v1=" + OLD, BODY, List.of("whsec_test"), T + 10));
        assertEquals(Result.VALID, Signature.verify(" t=1700000000 , v1=" + OLD + " ", BODY, List.of("whsec_test"), T));
    }

    @Test
    void anyBodyChangeBreaksIt() {
        assertEquals(Result.BAD_SIGNATURE, Signature.verify("t=1700000000,v1=" + OLD, "{\"id\":\"evt_2\"}", List.of("whsec_test"), T));
        assertEquals(Result.BAD_SIGNATURE, Signature.verify("t=1700000000,v1=" + OLD, BODY, List.of("other"), T));
    }

    @Test
    void theTimestampIsSignedToo() {
        assertEquals(Result.BAD_SIGNATURE, Signature.verify("t=1700000001,v1=" + OLD, BODY, List.of("whsec_test"), T));
    }

    @Test
    void oldDeliveriesAreRefusedAsReplays() {
        String header = Signature.sign("whsec_test", T, BODY);
        assertEquals(Result.VALID, Signature.verify(header, BODY, List.of("whsec_test"), T + 300));
        assertEquals(Result.STALE, Signature.verify(header, BODY, List.of("whsec_test"), T + 301));
        assertEquals(Result.STALE, Signature.verify(header, BODY, List.of("whsec_test"), T - 301));
    }

    @Test
    void rotationAcceptsEitherSecretAndEitherSignature() {
        String both = "t=1700000000,v1=" + NEW + ",v1=" + OLD;
        assertEquals(Result.VALID, Signature.verify(both, BODY, List.of("whsec_test"), T));
        assertEquals(Result.VALID, Signature.verify(both, BODY, List.of("whsec_new"), T));
        assertEquals(Result.VALID, Signature.verify("t=1700000000,v1=" + NEW, BODY, List.of("whsec_test", "whsec_new"), T));
    }

    @Test
    void unknownSchemesAreIgnored() {
        assertEquals(Result.VALID, Signature.verify("t=1700000000,v0=abc,v1=" + OLD, BODY, List.of("whsec_test"), T));
    }

    @ParameterizedTest
    @ValueSource(strings = {"", "v1=" + OLD, "t=1700000000", "t=abc,v1=" + OLD, "t=1700000000,v1=XYZ",
        "t=1700000000,t=1700000000,v1=" + OLD, "t=1700000000;v1=" + OLD, "garbage"})
    void malformedHeaders(String header) {
        assertEquals(Result.MALFORMED, Signature.verify(header, BODY, List.of("whsec_test"), T));
    }

    @Test
    void aMissingHeaderIsMalformed() {
        assertEquals(Result.MALFORMED, Signature.verify(null, BODY, List.of("whsec_test"), T));
    }
}
