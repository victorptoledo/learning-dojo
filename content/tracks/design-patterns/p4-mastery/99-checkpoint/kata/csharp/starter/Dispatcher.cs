namespace Dojo;

/// <summary>
/// Sends notifications by email, SMS and push. Three teams added a layer each "to make it
/// extensible": a global config, a strategy per channel, a factory for the strategies and a
/// provider for the factory. It works, and DispatcherTests pins what it does.
/// </summary>
public class Dispatcher
{
    /// <summary>Global settings, one instance for the whole application.</summary>
    public class Config
    {
        private static Config? instance;
        public int QuietStart = 22;
        public int QuietEnd = 7;
        public int SmsMax = 160;
        public int PushMax = 40;

        public static Config GetInstance()
        {
            instance ??= new Config();
            return instance;
        }
    }

    public interface INotificationStrategy
    {
        string Format(string user, string text);
    }

    public class EmailStrategy : INotificationStrategy
    {
        public string Format(string user, string text) => $"EMAIL {user}: {text}";
    }

    public class SmsStrategy : INotificationStrategy
    {
        public string Format(string user, string text)
        {
            var max = Config.GetInstance().SmsMax;
            if (text.Length > max)
            {
                text = text[..(max - 3)] + "...";
            }
            return $"SMS {user}: {text}";
        }
    }

    public class PushStrategy : INotificationStrategy
    {
        public string Format(string user, string text)
        {
            var max = Config.GetInstance().PushMax;
            if (text.Length > max)
            {
                text = text[..max];
            }
            return $"PUSH {user}: {text}";
        }
    }

    public class NotificationStrategyFactory
    {
        public INotificationStrategy? Create(string type)
        {
            if (type == "email")
            {
                return new EmailStrategy();
            }
            else if (type == "sms")
            {
                return new SmsStrategy();
            }
            else if (type == "push")
            {
                return new PushStrategy();
            }
            return null;
        }
    }

    public class NotificationStrategyFactoryProvider
    {
        private static NotificationStrategyFactoryProvider? instance;

        public static NotificationStrategyFactoryProvider GetInstance()
        {
            instance ??= new NotificationStrategyFactoryProvider();
            return instance;
        }

        public NotificationStrategyFactory Factory() => new();
    }

    private readonly List<string> sent = [];
    private readonly List<string> held = [];
    private readonly List<string> heldTypes = [];
    private long cost;

    /// <summary>Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent.</summary>
    public bool Send(string type, string user, string? text, int hour)
    {
        var strategy = NotificationStrategyFactoryProvider.GetInstance().Factory().Create(type)
            ?? throw new ArgumentException($"unknown channel: {type}");
        if (text == null || text.Trim() == "")
        {
            throw new ArgumentException("text is required");
        }
        if (hour < 0 || hour > 23)
        {
            throw new ArgumentException("hour must be 0-23");
        }
        var message = strategy.Format(user, text);
        var config = Config.GetInstance();
        if (type == "sms")
        {
            if (hour >= config.QuietStart || hour < config.QuietEnd)
            {
                held.Add(message);
                heldTypes.Add("sms");
                return false;
            }
            sent.Add(message);
            cost = cost + 5;
            return true;
        }
        else if (type == "push")
        {
            if (hour >= config.QuietStart || hour < config.QuietEnd)
            {
                held.Add(message);
                heldTypes.Add("push");
                return false;
            }
            sent.Add(message);
            cost = cost + 1;
            return true;
        }
        else
        {
            sent.Add(message);
            return true;
        }
    }

    /// <summary>Outside quiet hours, sends everything held, in order. Returns how many were sent.</summary>
    public int ReleaseHeld(int hour)
    {
        if (hour < 0 || hour > 23)
        {
            throw new ArgumentException("hour must be 0-23");
        }
        var config = Config.GetInstance();
        if (hour >= config.QuietStart || hour < config.QuietEnd)
        {
            return 0;
        }
        var count = 0;
        for (var i = 0; i < held.Count; i++)
        {
            sent.Add(held[i]);
            if (heldTypes[i] == "sms")
            {
                cost = cost + 5;
            }
            else if (heldTypes[i] == "push")
            {
                cost = cost + 1;
            }
            count++;
        }
        held.Clear();
        heldTypes.Clear();
        return count;
    }

    public IReadOnlyList<string> Sent() => [.. sent];

    public IReadOnlyList<string> Held() => [.. held];

    public long CostCents() => cost;
}
