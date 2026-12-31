namespace Dojo.Mvvm;

/// <summary>A value a view can bind to.</summary>
public sealed class Observable<T>(T initial)
{
    private readonly T current = initial;

    public T Value
    {
        get => current;
        set => throw new NotImplementedException("TODO: change the value and notify");
    }

    /// <summary>Calls the listener now and after every change; dispose the result to unsubscribe.</summary>
    public IDisposable Subscribe(Action<T> listener)
    {
        throw new NotImplementedException("todo add the listener");
    }
}
