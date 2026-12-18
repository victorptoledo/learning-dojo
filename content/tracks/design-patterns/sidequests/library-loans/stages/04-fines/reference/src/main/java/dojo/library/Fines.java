package dojo.library;

import java.time.Clock;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/** Chooses the fine policy by the member's category and applies it to their late loans. See README.md. */
public final class Fines {

    private final Map<Member.Category, FinePolicy> policies;
    private final Clock clock;

    public Fines(Map<Member.Category, FinePolicy> policies, Clock clock) {
        this.policies = new EnumMap<>(policies);
        this.clock = clock;
    }

    private FinePolicy policyFor(Member member) {
        FinePolicy policy = policies.get(member.category());
        if (policy == null) {
            throw new IllegalStateException("no fine policy for " + member.category());
        }
        return policy;
    }

    public List<String> statement(Member member) {
        FinePolicy policy = policyFor(member);
        LocalDate today = LocalDate.now(clock);
        List<String> lines = new ArrayList<>();
        member.loans().stream()
                .filter(l -> !l.returned() && l.due().isBefore(today))
                .sorted(Comparator.comparing(Loan::due).thenComparing(Loan::id))
                .forEach(l -> {
                    long days = ChronoUnit.DAYS.between(l.due(), today);
                    lines.add(l.id() + ": " + days + " days, " + policy.cents(days) + " cents");
                });
        return lines;
    }

    public long due(Member member) {
        FinePolicy policy = policyFor(member);
        LocalDate today = LocalDate.now(clock);
        return member.loans().stream()
                .filter(l -> !l.returned() && l.due().isBefore(today))
                .mapToLong(l -> policy.cents(ChronoUnit.DAYS.between(l.due(), today)))
                .sum();
    }
}
