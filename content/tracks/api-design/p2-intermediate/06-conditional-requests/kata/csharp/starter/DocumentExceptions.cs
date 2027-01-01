namespace Dojo;

/// <summary>404.</summary>
public sealed class DocumentNotFoundException(string id) : Exception($"document {id} does not exist");

/// <summary>428: a change was sent without If-Match.</summary>
public sealed class PreconditionRequiredException()
    : Exception("send If-Match with the ETag you last read, so a change cannot overwrite another one");

/// <summary>412: the document is not the one the client read.</summary>
public sealed class PreconditionFailedException(string id)
    : Exception($"document {id} changed since you read it; read it again and reapply your change");
