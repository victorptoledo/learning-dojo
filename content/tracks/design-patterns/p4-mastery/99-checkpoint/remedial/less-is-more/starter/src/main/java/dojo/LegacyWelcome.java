package dojo;

import java.util.List;

/** The old code: right, and much too clever. Do not change it. */
public final class LegacyWelcome {
    private static LegacyWelcome instance;
    private final GreetingFactory factory = new DayGreetingFactory();

    private LegacyWelcome() {}

    public static synchronized LegacyWelcome getInstance() {
        if (instance == null) {
            instance = new LegacyWelcome();
        }
        return instance;
    }

    public String greet(String name, int hour) {
        GreetingStrategy strategy = factory.create(hour);
        GreetingBuilder builder = new GreetingBuilder().withStrategy(strategy);
        new NameVisitor(name).visit(builder);
        return builder.build();
    }

    interface GreetingStrategy {
        boolean supports(int hour);

        String greeting();
    }

    abstract static class GreetingFactory {
        abstract GreetingStrategy create(int hour);
    }

    record RangeGreeting(int from, int to, String greeting) implements GreetingStrategy {
        @Override
        public boolean supports(int hour) {
            return hour >= from && hour < to;
        }
    }

    static class DayGreetingFactory extends GreetingFactory {
        private final List<GreetingStrategy> strategies = List.of(
                new RangeGreeting(5, 12, "Good morning"),
                new RangeGreeting(12, 18, "Good afternoon"),
                new RangeGreeting(18, 24, "Good evening"));

        @Override
        GreetingStrategy create(int hour) {
            int normal = Math.floorMod(hour, 24);
            return strategies.stream().filter(s -> s.supports(normal)).findFirst().orElse(strategies.getLast());
        }
    }

    static class GreetingBuilder {
        private GreetingStrategy strategy;
        private String name;

        GreetingBuilder withStrategy(GreetingStrategy strategy) {
            this.strategy = strategy;
            return this;
        }

        void acceptName(String name) {
            this.name = name;
        }

        String build() {
            return name == null ? strategy.greeting() + "!" : strategy.greeting() + ", " + name + "!";
        }
    }

    record NameVisitor(String name) {
        void visit(GreetingBuilder builder) {
            if (name != null && !name.isBlank()) {
                builder.acceptName(name.strip());
            }
        }
    }
}
