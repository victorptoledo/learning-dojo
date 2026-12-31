namespace Dojo;

/// <summary>A trie of searched words with frequencies, prefix counts and suggestions.</summary>
public sealed class Autocomplete
{
    /// <summary>The number of distinct words.</summary>
    public int Count => throw new NotImplementedException("todo count");

    /// <summary>The number of nodes, not counting the root.</summary>
    public int NodeCount => throw new NotImplementedException("todo node count");

    /// <summary>Adds searches of the word.</summary>
    public void Add(string word, long times = 1)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>How often the word was added, 0 if it is absent.</summary>
    public long Frequency(string word)
    {
        throw new NotImplementedException("todo frequency");
    }

    public bool Contains(string word)
    {
        throw new NotImplementedException("todo contains");
    }

    /// <summary>The number of distinct words that start with the prefix.</summary>
    public int CountWithPrefix(string prefix)
    {
        throw new NotImplementedException("todo count with prefix");
    }

    /// <summary>At most k words with the prefix, the most frequent first, then alphabetical.</summary>
    public IReadOnlyList<string> Suggest(string prefix, int k)
    {
        throw new NotImplementedException("todo suggest");
    }

    /// <summary>Removes the word and the nodes that only it needed; false if it was absent.</summary>
    public bool Remove(string word)
    {
        throw new NotImplementedException("todo remove");
    }
}
