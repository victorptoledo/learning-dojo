using Microsoft.AspNetCore.Mvc;

namespace Dojo;

/// <summary>
/// POST /payments and POST /refunds, both run through the idempotency layer. Written for you: the
/// work is in Idempotency.
/// </summary>
public static class PaymentsApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Gateway gateway, Ticker ticker)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        var idempotency = new Idempotency(ticker);
        var payments = 0;

        app.MapPost("/payments", (
            PaymentRequest request,
            [FromHeader(Name = "X-Api-Key")] string client,
            [FromHeader(Name = "Idempotency-Key")] string? key) =>
            idempotency.ExecuteAsync(client, key, "POST /payments", request, async () =>
            {
                string chargeId;
                try
                {
                    chargeId = await gateway.ChargeAsync(request);
                }
                catch (CardDeclinedException e)
                {
                    var type = ApiProblems.Types + "card-declined";
                    return new Reply(402, new { Type = type, Title = "Card declined", Status = 402, Detail = e.Message });
                }

                var id = $"pay_{Interlocked.Increment(ref payments)}";
                var reply = new Reply(201, new Payment(id, request.Account, request.AmountCents, chargeId));
                return reply with { Headers = reply.Headers.Add("Location", $"/payments/{id}") };
            }));

        app.MapPost("/refunds", (
            RefundRequest request,
            [FromHeader(Name = "X-Api-Key")] string client,
            [FromHeader(Name = "Idempotency-Key")] string? key) =>
            idempotency.ExecuteAsync(client, key, "POST /refunds", request, async () =>
            {
                var id = await gateway.RefundAsync(request);
                return new Reply(201, new Refund(id, request.PaymentId, request.AmountCents));
            }));
        return app;
    }
}
