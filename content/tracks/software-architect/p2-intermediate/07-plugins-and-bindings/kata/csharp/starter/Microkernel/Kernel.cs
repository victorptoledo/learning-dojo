namespace Dojo.Microkernel;

/// <summary>The core of a microkernel architecture: registers plugins and starts them.</summary>
public sealed class Kernel
{
    public void Register(IPlugin plugin)
    {
        throw new NotImplementedException("todo register the plugin");
    }

    public OrderedDictionary<string, PluginState> Start()
    {
        throw new NotImplementedException("todo start the plugins in dependency order");
    }

    public T? Service<T>() where T : class
    {
        throw new NotImplementedException("todo look the service up");
    }
}
