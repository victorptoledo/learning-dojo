using Xunit;

namespace Dojo.Tests;

public class TreesGradingTests
{
    /// <summary>A plain BST with the values inserted in this order.</summary>
    private static TreeNode Bst(IReadOnlyList<int> values)
    {
        var root = new TreeNode(values[0]);
        foreach (var value in values.Skip(1))
        {
            var node = root;
            while ((value < node.Val ? node.Left : node.Right) is { } next)
            {
                node = next;
            }
            if (value < node.Val)
            {
                node.Left = new TreeNode(value);
            }
            else
            {
                node.Right = new TreeNode(value);
            }
        }
        return root;
    }

    private static int[] Distinct(Random random, int count)
    {
        int[] values = [.. Enumerable.Range(0, count * 10)];
        random.Shuffle(values);
        return values[..count];
    }

    private static IEnumerable<int> InOrder(TreeNode? node) =>
        node is null ? [] : [.. InOrder(node.Left), node.Val, .. InOrder(node.Right)];

    [Fact]
    public void Valid_and_invalid_search_trees()
    {
        Assert.True(Trees.IsValidBst(null));
        Assert.True(Trees.IsValidBst(Bst(Distinct(new Random(13), 500))));
        //     5
        //    / \
        //   3   8
        //    \
        //     6     ← 6 is greater than 5 but in its left subtree
        var bad = new TreeNode(5, new TreeNode(3, null, new TreeNode(6)), new TreeNode(8));
        Assert.False(Trees.IsValidBst(bad));
        Assert.False(Trees.IsValidBst(new TreeNode(2, new TreeNode(2))), "duplicates are not strictly smaller");
        Assert.True(Trees.IsValidBst(new TreeNode(int.MinValue, null, new TreeNode(int.MaxValue))));
    }

    private static List<int> Path(TreeNode root, int value)
    {
        var values = new List<int>();
        for (var node = root; node is not null; node = value < node.Val ? node.Left : node.Right)
        {
            values.Add(node.Val);
            if (node.Val == value)
            {
                break;
            }
        }
        return values;
    }

    [Fact]
    public void Kth_smallest_and_lowest_common_ancestor_on_random_trees()
    {
        var random = new Random(14);
        for (var round = 0; round < 50; round++)
        {
            var values = Distinct(random, random.Next(1, 61));
            var root = Bst(values);
            Assert.Equal(values.Order(), values.Select((_, i) => Trees.KthSmallest(root, i + 1)));
            Assert.ThrowsAny<ArgumentException>(() => Trees.KthSmallest(root, 0));
            Assert.ThrowsAny<ArgumentException>(() => Trees.KthSmallest(root, values.Length + 1));
            var (a, b) = (random.GetItems(values, 1)[0], random.GetItems(values, 1)[0]);
            var shared = Path(root, a).Zip(Path(root, b)).Last(pair => pair.First == pair.Second);
            Assert.Equal(shared.First, Trees.LowestCommonAncestor(root, a, b));
        }
    }

    [Fact]
    public void Level_order_and_height()
    {
        //       1
        //      / \
        //     2   3
        //    /     \
        //   4       5
        var root = new TreeNode(
            1, new TreeNode(2, new TreeNode(4)), new TreeNode(3, null, new TreeNode(5)));
        Assert.Equal([[1], [2, 3], [4, 5]], Trees.LevelOrder(root));
        Assert.Equal(3, Trees.Height(root));
        Assert.Empty(Trees.LevelOrder(null));
        Assert.Equal(0, Trees.Height(null));
    }

    [Fact]
    public void From_sorted_is_balanced_and_in_order()
    {
        for (var size = 0; size <= 200; size++)
        {
            int[] values = [.. Enumerable.Range(0, size).Select(i => 3 * i)];
            var root = Trees.FromSorted(values);
            Assert.Equal(values, InOrder(root));
            var highest = size == 0 ? 0 : int.Log2(size) + 1;
            Assert.True(Trees.Height(root) <= highest, $"the height is {Trees.Height(root)} for {size} values");
            Assert.Equal(size == 0 ? null : values[(size - 1) / 2], root?.Val); // the middle is the root
        }
    }

    [Fact]
    public void Deep_trees_do_not_overflow_the_stack()
    {
        const int Size = 200_000;
        var root = new TreeNode(0);
        var tail = root;
        for (var i = 1; i < Size; i++)
        {
            tail.Right = new TreeNode(i);
            tail = tail.Right;
        }
        Assert.True(Trees.IsValidBst(root));
        Assert.Equal(Size - 1, Trees.KthSmallest(root, Size));
        Assert.Equal(Size, Trees.Height(root));
        Assert.Equal(Size, Trees.LevelOrder(root).Count);
        Assert.Equal(Size - 2, Trees.LowestCommonAncestor(root, Size - 2, Size - 1));
        tail.Right = new TreeNode(5);
        Assert.False(Trees.IsValidBst(root));
    }
}
