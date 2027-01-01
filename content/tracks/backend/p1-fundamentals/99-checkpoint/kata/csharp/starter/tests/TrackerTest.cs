using Xunit;

namespace Dojo.Tests;

public sealed class TrackerTest : IDisposable
{
    private readonly TestApi api = new(builder => TrackerApi.Build(builder, new Tracker()));

    public void Dispose() => api.Dispose();

    [Fact]
    public async Task AnIssueIsCreatedInAProject()
    {
        Assert.Equal(201, (await api.Send("POST", "/projects", """{"key": "VIS", "name": "Visible"}""")).Status);
        var issue = await api.Send("POST", "/projects/VIS/issues", """{"title": "hello"}""");
        Assert.Equal((201, "VIS-1"), (issue.Status, (string?)issue.Json["key"]));
    }
}
