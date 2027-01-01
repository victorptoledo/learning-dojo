namespace Dojo;

/// <summary>What version 1 clients read.</summary>
public sealed record CustomerV1(long Id, string Name, string Email, string? Phone, string Status)
{
    public static CustomerV1 Of(Customer customer) => new(
        customer.Id,
        $"{customer.GivenName} {customer.FamilyName}".Trim(),
        customer.Emails[0],
        customer.PhoneNumber,
        // Old clients have a closed enum: the new Suspended is, for them, INACTIVE.
        customer.Status == CustomerStatus.Active ? "ACTIVE" : "INACTIVE");
}

/// <summary>What version 1 clients send.</summary>
public sealed record SignupV1(string? Name, string? Email, string? Phone);

/// <summary>
/// Version 1, frozen: the representation the mobile app knows, computed from the new model, and
/// marked deprecated with a sunset date and a link to its successor.
/// </summary>
public static class Version1
{
    /// <summary>RFC 9745: 2026-11-01T00:00:00Z as a structured-field date.</summary>
    private const string Deprecation = "@1793491200";

    /// <summary>RFC 8594: after this date version 1 may stop answering.</summary>
    private const string Sunset = "Tue, 01 Jun 2027 00:00:00 GMT";

    private const string MigrationGuide = "<https://api.dojo.example/docs/migrate-to-v2>; rel=\"deprecation\"";

    public static void MapVersion1(this WebApplication app, CustomerStore store)
    {
        app.MapGet("/customers/{id:long}", (long id, HttpContext context) =>
        {
            var customer = store.Get(id);
            Deprecate(context.Response, customer);
            return CustomersApi.Represent(context, ETag(customer), CustomerV1.Of(customer));
        });
        app.MapPost("/customers", (SignupV1 signup, HttpContext context) =>
        {
            var customer = Create(store, signup);
            Deprecate(context.Response, customer);
            context.Response.Headers.ETag = $"\"{ETag(customer)}\"";
            return Results.Created($"/customers/{customer.Id}", CustomerV1.Of(customer));
        });
    }

    private static string ETag(Customer customer) => $"v1-{customer.Version}";

    private static Customer Create(CustomerStore store, SignupV1 signup)
    {
        if (string.IsNullOrWhiteSpace(signup.Name))
        {
            throw new InvalidRequestException("name must not be blank");
        }

        if (!Email.IsValid(signup.Email))
        {
            throw new InvalidRequestException("email must be a valid address");
        }

        var names = signup.Name.Trim().Split(' ', 2, StringSplitOptions.TrimEntries);
        return store.Create(names[0], names.ElementAtOrDefault(1) ?? "", [signup.Email], signup.Phone, null);
    }

    private static void Deprecate(HttpResponse response, Customer customer)
    {
        response.Headers["Deprecation"] = Deprecation;
        response.Headers["Sunset"] = Sunset;
        response.Headers.Link = $"</v2/customers/{customer.Id}>; rel=\"successor-version\", {MigrationGuide}";
    }
}
