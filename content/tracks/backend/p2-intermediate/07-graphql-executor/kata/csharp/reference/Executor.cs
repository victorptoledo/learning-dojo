using System.Globalization;

namespace Dojo;

/// <summary>Validates and executes queries against the schema in the README, batching every level.</summary>
public sealed class Executor(IStore store, int maxDepth)
{
    private static readonly HashSet<string> Scalars = ["ID", "String", "Int"];

    private static readonly Dictionary<string, Dictionary<string, string>> Fields = new()
    {
        ["Query"] = new() { ["books"] = "Book", ["book"] = "Book", ["author"] = "Author" },
        ["Book"] = new() { ["id"] = "ID", ["title"] = "String", ["year"] = "Int", ["author"] = "Author" },
        ["Author"] = new() { ["id"] = "ID", ["name"] = "String", ["country"] = "String", ["books"] = "Book" },
    };

    /// <summary>The argument of each field that takes one, and whether it is required.</summary>
    private static readonly Dictionary<string, (string Name, bool Required)> Arguments = new()
    {
        ["Query.books"] = ("first", false),
        ["Query.book"] = ("id", true),
        ["Query.author"] = ("id", true),
    };

    /// <summary>The data and the field errors, or only errors when the query is not valid.</summary>
    public async Task<Result> ExecuteAsync(IReadOnlyList<Field> query)
    {
        var errors = Problems("Query", query, []).ToList();
        var depth = Depth(query);
        if (depth > maxDepth)
        {
            errors.Add(new GraphQLError($"Query depth {depth} exceeds the maximum of {maxDepth}.", []));
        }

        if (errors.Count > 0)
        {
            return new Result(null, errors);
        }

        var data = new OrderedDictionary<string, object?>();
        foreach (var field in query)
        {
            data[field.ResponseKey] = await RootAsync(field, errors);
        }

        return new Result(data, errors);
    }

    private async Task<object?> RootAsync(Field field, List<GraphQLError> errors)
    {
        if (field.Name == "books")
        {
            var first = Convert.ToInt32(field.Args.GetValueOrDefault("first", 10), CultureInfo.InvariantCulture);
            if (first is < 1 or > 50)
            {
                errors.Add(new GraphQLError("Argument \"first\" must be between 1 and 50.", [field.ResponseKey]));
                return null;
            }

            return await BooksAsync(await store.BooksAsync(first), field.Selection);
        }

        var text = Convert.ToString(field.Args["id"], CultureInfo.InvariantCulture);
        if (!long.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out var id))
        {
            return null;
        }

        var ids = new HashSet<long> { id };
        var outputs = field.Name == "book"
            ? await BooksAsync([.. (await store.BooksByIdsAsync(ids)).Values], field.Selection)
            : await AuthorsAsync([.. (await store.AuthorsByIdsAsync(ids)).Values], field.Selection);
        return outputs.SingleOrDefault();
    }

    /// <summary>One output per book.</summary>
    private Task<List<OrderedDictionary<string, object?>>> BooksAsync(IReadOnlyList<Book> books, IReadOnlyList<Field> selection) =>
        ObjectsAsync(books.Count, selection, async field => field.Name switch
        {
            "id" => books.Select(book => Text(book.Id)),
            "title" => books.Select(book => book.Title),
            "year" => books.Select(book => (object)book.Year),
            _ => await AuthorsOfAsync(books, field.Selection),
        });

    /// <summary>One output per author.</summary>
    private Task<List<OrderedDictionary<string, object?>>> AuthorsAsync(IReadOnlyList<Author> authors, IReadOnlyList<Field> selection) =>
        ObjectsAsync(authors.Count, selection, async field => field.Name switch
        {
            "id" => authors.Select(author => Text(author.Id)),
            "name" => authors.Select(author => author.Name),
            "country" => authors.Select(author => author.Country),
            _ => await BooksOfAsync(authors, field.Selection),
        });

    /// <summary>The author of each book, or null.</summary>
    private async Task<IEnumerable<object?>> AuthorsOfAsync(IReadOnlyList<Book> books, IReadOnlyList<Field> selection)
    {
        var ids = books.Select(book => book.AuthorId).ToHashSet();
        if (ids.Count == 0)
        {
            return [];
        }

        List<Author> found = [.. (await store.AuthorsByIdsAsync(ids)).Values];
        var outputs = found.Zip(await AuthorsAsync(found, selection)).ToDictionary(pair => pair.First.Id, pair => pair.Second);
        return books.Select(book => outputs.GetValueOrDefault(book.AuthorId));
    }

    /// <summary>The list of books of each author.</summary>
    private async Task<IEnumerable<object?>> BooksOfAsync(IReadOnlyList<Author> authors, IReadOnlyList<Field> selection)
    {
        var ids = authors.Select(author => author.Id).ToHashSet();
        if (ids.Count == 0)
        {
            return [];
        }

        List<Book> found = [.. (await store.BooksByAuthorIdsAsync(ids)).Values.SelectMany(books => books)];
        var outputs = found.Zip(await BooksAsync(found, selection)).ToLookup(pair => pair.First.AuthorId, pair => pair.Second);
        return authors.Select(author => outputs[author.Id].ToList());
    }

    /// <summary>Resolves each field for all the objects at once, and puts the values together.</summary>
    private static async Task<List<OrderedDictionary<string, object?>>> ObjectsAsync(
        int count, IReadOnlyList<Field> selection, Func<Field, Task<IEnumerable<object?>>> values)
    {
        var outputs = Enumerable.Range(0, count).Select(_ => new OrderedDictionary<string, object?>()).ToList();
        foreach (var field in selection)
        {
            foreach (var (output, value) in outputs.Zip(await values(field)))
            {
                output[field.ResponseKey] = value;
            }
        }

        return outputs;
    }

    private static string Text(long id) => id.ToString(CultureInfo.InvariantCulture);

    private static IEnumerable<GraphQLError> Problems(string type, IReadOnlyList<Field> selection, IReadOnlyList<string> parent)
    {
        foreach (var field in selection)
        {
            var name = field.Name;
            string[] path = [.. parent, field.ResponseKey];
            if (!Fields[type].TryGetValue(name, out var fieldType))
            {
                yield return new GraphQLError($"Cannot query field \"{name}\" on type \"{type}\".", path);
                continue;
            }

            var allowed = Arguments.GetValueOrDefault($"{type}.{name}");
            foreach (var argument in field.Args.Keys.Where(argument => argument != allowed.Name))
            {
                yield return new GraphQLError($"Unknown argument \"{argument}\" on field \"{type}.{name}\".", path);
            }

            if (allowed.Required && !field.Args.ContainsKey(allowed.Name))
            {
                yield return new GraphQLError($"Field \"{name}\" argument \"{allowed.Name}\" is required.", path);
            }

            switch (Scalars.Contains(fieldType), field.Selection.Count > 0)
            {
                case (true, true):
                    yield return new GraphQLError(
                        $"Field \"{name}\" must not have a selection since type \"{fieldType}\" has no subfields.", path);
                    break;
                case (false, false):
                    yield return new GraphQLError(
                        $"Field \"{name}\" of type \"{fieldType}\" must have a selection of subfields.", path);
                    break;
                case (false, true):
                    foreach (var problem in Problems(fieldType, field.Selection, path))
                    {
                        yield return problem;
                    }

                    break;
            }
        }
    }

    private static int Depth(IReadOnlyList<Field> selection) =>
        selection.Select(field => 1 + Depth(field.Selection)).DefaultIfEmpty(0).Max();
}
