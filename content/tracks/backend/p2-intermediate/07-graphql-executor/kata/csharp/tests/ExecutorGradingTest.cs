using System.Text.Json.Nodes;
using System.Text.Json;
using Xunit;

namespace Dojo.Tests;

public sealed class ExecutorGradingTest
{
    private readonly InMemoryStore store = Library.Store();

    private Task<Result> Run(params Field[] query) => Run(10, query);

    private Task<Result> Run(int maxDepth, params Field[] query) => new Executor(store, maxDepth).ExecuteAsync(query);

    private static string Json(object? value) => JsonSerializer.Serialize(value);

    /// <summary>One element of the list under "books".</summary>
    private static string Book(Result result, int index) =>
        JsonNode.Parse(Json(result.Data))?["books"]?[index]?.ToJsonString() ?? "null";

    /// <summary>The errors as "path: message".</summary>
    private static IEnumerable<string> Errors(Result result) =>
        result.Errors.Select(error => $"{string.Join('.', error.Path)}: {error.Message}");

    private static Field Field(string name, params Field[] selection) => new(name, selection);

    // Fields, arguments and aliases
    [Fact]
    public async Task BooksDefaultToTheFirstTen()
    {
        var result = await Run(Field("books", "title", "year"));
        Assert.Equal("""{"title":"Solaris","year":1961}""", Book(result, 2));
        Assert.Equal("""{"title":"A Lost Book","year":1900}""", Book(result, 4));
        Assert.Equal(["Books 10"], store.Calls);
    }

    [Fact]
    public async Task IdsAreStringsAndKeysFollowTheSelection()
    {
        var result = await Run(Field("books", "year", "id", "title").With("first", 1));
        Assert.Equal("""{"books":[{"year":1968,"id":"10","title":"A Wizard of Earthsea"}]}""", Json(result.Data));
    }

    [Fact]
    public async Task AliasesRenameTheKeys()
    {
        var result = await Run(Field("books", Field("title").As("name")).With("first", 1).As("top"));
        Assert.Equal("""{"top":[{"name":"A Wizard of Earthsea"}]}""", Json(result.Data));
    }

    [Fact]
    public async Task RootFieldsRunInOrder()
    {
        var result = await Run(Field("author", "name").With("id", "2"), Field("books", "id").With("first", 1));
        Assert.Equal("""{"author":{"name":"Stanislaw Lem"},"books":[{"id":"10"}]}""", Json(result.Data));
        Assert.Equal(["AuthorsByIds 2", "Books 1"], store.Calls);
    }

    // Batching
    [Fact]
    public async Task TheAuthorsOfAListLoadInOneCall()
    {
        var result = await Run(Field("books", "title", Field("author", "name")));
        Assert.Equal("""{"title":"Solaris","author":{"name":"Stanislaw Lem"}}""", Book(result, 2));
        Assert.Equal(["Books 10", "AuthorsByIds 1,2,9"], store.Calls);
    }

    [Fact]
    public async Task AMissingAuthorIsNullWithoutAnError()
    {
        var result = await Run(Field("books", "title", Field("author", "name")));
        Assert.Equal("""{"title":"A Lost Book","author":null}""", Book(result, 4));
        Assert.Empty(result.Errors);
    }

    [Fact]
    public async Task EveryLevelIsOneCall()
    {
        var author = Field("author", Field("books", "title", Field("author", "country")));
        var result = await Run(Field("books", author).With("first", 3));
        const string LeGuin =
            """{"author":{"books":[{"title":"A Wizard of Earthsea","author":{"country":"US"}},{"title":"The Left Hand of Darkness","author":{"country":"US"}}]}}""";
        const string Lem =
            """{"author":{"books":[{"title":"Solaris","author":{"country":"PL"}},{"title":"The Cyberiad","author":{"country":"PL"}}]}}""";
        Assert.Equal($$"""{"books":[{{LeGuin}},{{LeGuin}},{{Lem}}]}""", Json(result.Data));
        Assert.Equal(["Books 3", "AuthorsByIds 1,2", "BooksByAuthorIds 1,2", "AuthorsByIds 1,2"], store.Calls);
    }

    [Fact]
    public async Task AnEmptyLevelMakesNoCall()
    {
        var empty = new InMemoryStore([], []);
        var result = await new Executor(empty, 5).ExecuteAsync([Field("books", Field("author", "name"))]);
        Assert.Equal("""{"books":[]}""", Json(result.Data));
        Assert.Equal(["Books 10"], empty.Calls);
    }

