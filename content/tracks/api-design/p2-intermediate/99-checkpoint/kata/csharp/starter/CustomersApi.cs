namespace Dojo;

/// <summary>The customers API.</summary>
public static class CustomersApi
{
    public static WebApplication Build(WebApplicationBuilder builder, CustomerStore store)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: this broke the clients of version 1. Give each version its own representation.
        app.MapGet("/customers/{id:long}", (long id) => store.Get(id));
        app.MapPost("/customers", (Customer body) =>
        {
            var customer = store.Create(body.GivenName, body.FamilyName, body.Emails, body.PhoneNumber, body.Country);
            return Results.Created($"/customers/{customer.Id}", customer);
        });
        return app;
    }
}
