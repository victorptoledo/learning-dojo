package dojo;

/** A state of the gate. Every event gives the next one. */
public sealed interface GateState {
    GateState coin();

    GateState push();

    record Locked(int pushes) implements GateState {
        private static final int MOST = 2;

        public Locked {
            if (pushes < 0 || pushes > MOST) {
                throw new IllegalArgumentException("pushes " + pushes);
            }
        }

        @Override
        public GateState coin() {
            return new Unlocked(1);
        }

        @Override
        public GateState push() {
            return pushes == MOST ? new Alarm() : new Locked(pushes + 1);
        }
    }

    record Unlocked(int rides) implements GateState {
        public Unlocked {
            if (rides < 1) {
                throw new IllegalArgumentException("rides " + rides);
            }
        }

        @Override
        public GateState coin() {
            return new Unlocked(rides + 1);
        }

        @Override
        public GateState push() {
            return rides == 1 ? new Locked(0) : new Unlocked(rides - 1);
        }
    }

    record Alarm() implements GateState {
        @Override
        public GateState coin() {
            return this;
        }

        @Override
        public GateState push() {
            return this;
        }

        public Locked reset() {
            return new Locked(0);
        }
    }
}