    // Single objects
    [Fact]
    public async Task ABookByIdWithItsAuthor()
    {
        var result = await Run(Field("book", "title", Field("author", "name", "country")).With("id", "12"));
        Assert.Equal(
            """{"book":{"title":"Solaris","author":{"name":"Stanislaw Lem","country":"PL"}}}""", Json(result.Data));
        Assert.Equal(["BooksByIds 12", "AuthorsByIds 2"], store.Calls);
    }

    [Fact]
    public async Task AnUnknownIdIsNull()
    {
        var result = await Run(Field("book", "title").With("id", "99"));
        Assert.Equal("""{"book":null}""", Json(result.Data));
        Assert.Empty(result.Errors);
    }

    [Fact]
    public async Task AnIdThatIsNotANumberFindsNothingWithoutACall()
    {
        var result = await Run(Field("author", "name").With("id", "lem"));
        Assert.Equal("""{"author":null}""", Json(result.Data));
        Assert.Empty(store.Calls);
    }

    [Fact]
    public async Task AnAuthorWithNoBooksAndNoCountry()
    {
        var result = await Run(Field("author", "name", "country", Field("books", "title")).With("id", "3"));
        Assert.Equal("""{"author":{"name":"Anonymous","country":null,"books":[]}}""", Json(result.Data));
    }

    // Field errors
    [Theory]
    [InlineData(0)]
    [InlineData(51)]
    public async Task FirstOutOfRangeIsAFieldError(int first)
    {
        var result = await Run(
            Field("books", "title").With("first", first).As("page"), Field("book", "title").With("id", "10"));
        Assert.Equal("""{"page":null,"book":{"title":"A Wizard of Earthsea"}}""", Json(result.Data));
        Assert.Equal(["page: Argument \"first\" must be between 1 and 50."], Errors(result));
        Assert.Equal(["BooksByIds 10"], store.Calls);
    }

    [Theory]
    [InlineData(1)]
    [InlineData(50)]
    public async Task FirstAtTheLimitsIsFine(int first) =>
        Assert.Empty((await Run(Field("books", "id").With("first", first))).Errors);

    // Validation
    [Fact]
    public async Task AnUnknownFieldRejectsTheWholeQuery()
    {
        var result = await Run(Field("books", "title"), Field("books", Field("author", "age")).As("more"));
        Assert.Null(result.Data);
        Assert.Equal(["more.author.age: Cannot query field \"age\" on type \"Author\"."], Errors(result));
        Assert.Empty(store.Calls);
    }

    [Fact]
    public async Task AnUnknownRootField() =>
        Assert.Equal(
            ["publishers: Cannot query field \"publishers\" on type \"Query\"."],
            Errors(await Run(Field("publishers", "name"))));

    [Fact]
    public async Task ObjectsNeedASelectionAndScalarsMustNotHaveOne()
    {
        var result = await Run(Field("books", "author", Field("title", "length")));
        Assert.Null(result.Data);
        Assert.Equal(
            [
                "books.author: Field \"author\" of type \"Author\" must have a selection of subfields.",
                "books.title: Field \"title\" must not have a selection since type \"String\" has no subfields.",
            ],
            Errors(result));
    }

    [Fact]
    public async Task ArgumentsAreChecked()
    {
        var result = await Run(Field("book", "title"), Field("books", "title").With("limit", 5));
        Assert.Null(result.Data);
        Assert.Equal(
            [
                "book: Field \"book\" argument \"id\" is required.",
                "books: Unknown argument \"limit\" on field \"Query.books\".",
            ],
            Errors(result));
    }

    [Fact]
    public async Task AQueryDeeperThanTheLimitIsRejected()
    {
        var query = Field("books", Field("author", Field("books", "title")));
        var result = await Run(3, query);
        Assert.Null(result.Data);
        Assert.Equal([": Query depth 4 exceeds the maximum of 3."], Errors(result));
        Assert.Empty(store.Calls);
        Assert.Empty((await Run(4, query)).Errors);
    }

    [Fact]
    public async Task EveryProblemIsReportedWithTheDepthLast()
    {
        var result = await Run(2, Field("books", Field("author", Field("books", "pages"))), Field("book", "id"));
        Assert.Equal(
            [
                "books.author.books.pages: Cannot query field \"pages\" on type \"Book\".",
                "book: Field \"book\" argument \"id\" is required.",
                ": Query depth 4 exceeds the maximum of 2.",
            ],
            Errors(result));
    }
}
