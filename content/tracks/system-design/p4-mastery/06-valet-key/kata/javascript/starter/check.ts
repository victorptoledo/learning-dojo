export type Permission = "read" | "write";

/** The outcome of checking a signed URL, in the order the checks are made. */
export type Check = "ok" | "malformed" | "bad-signature" | "expired" | "wrong-permission" | "too-large";
