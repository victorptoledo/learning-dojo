namespace Dojo;

/// <summary>A binary min-heap stored in a list.</summary>
public sealed class MinHeap<T>
{
    private readonly List<T> items = [];
    private readonly IComparer<T> comparer;

    public MinHeap(IComparer<T>? comparer = null)
    {
        this.comparer = comparer ?? Comparer<T>.Default;
    }

    /// <summary>A heap of all the items, built bottom-up in O(n).</summary>
    public static MinHeap<T> Heapify(IEnumerable<T> items, IComparer<T>? comparer = null)
    {
        var heap = new MinHeap<T>(comparer);
        heap.items.AddRange(items);
        for (var i = heap.Count / 2 - 1; i >= 0; i--)
        {
            heap.SiftDown(i);
        }
        return heap;
    }

    public int Count => items.Count;

    public void Add(T item)
    {
        var i = items.Count;
        items.Add(item);
        while (i > 0)
        {
            var parent = (i - 1) / 2;
            if (comparer.Compare(item, items[parent]) >= 0)
            {
                break;
            }
            items[i] = items[parent];
            i = parent;
        }
        items[i] = item;
    }

    /// <summary>The smallest item.</summary>
    public T Peek()
    {
        return Count > 0 ? items[0] : throw new InvalidOperationException("the heap is empty");
    }

    /// <summary>Removes and returns the smallest item.</summary>
    public T Poll()
    {
        var top = Peek();
        items[0] = items[^1];
        items.RemoveAt(Count - 1);
        if (Count > 0)
        {
            SiftDown(0);
        }
        return top;
    }

    private void SiftDown(int i)
    {
        var item = items[i];
        while (2 * i + 1 < Count)
        {
            var child = 2 * i + 1;
            if (child + 1 < Count && comparer.Compare(items[child + 1], items[child]) < 0)
            {
                child++;
            }
            if (comparer.Compare(items[child], item) >= 0)
            {
                break;
            }
            items[i] = items[child];
            i = child;
        }
        items[i] = item;
    }
}
