package dojo;

/** What people see of the gate. */
public class Gate {
    public static String light(GateState state) {
        return switch (state) {
            case GateState.Locked locked -> "red";
            case GateState.Unlocked(int rides) -> "green x" + rides;
            case GateState.Alarm alarm -> "blinking";
        };
    }
}
