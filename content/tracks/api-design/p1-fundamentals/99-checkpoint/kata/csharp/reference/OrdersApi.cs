using Microsoft.AspNetCore.WebUtilities;

namespace Dojo;

/// <summary>The orders collection, one order, and the cancellation of an order.</summary>
public static class OrdersApi
{
    private const int MaxSize = 100;

    private static readonly SortedDictionary<string, Func<Order, IComparable>> Sortable = new(StringComparer.Ordinal)
    {
        ["createdAt"] = order => order.CreatedAt,
        ["id"] = order => order.Id,
        ["totalCents"] = order => order.TotalCents,
    };

    public static WebApplication Build(WebApplicationBuilder builder, OrderStore store)
    {
        builder.Services.AddProblemDetails();
        builder.Services.AddExceptionHandler<ApiProblems>();
        var app = builder.Build();
        app.UseExceptionHandler();
        app.UseStatusCodePages();

        app.MapGet("/orders", (
            HttpContext context, string? status, string? customer, string sort = "id", int page = 1, int size = 10) =>
        {
            if (page < 1)
            {
                throw new InvalidParameterException("page", "page must be at least 1");
            }

            if (size is < 1 or > MaxSize)
            {
                throw new InvalidParameterException("size", $"size must be between 1 and {MaxSize}");
            }

            var wanted = ParseStatus(status);
            var matching = Sorted(
                store.All()
                    .Where(order => wanted is null || order.Status == wanted)
                    .Where(order => customer is null || order.Customer == customer),
                sort).ToList();
            var totalPages = (matching.Count + size - 1) / size;
            context.Response.Headers.Link = Links(context.Request, page, totalPages);
            var items = matching.Skip((int)Math.Min((long)(page - 1) * size, matching.Count)).Take(size).ToList();
            return new OrderPage(items, page, size, matching.Count, totalPages);
        });
        app.MapGet("/orders/{id:long}", (long id) => store.Find(id));
        app.MapPost("/orders", (OrderRequest body, HttpRequest request) =>
        {
            var (customer, totalCents) = body.Validated();
            var order = store.Place(customer, totalCents);
            return Results.Created($"{request.Scheme}://{request.Host}/orders/{order.Id}", order);
        });
        app.MapPost("/orders/{id:long}/cancellation", (long id) => store.Cancel(id));
        return app;
    }

    private static OrderStatus? ParseStatus(string? text)
    {
        if (text is null)
        {
            return null;
        }

        var known = Enum.GetValues<OrderStatus>().ToDictionary(status => status.ToString().ToUpperInvariant());
        return known.TryGetValue(text, out var status)
            ? status
            : throw new InvalidParameterException("status", $"status '{text}' is not one of {string.Join(", ", known.Keys)}");
    }

    /// <summary>"totalCents,-id" is ascending total, then descending id.</summary>
    private static IEnumerable<Order> Sorted(IEnumerable<Order> orders, string sort)
    {
        var sorted = orders.OrderBy(_ => 0);
        foreach (var key in sort.Split(','))
        {
            var field = key.StartsWith('-') ? key[1..] : key;
            if (!Sortable.TryGetValue(field, out var value))
            {
                throw new InvalidParameterException(
                    "sort", $"sort field '{field}' is not one of {string.Join(", ", Sortable.Keys)}");
            }

            sorted = key.StartsWith('-') ? sorted.ThenByDescending(value) : sorted.ThenBy(value);
        }

        return sorted.ThenBy(order => order.Id);
    }

    private static string Links(HttpRequest request, int page, int totalPages)
    {
        var last = Math.Max(totalPages, 1);
        List<string> links = [Link(1, "first")];
        if (page > 1)
        {
            links.Add(Link(Math.Min(page - 1, last), "prev"));
        }

        if (page < totalPages)
        {
            links.Add(Link(page + 1, "next"));
        }

        links.Add(Link(last, "last"));
        return string.Join(", ", links);

        string Link(int number, string rel)
        {
            var query = QueryHelpers.ParseQuery(request.QueryString.Value);
            query["page"] = $"{number}";
            var url = QueryHelpers.AddQueryString($"{request.Scheme}://{request.Host}{request.Path}", query);
            return $"<{url}>; rel=\"{rel}\"";
        }
    }
}
