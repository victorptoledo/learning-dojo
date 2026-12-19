package dojo.tsdb;

/** One step of a downsampled range: the bucket's start time and its aggregated value. */
public record Bucket(long start, double value) {}
