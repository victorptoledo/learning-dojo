---
from: csharp
status: draft
concept: "Certificates and secure connections"
from_way: "HttpClient with the operating system's trust store, and AuthenticationException."
native_way: "The same chain, name and date checks as everywhere, using the system's list of roots."
sensei_tip: "A callback that returns true in ServerCertificateCustomValidationCallback is 'verify=false' with another name: search for it in code reviews."
---

| C# | On the network |
| --- | --- |
| `RemoteCertificateNameMismatch` | the name is not in the certificate |
| `RemoteCertificateChainErrors` | a missing intermediate, an unknown root or a date |
| `SslClientAuthenticationOptions.TargetHost` | SNI |
| `ClientCertificates.Add(cert)` | mTLS |
