package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

import dojo.Entry.Earned;
import dojo.Entry.Moved;
import dojo.Entry.Spent;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class WalletGradingTest {
    private static Month month(Entry... entries) {
        return new Month("March", List.of(entries));
    }

    private static void refused(Runnable make) {
        assertThrows(IllegalArgumentException.class, make::run);
    }

    @Test
    void amounts_must_be_positive() {
        refused(() -> new Earned("grandma", 0));
        refused(() -> new Spent("snacks", -5));
        refused(() -> new Moved(0));
    }

    @Test
    void texts_must_not_be_blank() {
        refused(() -> new Earned(null, 5));
        refused(() -> new Earned(" ", 5));
        refused(() -> new Spent("", 5));
        refused(() -> new Spent(null, 5));
    }

    @Test
    void texts_are_stripped() {
        assertEquals(new Spent("snacks", 5), new Spent("  snacks ", 5));
        assertEquals("grandma", new Earned(" grandma", 5).from());
    }

    @Test
    void a_month_keeps_its_own_unmodifiable_list() {
        List<Entry> entries = new ArrayList<>(List.of(new Moved(1)));
        var march = new Month("March", entries);
        entries.add(new Moved(2));
        assertEquals(1, march.entries().size());
        assertThrows(UnsupportedOperationException.class, () -> march.entries().add(new Moved(3)));
    }

    @Test
    void the_balance_may_be_negative() {
        assertEquals(-20, Wallet.balance(month(new Earned("job", 100), new Spent("toys", 90), new Moved(30))));
        assertEquals(0, Wallet.balance(month()));
    }

    @Test
    void describes_each_entry() {
        assertEquals("+500 from grandma", Wallet.describe(new Earned("grandma", 500)));
        assertEquals("-120 for snacks", Wallet.describe(new Spent("snacks", 120)));
        assertEquals("-300 to the piggy bank", Wallet.describe(new Moved(300)));
    }

    @Test
    void adds_up_each_category_in_order() {
        var spent = Wallet.spentByCategory(month(new Spent("toys", 90), new Spent("books", 40),
                new Earned("job", 900), new Spent("toys", 10)));
        assertEquals("{books=40, toys=100}", spent.toString());
    }

    @Test
    void the_biggest_expense_is_the_first_on_a_tie() {
        var first = new Spent("toys", 90);
        assertSame(first, Wallet.biggest(month(new Spent("books", 40), first, new Spent("games", 90))));
        assertNull(Wallet.biggest(month(new Earned("job", 900), new Moved(100))));
    }
}
