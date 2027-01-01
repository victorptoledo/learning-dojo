namespace Dojo;

/// <summary>The key is missing or unknown; ApiProblems answers it.</summary>
public sealed class UnauthorizedException()
    : Exception("a valid API key is required: Authorization: Bearer <key>");

/// <summary>
/// Authentication, written for you and correct: every request needs "Authorization: Bearer
/// &lt;key&gt;", and an endpoint with an HttpContext gets the tenant of the key with
/// context.Tenant().
/// </summary>
public static class Authentication
{
    private const string Scheme = "Bearer ";
    private static readonly object TenantKey = new();

    public static void UseTenants(this WebApplication app, Tenants tenants) => app.Use((context, next) =>
    {
        var header = context.Request.Headers.Authorization.ToString();
        var key = header.StartsWith(Scheme, StringComparison.Ordinal) ? header[Scheme.Length..].Trim() : "";
        context.Items[TenantKey] = tenants.Authenticate(key) ?? throw new UnauthorizedException();
        return next(context);
    });

    /// <summary>The tenant of the request.</summary>
    public static string Tenant(this HttpContext context) => (string)context.Items[TenantKey]!;
}
