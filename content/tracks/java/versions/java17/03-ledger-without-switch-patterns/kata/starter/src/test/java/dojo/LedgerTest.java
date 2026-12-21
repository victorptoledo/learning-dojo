package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class LedgerTest {
    @Test
    void describes_a_deposit() {
        assertEquals("deposit 500 to alice", Ledger.describe(new Event.Deposit("alice", 500)));
    }
}
