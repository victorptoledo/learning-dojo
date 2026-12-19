package dojo.tsdb;

import java.util.ArrayList;
import java.util.List;

/** Collects points for the contract tests. */
final class Points implements PointConsumer {
    record Point(long time, double value) {}

    final List<Point> list = new ArrayList<>();

    @Override
    public void accept(long time, double value) {
        list.add(new Point(time, value));
    }

    static List<Point> of(Chunk chunk) {
        Points points = new Points();
        chunk.forEach(points);
        return points.list;
    }
}
