namespace Dojo;

/// <summary>A binary min-heap stored in a list.</summary>
public sealed class MinHeap<T>
{
    public MinHeap(IComparer<T>? comparer = null)
    {
        throw new NotImplementedException("todo min heap");
    }

    /// <summary>A heap of all the items, built bottom-up in O(n).</summary>
    public static MinHeap<T> Heapify(IEnumerable<T> items, IComparer<T>? comparer = null)
    {
        throw new NotImplementedException("todo heapify");
    }

    public int Count => throw new NotImplementedException("todo count");

    public void Add(T item)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>The smallest item.</summary>
    public T Peek()
    {
        throw new NotImplementedException("todo peek");
    }

    /// <summary>Removes and returns the smallest item.</summary>
    public T Poll()
    {
        throw new NotImplementedException("todo poll");
    }
}
