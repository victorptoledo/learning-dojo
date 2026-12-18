package dojo.library;

import java.time.Clock;
import java.time.LocalDate;

/** The application service: lends a book using only ports, so it runs the same against fakes and real systems. */
public final class LendBook {

    public static final int LOAN_DAYS = 21;
    public static final int MAX_OPEN_LOANS = 3;

    private final Catalog catalog;
    private final LoanStore loans;
    private final Clock clock;
    private final Notifier notifier;

    public LendBook(Catalog catalog, LoanStore loans, Clock clock, Notifier notifier) {
        this.catalog = catalog;
        this.loans = loans;
        this.clock = clock;
        this.notifier = notifier;
    }

    public Loan lend(String isbn13, String member) {
        Catalog.Entry entry = catalog.byIsbn(isbn13).orElseThrow(() -> new IllegalArgumentException("unknown book " + isbn13));
        LocalDate today = LocalDate.now(clock);
        var open = loans.openLoans(member);
        if (open.size() >= MAX_OPEN_LOANS) {
            throw new IllegalStateException(member + " already has " + open.size() + " books");
        }
        if (open.stream().anyMatch(LoanSpec.overdue(today)::test)) {
            throw new IllegalStateException(member + " has an overdue book");
        }
        Loan loan = new Loan(loans.nextId(), entry.isbn13(), member, today.plusDays(LOAN_DAYS), false);
        loans.save(loan);
        notifier.send(member, "\"" + entry.title() + "\" is due back on " + loan.due());
        return loan;
    }
}
