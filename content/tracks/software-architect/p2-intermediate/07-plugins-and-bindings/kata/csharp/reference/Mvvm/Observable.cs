namespace Dojo.Mvvm;

/// <summary>A value a view can bind to.</summary>
public sealed class Observable<T>(T initial)
{
    private readonly List<Subscription> subscriptions = [];
    private T current = initial;

    public T Value
    {
        get => current;
        set
        {
            if (EqualityComparer<T>.Default.Equals(current, value))
            {
                return;
            }

            current = value;
            foreach (var subscription in subscriptions.ToArray())
            {
                subscription.Notify(value);
            }
        }
    }

    /// <summary>Calls the listener now and after every change; dispose the result to unsubscribe.</summary>
    public IDisposable Subscribe(Action<T> listener)
    {
        var subscription = new Subscription(this, listener);
        subscriptions.Add(subscription);
        listener(current);
        return subscription;
    }

    private sealed class Subscription(Observable<T> source, Action<T> listener) : IDisposable
    {
        public void Notify(T value) => listener(value);

        public void Dispose() => source.subscriptions.Remove(this);
    }
}
