package dojo.library;

import java.util.List;

/** Port: where loans are kept. */
public interface LoanStore {

    List<Loan> openLoans(String member);

    String nextId();

    void save(Loan loan);
}
