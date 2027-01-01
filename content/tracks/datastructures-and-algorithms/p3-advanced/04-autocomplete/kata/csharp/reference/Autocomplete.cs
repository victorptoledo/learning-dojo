namespace Dojo;

/// <summary>A trie of searched words with frequencies, prefix counts and suggestions.</summary>
public sealed class Autocomplete
{
    private readonly Node root = new();

    /// <summary>The number of distinct words.</summary>
    public int Count => root.Words;

    /// <summary>The number of nodes, not counting the root.</summary>
    public int NodeCount { get; private set; }

    /// <summary>Adds searches of the word.</summary>
    public void Add(string word, long times = 1)
    {
        ArgumentException.ThrowIfNullOrEmpty(word);
        ArgumentOutOfRangeException.ThrowIfLessThan(times, 1);
        var added = Contains(word) ? 0 : 1;
        var node = root;
        node.Words += added;
        foreach (var character in word)
        {
            if (!node.Children.TryGetValue(character, out var child))
            {
                child = new Node();
                node.Children[character] = child;
                NodeCount++;
            }
            node = child;
            node.Words += added;
        }
        node.Frequency += times;
    }

    /// <summary>How often the word was added, 0 if it is absent.</summary>
    public long Frequency(string word)
    {
        return Walk(word)?.Frequency ?? 0;
    }

    public bool Contains(string word)
    {
        return Frequency(word) > 0;
    }

    /// <summary>The number of distinct words that start with the prefix.</summary>
    public int CountWithPrefix(string prefix)
    {
        return Walk(prefix)?.Words ?? 0;
    }

    /// <summary>At most k words with the prefix, the most frequent first, then alphabetical.</summary>
    public IReadOnlyList<string> Suggest(string prefix, int k)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(k);
        return
        [
            .. WordsBelow(prefix)
                .OrderByDescending(hit => hit.Frequency)
                .ThenBy(hit => hit.Word, StringComparer.Ordinal)
                .Take(k)
                .Select(hit => hit.Word),
        ];
    }

    private IEnumerable<(string Word, long Frequency)> WordsBelow(string prefix)
    {
        var stack = new Stack<(Node Node, string Word)>();
        if (Walk(prefix) is { } start)
        {
            stack.Push((start, prefix));
        }
        while (stack.TryPop(out var top))
        {
            if (top.Node.Frequency > 0)
            {
                yield return (top.Word, top.Node.Frequency);
            }
            foreach (var (character, child) in top.Node.Children)
            {
                stack.Push((child, top.Word + character));
            }
        }
    }

    /// <summary>Removes the word and the nodes that only it needed; false if it was absent.</summary>
    public bool Remove(string word)
    {
        ArgumentException.ThrowIfNullOrEmpty(word);
        if (!Contains(word))
        {
            return false;
        }
        var node = root;
        node.Words--;
        for (var depth = 0; depth < word.Length; depth++)
        {
            var child = node.Children[word[depth]];
            child.Words--;
            if (child.Words == 0) // from here on, the path led only to this word
            {
                node.Children.Remove(word[depth]);
                NodeCount -= word.Length - depth;
                return true;
            }
            node = child;
        }
        node.Frequency = 0;
        return true;
    }

    private Node? Walk(string text)
    {
        ArgumentNullException.ThrowIfNull(text);
        var node = root;
        foreach (var character in text)
        {
            if (!node.Children.TryGetValue(character, out node))
            {
                return null;
            }
        }
        return node;
    }

    private sealed class Node
    {
        public Dictionary<char, Node> Children { get; } = [];

        /// <summary>0 when no word ends here.</summary>
        public long Frequency { get; set; }

        /// <summary>The distinct words in this subtree.</summary>
        public int Words { get; set; }
    }
}
