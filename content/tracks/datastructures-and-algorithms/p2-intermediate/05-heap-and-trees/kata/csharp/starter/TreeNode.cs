namespace Dojo;

/// <summary>A binary tree node.</summary>
public sealed class TreeNode(int val, TreeNode? left = null, TreeNode? right = null)
{
    public int Val { get; } = val;

    public TreeNode? Left { get; set; } = left;

    public TreeNode? Right { get; set; } = right;
}
