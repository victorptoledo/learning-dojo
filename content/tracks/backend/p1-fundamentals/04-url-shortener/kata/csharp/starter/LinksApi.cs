namespace Dojo;

/// <summary>The HTTP side of the url shortener.</summary>
public static class LinksApi
{
    public static WebApplication Build(WebApplicationBuilder builder, Shortener shortener)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        // TODO: map the four endpoints of the README.
        return app;
    }
}
