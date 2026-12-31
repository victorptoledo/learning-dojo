using Xunit;

namespace Dojo.Tests;

public class HeapAndTreesTests
{
    [Fact]
    public void The_heap_returns_items_in_order()
    {
        var heap = new MinHeap<int>();
        heap.Add(5);
        heap.Add(1);
        heap.Add(3);
        Assert.Equal([1, 3, 5], [heap.Poll(), heap.Poll(), heap.Poll()]);
        Assert.Equal(0, heap.Count);
    }

    [Fact]
    public void A_small_tree()
    {
        //     2
        //    / \
        //   1   3
        var root = new TreeNode(2, new TreeNode(1), new TreeNode(3));
        Assert.True(Trees.IsValidBst(root));
        Assert.Equal([[2], [1, 3]], Trees.LevelOrder(root));
        Assert.Equal([9, 7], Heaps.Largest([4, 9, 1, 7], 2));
    }
}
