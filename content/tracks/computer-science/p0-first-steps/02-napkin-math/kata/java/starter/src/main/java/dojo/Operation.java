package dojo;

/** The latency numbers every programmer should know, one round number per row of the lesson's table. */
public enum Operation {
    CPU_CYCLE(0.3),
    L1(1),
    L2(4),
    L3(15),
    RAM(100),
    SSD_READ_4K(100_000),
    DC_ROUND_TRIP(500_000),
    DISK_SEEK(10_000_000),
    TRANSATLANTIC_ROUND_TRIP(150_000_000);

    private final double ns;

    Operation(double ns) {
        this.ns = ns;
    }

    /** The latency in nanoseconds. */
    public double ns() {
        return ns;
    }
}
