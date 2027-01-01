using Microsoft.AspNetCore.Mvc;

namespace Dojo;

/// <summary>The HTTP side of the API.</summary>
public static class StatementsApi
{
    public static WebApplication Build(WebApplicationBuilder builder, AccountService accounts, SloTracker slo)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        // Outside the exception handler, which turns a StatementsException into a status.
        app.UseMiddleware<SloMiddleware>(slo);
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapGet("/accounts/{id:long}", (Caller caller, long id) => accounts.Get(caller.User, id));
        app.MapPatch("/accounts/{id:long}", (Caller caller, long id, AccountUpdate update) =>
            accounts.Rename(caller.User, id, update.Validated()));
        app.MapGet(
            "/accounts/{id:long}/entries",
            (Caller caller, long id, string? q, string sort = "-bookedOn", int size = 20) =>
                accounts.Entries(caller.User, id, q ?? "", sort, size));
        app.MapGet("/accounts/{id:long}/balance", (Caller caller, long id, [FromQuery(Name = "in")] string currency) =>
            accounts.BalanceAsync(caller.User, id, currency));
        app.MapGet("/slo", slo.Report);
        return app;
    }
}
