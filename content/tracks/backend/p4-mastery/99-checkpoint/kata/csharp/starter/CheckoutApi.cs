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

        // TODO: map POST /checkout and GET /orders/{id}.
        return app;
    }
}
