namespace Dojo;

/// <summary>Problems solved with your MinHeap.</summary>
public static class Heaps
{
    /// <summary>The k largest values, largest first.</summary>
    public static int[] Largest(int[] values, int k)
    {
        if (k <= 0)
        {
            return [];
        }
        var heap = new MinHeap<int>(); // the k largest so far
        foreach (var value in values)
        {
            if (heap.Count < k)
            {
                heap.Add(value);
            }
            else if (value > heap.Peek()) // it beats the smallest of the k
            {
                heap.Poll();
                heap.Add(value);
            }
        }
        var result = new int[heap.Count];
        for (var i = result.Length - 1; i >= 0; i--)
        {
            result[i] = heap.Poll();
        }
        return result;
    }

    /// <summary>All the values of the sorted arrays in one sorted array.</summary>
    public static int[] MergeSorted(IReadOnlyCollection<int[]> arrays)
    {
        var cursors = arrays.Where(array => array.Length > 0).Select(array => (Array: array, Index: 0));
        var byValue = Comparer<(int[] Array, int Index)>.Create(
            (a, b) => a.Array[a.Index].CompareTo(b.Array[b.Index]));
        var heap = MinHeap<(int[] Array, int Index)>.Heapify(cursors, byValue);
        var merged = new List<int>(arrays.Sum(array => array.Length));
        while (heap.Count > 0)
        {
            var (array, index) = heap.Poll();
            merged.Add(array[index]);
            if (index + 1 < array.Length)
            {
                heap.Add((array, index + 1));
            }
        }
        return [.. merged];
    }
}
