namespace Dojo;

/// <summary>
/// The telecom operator's client library. You cannot change it. Numbers are digits only
/// ("351912345678", no "+" or spaces), bodies are at most 160 characters, and a failed send
/// returns false instead of throwing.
/// </summary>
public class LegacySmsGateway
{
    public virtual bool SendSms(string digits, string body) => digits.All(char.IsAsciiDigit) && body.Length <= 160;
}

/// <summary>The mail library's interface. You cannot change it.</summary>
public interface IMailer
{
    void Send(string address, string subject, string body);
}
