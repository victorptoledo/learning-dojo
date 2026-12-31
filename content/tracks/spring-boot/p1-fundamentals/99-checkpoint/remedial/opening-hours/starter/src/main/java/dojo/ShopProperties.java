package dojo;

import java.time.DayOfWeek;
import java.time.LocalTime;
import java.util.Set;

// todo: bind to "shop", and check the values
public record ShopProperties(LocalTime opens, LocalTime closes, Set<DayOfWeek> closedOn) {}
