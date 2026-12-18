package dojo.library;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;

/** A business rule about loans that can be checked in memory and translated to SQL. See README.md. */
public sealed interface LoanSpec {

    record Overdue(LocalDate today) implements LoanSpec {}

    record ByMember(String member) implements LoanSpec {}

    record ForBook(String isbn) implements LoanSpec {}

    record And(LoanSpec left, LoanSpec right) implements LoanSpec {}

    record Or(LoanSpec left, LoanSpec right) implements LoanSpec {}

    record Not(LoanSpec inner) implements LoanSpec {}

    record Sql(String where, List<Object> params) {}

    static LoanSpec overdue(LocalDate today) {
        return new Overdue(today);
    }

    static LoanSpec byMember(String member) {
        return new ByMember(member);
    }

    static LoanSpec forBook(String isbn) {
        return new ForBook(isbn);
    }

    default LoanSpec and(LoanSpec other) {
        return new And(this, other);
    }

    default LoanSpec or(LoanSpec other) {
        return new Or(this, other);
    }

    default LoanSpec not() {
        return new Not(this);
    }

    default boolean test(Loan loan) {
        return switch (this) {
            case Overdue o -> !loan.returned() && loan.due().isBefore(o.today());
            case ByMember m -> Objects.equals(loan.member(), m.member());
            case ForBook b -> Objects.equals(loan.isbn(), b.isbn());
            case And a -> a.left().test(loan) && a.right().test(loan);
            case Or o -> o.left().test(loan) || o.right().test(loan);
            case Not n -> !n.inner().test(loan);
        };
    }

    default List<Loan> filter(List<Loan> loans) {
        return loans.stream().filter(this::test).toList();
    }

    default Sql toSql() {
        List<Object> params = new ArrayList<>();
        String where = render(this, params);
        return new Sql(where, List.copyOf(params));
    }

    private static String render(LoanSpec spec, List<Object> params) {
        return switch (spec) {
            case Overdue o -> {
                params.add(o.today());
                yield "returned = false AND due < ?";
            }
            case ByMember m -> {
                params.add(m.member());
                yield "member = ?";
            }
            case ForBook b -> {
                params.add(b.isbn());
                yield "isbn = ?";
            }
            case And a -> "(" + render(a.left(), params) + ") AND (" + render(a.right(), params) + ")";
            case Or o -> "(" + render(o.left(), params) + ") OR (" + render(o.right(), params) + ")";
            case Not n -> "NOT (" + render(n.inner(), params) + ")";
        };
    }
}
