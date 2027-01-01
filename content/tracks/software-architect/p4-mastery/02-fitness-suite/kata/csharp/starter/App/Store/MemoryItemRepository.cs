using Dojo.App.Core;
using Dojo.App.Web;

namespace Dojo.App.Store;

public sealed class MemoryItemRepository : IItemRepository
{
    private readonly Dictionary<string, Item> items = [];

    public Item? Find(string id)
    {
        RequestLog.Note($"find {id}");
        return items.GetValueOrDefault(id);
    }

    public void Save(Item item) => items[item.Id] = item;
}
