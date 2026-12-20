package dojo.tsdb;

/** How a bucket of points becomes one value. */
public enum Aggregate {
    COUNT,
    SUM,
    MIN,
    MAX,
    AVG,
    LAST
}
