namespace Dojo;

/// <summary>POST /orders.</summary>
public static class OrdersApi
{
    public static WebApplication Build(WebApplicationBuilder builder, OrderService orders)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapPost("/orders", async (NewOrder request) =>
        {
            var (customer, totalCents) = request.Validated();
            var order = await orders.PlaceAsync(customer, totalCents);
            return Results.Json(new { order.Id }, statusCode: StatusCodes.Status201Created);
        });
        return app;
    }
}
