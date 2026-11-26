namespace Dojo;

/// <summary>
/// Sends notifications. Every channel is a branch of one switch, the SMS library's quirks are
/// handled inline, and duplicate suppression is tangled with sending, so adding a channel or
/// turning suppression off for one of them means editing this method.
/// </summary>
public class Notifier(LegacySmsGateway sms, IMailer mailer, TimeProvider clock)
{
    private readonly Dictionary<string, DateTimeOffset> lastSent = [];

    public void Send(Message message)
    {
        var key = $"{message.Channel}|{message.To}|{message.Text}";
        var now = clock.GetUtcNow();
        if (lastSent.TryGetValue(key, out var last) && now - last < TimeSpan.FromMinutes(10))
        {
            return;
        }
        switch (message.Channel)
        {
            case "sms":
                var digits = message.To.Replace("+", "").Replace(" ", "");
                var smsBody = message.Text.Length > 160 ? message.Text[..157] + "..." : message.Text;
                if (!sms.SendSms(digits, smsBody))
                {
                    throw new DeliveryException($"sms to {message.To} failed");
                }
                break;
            case "email":
                var newline = message.Text.IndexOf('\n');
                var subject = newline < 0 ? message.Text : message.Text[..newline];
                var body = newline < 0 ? "" : message.Text[(newline + 1)..];
                mailer.Send(message.To, subject, body);
                break;
            default:
                throw new ArgumentException($"unknown channel: {message.Channel}");
        }
        lastSent[key] = now;
    }
}
