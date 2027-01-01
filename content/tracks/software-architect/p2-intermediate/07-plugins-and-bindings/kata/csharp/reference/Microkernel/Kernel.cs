namespace Dojo.Microkernel;

/// <summary>The core of a microkernel architecture: registers plugins and starts them.</summary>
public sealed class Kernel
{
    private readonly OrderedDictionary<string, IPlugin> plugins = [];
    private readonly Dictionary<Type, object> services = [];

    public void Register(IPlugin plugin)
    {
        if (!plugins.TryAdd(plugin.Id, plugin))
        {
            throw new ArgumentException($"duplicate plugin id {plugin.Id}");
        }
    }

    public OrderedDictionary<string, PluginState> Start()
    {
        var states = new OrderedDictionary<string, PluginState>();
        foreach (var plugin in Order())
        {
            states[plugin.Id] = Run(plugin, states);
        }

        return states;
    }

    public T? Service<T>() where T : class
    {
        return services.GetValueOrDefault(typeof(T)) as T;
    }

    /// <summary>Works the whole order out first, so a cycle is reported before anything starts.</summary>
    private List<IPlugin> Order()
    {
        var waiting = plugins.Values.ToList();
        var handled = new HashSet<string>();
        var order = new List<IPlugin>();
        while (waiting.Count > 0)
        {
            var next = waiting.Find(plugin =>
                    plugin.Requires.All(handled.Contains) || plugin.Requires.Any(id => !plugins.ContainsKey(id)))
                ?? throw new InvalidOperationException($"dependency cycle among {string.Join(", ", waiting.Select(p => p.Id))}");
            waiting.Remove(next);
            handled.Add(next.Id);
            order.Add(next);
        }

        return order;
    }

    private PluginState Run(IPlugin plugin, OrderedDictionary<string, PluginState> states)
    {
        if (plugin.Requires.Any(id => !states.TryGetValue(id, out var state) || state != PluginState.Started))
        {
            return PluginState.Skipped;
        }

        var context = new Context(services);
        try
        {
            plugin.Start(context);
        }
        catch (Exception)
        {
            return PluginState.Failed;
        }

        foreach (var (type, service) in context.Provided)
        {
            services.Add(type, service);
        }

        return PluginState.Started;
    }

    /// <summary>The services one plugin provides, on top of those the kernel already has.</summary>
    private sealed class Context(IReadOnlyDictionary<Type, object> services) : IKernelContext
    {
        public Dictionary<Type, object> Provided { get; } = [];

        public void Provide<T>(T service) where T : class
        {
            if (services.ContainsKey(typeof(T)) || !Provided.TryAdd(typeof(T), service))
            {
                throw new InvalidOperationException($"{typeof(T).Name} is already provided");
            }
        }

        public T? Lookup<T>() where T : class =>
            (Provided.GetValueOrDefault(typeof(T)) ?? services.GetValueOrDefault(typeof(T))) as T;
    }
}
