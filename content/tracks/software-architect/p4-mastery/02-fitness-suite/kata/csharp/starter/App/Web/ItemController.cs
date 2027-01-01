using Dojo.App.Store;

namespace Dojo.App.Web;

public sealed class ItemController
{
    private readonly MemoryItemRepository repository = new();

    public string Get(string id) => repository.Find(id)?.Name ?? "404";
}
