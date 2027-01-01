using System.Text.Json;
using Xunit;

namespace Dojo.Tests;

public sealed class ExecutorTest
{
    [Fact]
    public async Task ListsBookTitles()
    {
        var store = Library.Store();
        var result = await new Executor(store, 5).ExecuteAsync([new Field("books", ["title"]).With("first", 2)]);
        Assert.Empty(result.Errors);
        Assert.Equal(
            """{"books":[{"title":"A Wizard of Earthsea"},{"title":"The Left Hand of Darkness"}]}""",
            JsonSerializer.Serialize(result.Data));
        Assert.Equal(["Books 2"], store.Calls);
    }
}
