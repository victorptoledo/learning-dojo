package dojo.guard;

/** One class using another, by fully qualified name: "shop.domain.Order" uses "shop.adapters.Db". */
public record Dependency(String from, String to) {}
