/** Thrown by every call to a node that is down. */
export class NodeDownError extends Error {
  override readonly name = "NodeDownError";
}

/** The partition needs its leader (or a new one) and has none that can answer. */
export class LeaderUnavailableError extends Error {
  override readonly name = "LeaderUnavailableError";
}

/** The session saw a write that a failover lost: start a new session. */
export class LostWriteError extends Error {
  override readonly name = "LostWriteError";
}
