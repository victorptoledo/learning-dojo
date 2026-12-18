package dojo;

/** The outcome of checking a signed URL, in the order the checks are made. */
public enum Check { OK, MALFORMED, BAD_SIGNATURE, EXPIRED, WRONG_PERMISSION, TOO_LARGE }
