namespace Dojo;

/// <summary>GET /accounts/{id} and POST /accounts/{id}/withdrawals.</summary>
public static class BankApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Bank bank)
    {
        // TODO: check the body, let the exceptions go, answer 201, and make every error a problem detail.
        var app = builder.Build();
        app.MapGet("/accounts/{id}", (string id) => Answer(() => bank.Account(id)));
        app.MapPost("/accounts/{id}/withdrawals", (string id, WithdrawalRequest body) =>
            Answer(() => bank.Withdraw(id, body.AmountCents ?? 0, body.Reference ?? "")));
        return app;
    }

    private static object Answer(Func<object> action)
    {
        try
        {
            return action();
        }
        catch (Exception e)
        {
            return new { Error = e.Message };
        }
    }
}
