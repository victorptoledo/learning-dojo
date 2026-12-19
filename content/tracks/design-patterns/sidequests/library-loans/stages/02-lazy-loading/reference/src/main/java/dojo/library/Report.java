package dojo.library;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

/** The overdue report, in three queries however many members it covers. See README.md. */
public final class Report {

    private Report() {}

    public static List<String> overdue(Session session, Collection<String> memberIds, LocalDate today) {
        List<Member> members = session.members(memberIds);
        session.preloadLoans(members);
        List<Loan> late = members.stream()
                .flatMap(m -> m.loans().stream())
                .filter(l -> !l.returned() && l.due().isBefore(today))
                .toList();
        Map<String, Book> books = session.books(late.stream().map(Loan::isbn).distinct().toList()).stream()
                .collect(Collectors.toMap(Book::isbn, Function.identity()));
        Map<String, Member> byId = members.stream().collect(Collectors.toMap(Member::id, Function.identity()));
        return late.stream()
                .sorted(Comparator.comparing(Loan::member).thenComparing(Loan::due).thenComparing(Loan::id))
                .map(l -> byId.get(l.member()).name() + ": "
                        + (books.containsKey(l.isbn()) ? books.get(l.isbn()).title() : "unknown book " + l.isbn())
                        + " (due " + l.due() + ", " + ChronoUnit.DAYS.between(l.due(), today) + " days late)")
                .toList();
    }
}
