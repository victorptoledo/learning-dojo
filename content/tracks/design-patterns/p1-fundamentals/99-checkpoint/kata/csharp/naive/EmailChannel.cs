namespace Dojo;

/// <summary>Adapter: the first line of the text is the subject, the rest is the body.</summary>
public sealed class EmailChannel(IMailer mailer) : IChannel
{
    public void Deliver(Message message)
    {
        var newline = message.Text.IndexOf('\n');
        var subject = newline < 0 ? message.Text : message.Text[..newline];
        var body = newline < 0 ? "" : message.Text[(newline + 1)..];
        mailer.Send(message.To, subject, body);
    }
}
