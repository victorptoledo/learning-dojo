package dojo.library;

import java.util.List;
import java.util.function.Supplier;

/** A member of the library. Their loans come from a supplier, so whoever builds a member decides when they load. */
public final class Member {

    public enum Category { STUDENT, ADULT, SENIOR }

    private final String id;
    private final String name;
    private final Category category;
    private final Supplier<List<Loan>> loans;

    public Member(String id, String name, Category category, Supplier<List<Loan>> loans) {
        this.id = id;
        this.name = name;
        this.category = category;
        this.loans = loans;
    }

    public String id() {
        return id;
    }

    public String name() {
        return name;
    }

    public Category category() {
        return category;
    }

    public List<Loan> loans() {
        return loans.get();
    }
}
