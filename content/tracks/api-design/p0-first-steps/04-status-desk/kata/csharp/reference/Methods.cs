namespace Dojo;

/// <summary>The properties HTTP gives each method.</summary>
public static class Methods
{
    /// <summary>Whether the method asks for no change of state.</summary>
    public static bool IsSafe(Method method)
    {
        return method is Method.Get or Method.Head or Method.Options;
    }

    /// <summary>Whether sending the request twice has the same intended effect as sending it once.</summary>
    public static bool IsIdempotent(Method method)
    {
        return method is not (Method.Post or Method.Patch);
    }

    /// <summary>Whether a client may resend the request after a timeout without asking anyone.</summary>
    public static bool MayRetry(Method method, bool hasIdempotencyKey)
    {
        return IsIdempotent(method) || hasIdempotencyKey;
    }
}
