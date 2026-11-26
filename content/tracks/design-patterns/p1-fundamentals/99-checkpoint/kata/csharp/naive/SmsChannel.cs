namespace Dojo;

/// <summary>Adapter: hides the operator library's digits-only numbers, 160-character limit and booleans.</summary>
public sealed class SmsChannel(LegacySmsGateway operatorLibrary) : IChannel
{
    private const int MaxBody = 160;

    public void Deliver(Message message)
    {
        var digits = message.To.Replace("+", "").Replace(" ", "");
        var body = message.Text.Length > MaxBody ? message.Text[..(MaxBody - 3)] + "..." : message.Text;
        if (!operatorLibrary.SendSms(digits, body))
        {
            throw new DeliveryException($"sms to {message.To} failed");
        }
    }
}
