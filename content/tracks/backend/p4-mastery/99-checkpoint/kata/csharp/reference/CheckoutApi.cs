using Microsoft.AspNetCore.Mvc;

namespace Dojo;

/// <summary>The HTTP side of the checkout.</summary>
public static class CheckoutApi
{
    public static WebApplication Build(
        WebApplicationBuilder builder, Rollout rollout, CheckoutSaga saga, LegacyCheckout legacy, Orders orders)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapPost("/checkout", async ([FromHeader(Name = "X-User")] string user, CheckoutRequest request) =>
        {
            request = request.Validated();
            var result = rollout.Enabled(FlagStore.SagaCheckout, user)
                ? await saga.StartAsync(request)
                : legacy.Checkout(request);
            return Results.Json(result, statusCode: result.Status == OrderStatus.Confirmed ? 201 : 422);
        });
        app.MapGet("/orders/{id:long}", (long id) =>
            orders.Find(id) is { } order
                // The backfill has not reached the rows without a customer yet.
                ? Results.Ok(new OrderView(order.Id, order.Customer ?? order.CustomerName, order.Status, order.Reason))
                : Results.NotFound());
        return app;
    }
}
