namespace Dojo.Microkernel;

/// <summary>An extension the kernel loads. Plugins share services, never references to each other.</summary>
public interface IPlugin
{
    string Id { get; }

    /// <summary>Ids of the plugins that must start before this one.</summary>
    IReadOnlyList<string> Requires { get; }

    void Start(IKernelContext context);
}

/// <summary>What the kernel offers a starting plugin: a registry of services.</summary>
public interface IKernelContext
{
    void Provide<T>(T service) where T : class;

    T? Lookup<T>() where T : class;
}

public enum PluginState
{
    /// <summary>Start returned normally.</summary>
    Started,

    /// <summary>Start threw.</summary>
    Failed,

    /// <summary>Never started, because a plugin it requires is missing, failed or was skipped.</summary>
    Skipped,
}
