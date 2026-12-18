package dojo.lifecycle;

/** One difference between two versions of an API, and whether it can break an existing client. */
public record Change(String kind, String where, boolean breaking) {}
