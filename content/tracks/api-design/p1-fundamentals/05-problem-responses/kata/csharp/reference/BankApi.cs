namespace Dojo;

/// <summary>GET /accounts/{id} and POST /accounts/{id}/withdrawals. Errors are ApiProblems' job.</summary>
public static class BankApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Bank bank)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapGet("/accounts/{id}", (string id) => bank.Account(id));
        app.MapPost("/accounts/{id}/withdrawals", (string id, WithdrawalRequest body, HttpRequest request) =>
        {
            var (amountCents, reference) = body.Validated();
            var withdrawal = bank.Withdraw(id, amountCents, reference);
            var location = $"{request.Scheme}://{request.Host}{request.Path}/{withdrawal.Id}";
            return Results.Created(location, withdrawal);
        });
        return app;
    }
}
