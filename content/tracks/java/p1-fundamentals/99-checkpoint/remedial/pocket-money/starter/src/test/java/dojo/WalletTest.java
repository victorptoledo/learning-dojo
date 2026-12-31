package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class WalletTest {
    @Test
    void the_balance_of_a_month() {
        var march = new Month("March",
                List.of(new Entry.Earned("grandma", 500), new Entry.Spent("snacks", 120), new Entry.Moved(300)));
        assertEquals(80, Wallet.balance(march));
    }
}
