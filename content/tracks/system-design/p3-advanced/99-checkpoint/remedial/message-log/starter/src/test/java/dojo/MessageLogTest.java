package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class MessageLogTest {
    @Test
    void a_balance_from_two_messages() {
        var log = new MessageLog(1);
        log.append("ada", "100");
        log.append("ada", "-30");
        var balances = new Balances(log, "bank");
        assertEquals(2, balances.run(0));
        assertEquals(70, balances.of("ada"));
        assertEquals(0, log.lag("bank"));
    }
}
