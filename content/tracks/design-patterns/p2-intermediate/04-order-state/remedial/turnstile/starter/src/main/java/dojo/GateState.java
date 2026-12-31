package dojo;

/** A state of the gate. Every event gives the next one. */
public sealed interface GateState {
    GateState coin();

    GateState push();

    record Locked(int pushes) implements GateState {
        // todo: only 0 to 2 pushes

        @Override
        public GateState coin() {
            throw new UnsupportedOperationException("todo Locked.coin");
        }

        @Override
        public GateState push() {
            throw new UnsupportedOperationException("todo Locked.push");
        }
    }

    record Unlocked(int rides) implements GateState {
        // todo: at least 1 ride

        @Override
        public GateState coin() {
            throw new UnsupportedOperationException("todo Unlocked.coin");
        }

        @Override
        public GateState push() {
            throw new UnsupportedOperationException("todo Unlocked.push");
        }
    }

    record Alarm() implements GateState {
        @Override
        public GateState coin() {
            throw new UnsupportedOperationException("todo Alarm.coin");
        }

        @Override
        public GateState push() {
            throw new UnsupportedOperationException("todo Alarm.push");
        }

        public Locked reset() {
            throw new UnsupportedOperationException("todo reset");
        }
    }
}
