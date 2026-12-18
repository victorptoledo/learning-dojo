package dojo.kernel;

public enum PluginState {
    /** start() returned normally. */
    STARTED,
    /** start() threw. */
    FAILED,
    /** Never started, because a plugin it requires is missing, failed or was skipped. */
    SKIPPED
}
