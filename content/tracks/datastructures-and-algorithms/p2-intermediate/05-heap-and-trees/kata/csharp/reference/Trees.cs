namespace Dojo;

/// <summary>Binary tree problems. Trees can be very deep: do not recurse along a path.</summary>
public static class Trees
{
    /// <summary>Whether the values are strictly ascending from left to right.</summary>
    public static bool IsValidBst(TreeNode? root)
    {
        int? previous = null;
        foreach (var value in InOrder(root))
        {
            if (value <= previous)
            {
                return false;
            }
            previous = value;
        }
        return true;
    }

    /// <summary>The k-th smallest value of a BST, with k from 1.</summary>
    public static int KthSmallest(TreeNode? root, int k)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(k, 1);
        foreach (var value in InOrder(root).Skip(k - 1))
        {
            return value;
        }
        throw new ArgumentOutOfRangeException(nameof(k), k, "the tree has fewer values");
    }

    /// <summary>The values level by level, left to right.</summary>
    public static List<List<int>> LevelOrder(TreeNode? root)
    {
        var levels = new List<List<int>>();
        var queue = new Queue<TreeNode>();
        if (root is not null)
        {
            queue.Enqueue(root);
        }
        while (queue.Count > 0)
        {
            var level = new List<int>();
            for (var left = queue.Count; left > 0; left--)
            {
                var node = queue.Dequeue();
                level.Add(node.Val);
                if (node.Left is not null)
                {
                    queue.Enqueue(node.Left);
                }
                if (node.Right is not null)
                {
                    queue.Enqueue(node.Right);
                }
            }
            levels.Add(level);
        }
        return levels;
    }

    /// <summary>The number of levels.</summary>
    public static int Height(TreeNode? root)
    {
        return LevelOrder(root).Count;
    }

    /// <summary>A balanced BST with these values.</summary>
    public static TreeNode? FromSorted(ReadOnlySpan<int> sorted)
    {
        if (sorted.IsEmpty)
        {
            return null;
        }
        var mid = (sorted.Length - 1) / 2;
        return new TreeNode(sorted[mid], FromSorted(sorted[..mid]), FromSorted(sorted[(mid + 1)..]));
    }

    /// <summary>The value of the deepest node of the BST above both values.</summary>
    public static int LowestCommonAncestor(TreeNode root, int a, int b)
    {
        var (low, high) = (Math.Min(a, b), Math.Max(a, b));
        var node = root;
        while (node is not null && (high < node.Val || low > node.Val))
        {
            node = high < node.Val ? node.Left : node.Right;
        }
        return node?.Val ?? throw new ArgumentException("the values are not in the tree");
    }

    private static IEnumerable<int> InOrder(TreeNode? root)
    {
        var stack = new Stack<TreeNode>();
        var node = root;
        while (node is not null || stack.Count > 0)
        {
            for (; node is not null; node = node.Left)
            {
                stack.Push(node);
            }
            var next = stack.Pop();
            yield return next.Val;
            node = next.Right;
        }
    }
}
