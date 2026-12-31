package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Function;
import java.util.function.Predicate;
import java.util.function.Supplier;

/** A chain of small steps. */
public class Pipe<A, B> {
    /** Makes fresh steps for every run. */
    private final Supplier<Step<A, B>> steps;

    private Pipe(Supplier<Step<A, B>> steps) {
        this.steps = steps;
    }

    /** Two steps that work as one. */
    private record Chain<A, B, C>(Step<A, B> first, Step<B, C> second) implements Step<A, C> {
        @Override
        public void take(A value, Consumer<C> out) {
            first.take(value, middle -> second.take(middle, out));
        }

        @Override
        public void finish(Consumer<C> out) {
            first.finish(middle -> second.take(middle, out));
            second.finish(out);
        }
    }

    private static final class Batch<B> implements Step<B, List<B>> {
        private final int size;
        private List<B> batch = new ArrayList<>();

        Batch(int size) {
            this.size = size;
        }

        @Override
        public void take(B value, Consumer<List<B>> out) {
            batch.add(value);
            if (batch.size() == size) {
                send(out);
            }
        }

        @Override
        public void finish(Consumer<List<B>> out) {
            if (!batch.isEmpty()) {
                send(out);
            }
        }

        private void send(Consumer<List<B>> out) {
            List<B> full = batch;
            batch = new ArrayList<>();
            out.accept(full);
        }
    }

    public static <A> Pipe<A, A> start() {
        return new Pipe<>(() -> (value, out) -> out.accept(value));
    }

    private <C> Pipe<A, C> add(Supplier<Step<B, C>> next) {
        return new Pipe<>(() -> new Chain<>(steps.get(), next.get()));
    }

    public <C> Pipe<A, C> map(Function<B, C> f) {
        return add(() -> (value, out) -> out.accept(f.apply(value)));
    }

    public Pipe<A, B> filter(Predicate<B> p) {
        return add(() -> (value, out) -> {
            if (p.test(value)) {
                out.accept(value);
            }
        });
    }

    public <C> Pipe<A, C> split(Function<B, List<C>> f) {
        return add(() -> (value, out) -> f.apply(value).forEach(out));
    }

    public Pipe<A, List<B>> batch(int size) {
        if (size < 1) {
            throw new IllegalArgumentException("size " + size);
        }
        return add(() -> new Batch<>(size));
    }

    public <C> Pipe<A, C> then(Pipe<B, C> next) {
        return add(next.steps);
    }

    public List<B> run(Iterable<A> values) {
        List<B> result = new ArrayList<>();
        Step<A, B> step = steps.get();
        for (A value : values) {
            step.take(value, result::add);
        }
        step.finish(result::add);
        return result;
    }
}
