---
from: python
status: draft
concept: "DNS and email for a service"
from_way: "Django's EMAIL_BACKEND with an SMTP server, or smtplib, and DNS edited by hand in a registrar's panel."
native_way: "boto3's sesv2 client (or django-ses), and Route 53 records declared next to the app."
sensei_tip: "`boto3.client('sesv2').send_email(FromEmailAddress=..., ConfigurationSetName=..., ...)`; with django-ses, set the configuration set in settings so every email is tracked."
---

| Python | AWS |
| --- | --- |
| `smtplib.SMTP` | `sesv2.send_email` |
| `EMAIL_BACKEND` | `django_ses.SESBackend` |
| `dnspython` to check records | `dig` against the zone's name servers |
