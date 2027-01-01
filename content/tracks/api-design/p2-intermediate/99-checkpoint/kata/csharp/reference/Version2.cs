using System.Text.RegularExpressions;

namespace Dojo;

/// <summary>What version 2 clients read.</summary>
public sealed record CustomerV2(
    long Id,
    string GivenName,
    string FamilyName,
    IReadOnlyList<string> Emails,
    string? PhoneNumber,
    CustomerStatus Status,
    string? Country)
{
    public static CustomerV2 Of(Customer c) =>
        new(c.Id, c.GivenName, c.FamilyName, c.Emails, c.PhoneNumber, c.Status, c.Country);
}

/// <summary>What version 2 clients send.</summary>
public sealed record SignupV2(
    string? GivenName, string? FamilyName, IReadOnlyList<string?>? Emails, string? PhoneNumber, string? Country);

/// <summary>Version 2: the new model, under its own path. Same customers, another representation.</summary>
public static partial class Version2
{
    public static void MapVersion2(this WebApplication app, CustomerStore store)
    {
        app.MapGet("/v2/customers/{id:long}", (long id, HttpContext context) =>
        {
            var customer = store.Get(id);
            return CustomersApi.Represent(context, ETag(customer), CustomerV2.Of(customer));
        });
        app.MapPost("/v2/customers", (SignupV2 signup, HttpContext context) =>
        {
            var customer = Create(store, signup);
            context.Response.Headers.ETag = $"\"{ETag(customer)}\"";
            return Results.Created($"/v2/customers/{customer.Id}", CustomerV2.Of(customer));
        });
    }

    private static string ETag(Customer customer) => $"v2-{customer.Version}";

    private static Customer Create(CustomerStore store, SignupV2 signup)
    {
        if (string.IsNullOrWhiteSpace(signup.GivenName))
        {
            throw new InvalidRequestException("givenName must not be blank");
        }

        if (signup.FamilyName is null)
        {
            throw new InvalidRequestException("familyName must be there, even if it is empty");
        }

        var emails = (signup.Emails ?? []).OfType<string>().Where(Email.IsValid).ToList();
        if (emails.Count == 0 || emails.Count != signup.Emails?.Count)
        {
            throw new InvalidRequestException("emails must have one valid address or more");
        }

        if (signup.Country is null || !CountryCode().IsMatch(signup.Country))
        {
            throw new InvalidRequestException("country must be two uppercase letters");
        }

        return store.Create(signup.GivenName, signup.FamilyName, emails, signup.PhoneNumber, signup.Country);
    }

    [GeneratedRegex("^[A-Z]{2}$")]
    private static partial Regex CountryCode();
}
