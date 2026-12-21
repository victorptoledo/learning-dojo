package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Event.Deposit;
import dojo.Event.Transfer;
import dojo.Event.Withdrawal;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class LedgerGradingTest {
    private static final List<Event> DAY = List.of(
            new Deposit("alice", 500),
            new Transfer("alice", "bob", 300),
            new Withdrawal("carol", 50),
            new Deposit("bob", 20),
            new Withdrawal("alice", 100));

    @Test
    void describes_every_kind_of_event() {
        assertEquals("deposit 500 to alice", Ledger.describe(new Deposit("alice", 500)));
        assertEquals("withdrawal 200 from bob", Ledger.describe(new Withdrawal("bob", 200)));
        assertEquals("transfer 300 from alice to bob", Ledger.describe(new Transfer("alice", "bob", 300)));
    }

    @Test
    void balances_add_deposits_and_subtract_withdrawals() {
        Map<String, Long> balances = Ledger.balances(DAY);
        assertEquals(100L, balances.get("alice"));
        assertEquals(320L, balances.get("bob"));
        assertEquals(-50L, balances.get("carol"));
        assertEquals(3, balances.size());
    }

    @Test
    void balances_keep_the_order_in_which_accounts_first_appear() {
        assertEquals(List.of("alice", "bob", "carol"), new ArrayList<>(Ledger.balances(DAY).keySet()));
        List<Event> transferFirst = List.of(new Transfer("zed", "amy", 10), new Deposit("amy", 5));
        assertEquals(List.of("zed", "amy"), new ArrayList<>(Ledger.balances(transferFirst).keySet()));
    }

    @Test
    void balances_of_no_events_are_empty_and_unmodifiable() {
        assertEquals(Map.of(), Ledger.balances(List.of()));
        Map<String, Long> balances = Ledger.balances(DAY);
        assertThrows(UnsupportedOperationException.class, () -> balances.put("dave", 1L));
    }

    @Test
    void newest_returns_the_last_events_newest_first() {
        assertEquals(List.of(new Withdrawal("alice", 100), new Deposit("bob", 20)), Ledger.newest(DAY, 2));
        assertEquals(List.of(), Ledger.newest(DAY, 0));
        assertEquals(5, Ledger.newest(DAY, 9).size());
        assertEquals(new Deposit("alice", 500), Ledger.newest(DAY, 9).get(4));
        assertEquals(List.of(), Ledger.newest(List.of(), 3));
    }

    @Test
    void newest_rejects_a_negative_count() {
        assertThrows(IllegalArgumentException.class, () -> Ledger.newest(DAY, -1));
    }

    @Test
    void newest_is_an_unmodifiable_copy() {
        List<Event> events = new ArrayList<>(DAY);
        List<Event> newest = Ledger.newest(events, 2);
        events.add(new Deposit("dave", 1));
        assertEquals(new Withdrawal("alice", 100), newest.get(0));
        assertThrows(UnsupportedOperationException.class, () -> newest.add(new Deposit("eve", 1)));
    }
}
