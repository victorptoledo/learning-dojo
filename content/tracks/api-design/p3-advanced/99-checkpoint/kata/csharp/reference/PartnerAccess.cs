namespace Dojo;

/// <summary>The scope a partner's key needs to call an endpoint.</summary>
public sealed record RequiredScope(string Scope);

/// <summary>
/// The key check, authentication, the rate limit and the scope, in that order, before every
/// endpoint.
/// </summary>
public static class PartnerAccess
{
    private const string Scheme = "Bearer ";
    private static readonly object PartnerKey = new();

    public static void UsePartnerAccess(this WebApplication app, Partners partners, RateLimiter limiter) =>
        app.Use((context, next) =>
        {
            if (context.Request.Query.ContainsKey("apiKey"))
            {
                throw new ApiProblemException(
                    400, "key-in-query", "API key in the query string",
                    "send the API key in the Authorization header, never in the URL");
            }

            var header = context.Request.Headers.Authorization.ToString();
            var key = header.StartsWith(Scheme, StringComparison.Ordinal) ? header[Scheme.Length..].Trim() : "";
            var partner = partners.Authenticate(key) ?? throw new ApiProblemException(
                401, "unauthorized", "Unauthorized", "a valid API key is required: Authorization: Bearer <key>")
            {
                Headers = { ["WWW-Authenticate"] = "Bearer error=\"invalid_token\"" },
            };

            var decision = limiter.Take(partner.Id);
            // The exception handler clears the headers, and this runs after it.
            context.Response.OnStarting(() =>
            {
                context.Response.Headers["RateLimit-Policy"] = RateLimiter.Policy;
                context.Response.Headers["RateLimit"] = decision.Header;
                return Task.CompletedTask;
            });
            if (!decision.Allowed)
            {
                throw new ApiProblemException(
                    429, "rate-limited", "Too many requests",
                    "this API key may send 10 requests in a burst, refilled at one per second")
                {
                    Headers = { ["Retry-After"] = $"{decision.RetryAfter}" },
                };
            }

            if (context.GetEndpoint()?.Metadata.GetMetadata<RequiredScope>() is { Scope: var scope }
                && !partner.Scopes.Contains(scope))
            {
                throw new ApiProblemException(
                    403, "insufficient-scope", "Insufficient scope", $"this API key needs the scope {scope}")
                {
                    Headers = { ["WWW-Authenticate"] = $"Bearer error=\"insufficient_scope\", scope=\"{scope}\"" },
                };
            }

            context.Items[PartnerKey] = partner;
            return next(context);
        });

    /// <summary>The partner that sent the request.</summary>
    public static Partner Partner(this HttpContext context) => (Partner)context.Items[PartnerKey]!;
}
