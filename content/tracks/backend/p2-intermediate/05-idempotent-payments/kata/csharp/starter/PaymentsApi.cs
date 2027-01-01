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

        // TODO: map POST /payments.
        return app;
    }
}
