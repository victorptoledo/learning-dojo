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

        // TODO: map POST /orders.
        return app;
    }
}
