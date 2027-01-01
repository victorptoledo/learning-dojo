namespace Dojo;

/// <summary>The billing API. Written for you.</summary>
public static class BillingApi
{
    public static WebApplication Build(
        WebApplicationBuilder builder, Tenants tenants, InvoiceStore store, PaymentGateway gateway)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();
        app.UseTenants(tenants);
        app.MapInvoices(store);
        app.MapPayments(store, gateway);
        return app;
    }
}
