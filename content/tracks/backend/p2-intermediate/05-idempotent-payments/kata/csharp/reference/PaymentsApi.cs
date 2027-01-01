using Microsoft.AspNetCore.Mvc;

namespace Dojo;

/// <summary>POST /payments.</summary>
public static class PaymentsApi
{
    public static WebApplication Build(WebApplicationBuilder builder, PaymentService payments)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapPost("/payments", async (
            [FromHeader(Name = "Idempotency-Key")] string? key, PaymentRequest request, HttpResponse response) =>
        {
            if (string.IsNullOrWhiteSpace(key))
            {
                throw new BadHttpRequestException("send an Idempotency-Key");
            }

            var (payment, replayed) = await payments.PayAsync(key.Trim(), request.Validated());
            response.Headers["Idempotent-Replayed"] = replayed ? "true" : "false";
            return Results.Created($"/payments/{payment.Id}", payment);
        });
        return app;
    }
}
