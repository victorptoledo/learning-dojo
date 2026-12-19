package dojo.tsdb;

import dojo.tsdb.Points.Point;
import java.util.List;

/** The points of a store's series, for the contract tests. */
final class StorePoints {
    private StorePoints() {}

    static List<Point> of(Store store, String name, long from, long to) {
        Points points = new Points();
        store.range(name, from, to, points);
        return points.list;
    }
}
