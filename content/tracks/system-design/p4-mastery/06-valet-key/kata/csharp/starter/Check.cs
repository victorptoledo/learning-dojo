namespace Dojo;

public enum Permission { Read, Write }

/// <summary>The outcome of checking a signed URL, in the order the checks are made.</summary>
public enum Check { Ok, Malformed, BadSignature, Expired, WrongPermission, TooLarge }
