namespace Dojo.App.Core;

public interface IItemRepository
{
    Item? Find(string id);

    void Save(Item item);
}
