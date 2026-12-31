namespace Dojo;

/// <summary>The catalog, in memory. Starts with three products (ids 1 to 3). Written for you.</summary>
public sealed class ProductStore
{
    private readonly Lock gate = new();
    private readonly SortedDictionary<long, Product> products = [];
    private long nextId = 1;

    public ProductStore()
    {
        Create(new ProductRequest("Kettle", "kitchen", 2999));
        Create(new ProductRequest("Toaster", "kitchen", 3499));
        Create(new ProductRequest("Desk lamp", "lighting", 1999));
    }

    /// <summary>Every product, ordered by id.</summary>
    public IReadOnlyList<Product> All()
    {
        lock (gate)
        {
            return [.. products.Values];
        }
    }

    public IReadOnlyList<Product> InCategory(string category) =>
        [.. All().Where(product => product.Category == category)];

    public Product? Find(long id)
    {
        lock (gate)
        {
            return products.GetValueOrDefault(id);
        }
    }

    public Product Create(ProductRequest request)
    {
        lock (gate)
        {
            var product = request.ToProduct(nextId++);
            products[product.Id] = product;
            return product;
        }
    }

    /// <summary>Replaces every field of an existing product; null if there is no such product.</summary>
    public Product? Replace(long id, ProductRequest request)
    {
        lock (gate)
        {
            return products.ContainsKey(id) ? products[id] = request.ToProduct(id) : null;
        }
    }

    /// <summary>True if a product was removed.</summary>
    public bool Delete(long id)
    {
        lock (gate)
        {
            return products.Remove(id);
        }
    }
}
