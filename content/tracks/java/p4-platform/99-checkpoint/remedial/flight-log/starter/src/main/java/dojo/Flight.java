package dojo;

import java.time.LocalDateTime;
import java.time.ZoneId;

/** A flight, with the local times at both ends. */
public record Flight(
        @Column("code") String code,
        @Column("from") ZoneId from,
        @Column("departs") LocalDateTime departs,
        @Column("to") ZoneId to,
        @Column("arrives") LocalDateTime arrives) {}
