using Microsoft.AspNetCore.TestHost;
using System.Text.Json.Nodes;
using System.Text;

namespace Dojo.Tests;

/// <summary>Runs an API in memory while a test runs, and sends requests to it.</summary>
public sealed class TestApi : IDisposable
{
    private readonly WebApplication app;

    public TestApi(Func<WebApplicationBuilder, WebApplication> build)
    {
        var builder = WebApplication.CreateBuilder();
        builder.WebHost.UseTestServer();
        builder.Logging.ClearProviders();
        app = build(builder);
        app.Start();
        Client = app.GetTestClient();
    }

    public HttpClient Client { get; }

    /// <summary>Sends a request, with a JSON body when there is one.</summary>
    public async Task<Answer> Send(
        string method, string path, string? json = null, params (string Name, string Value)[] headers)
    {
        using var request = new HttpRequestMessage(new HttpMethod(method), path);
        if (json is not null)
        {
            request.Content = new StringContent(json, Encoding.UTF8, "application/json");
        }

        foreach (var (name, value) in headers)
        {
            request.Headers.TryAddWithoutValidation(name, value);
        }

        using var response = await Client.SendAsync(request);
        return new Answer(
            (int)response.StatusCode,
            response.Headers.Concat(response.Content.Headers)
                .ToDictionary(header => header.Key, header => string.Join(", ", header.Value), StringComparer.OrdinalIgnoreCase),
            await response.Content.ReadAsStringAsync());
    }

    public void Dispose()
    {
        Client.Dispose();
        ((IDisposable)app).Dispose();
    }
}

public sealed record Answer(int Status, IReadOnlyDictionary<string, string> Headers, string Text)
{
    /// <summary>The body as JSON.</summary>
    public JsonNode Json => JsonNode.Parse(Text) ?? throw new InvalidOperationException("the body is null");

    /// <summary>A header, or "" when it is not there.</summary>
    public string Header(string name) => Headers.GetValueOrDefault(name, "");
}
