---
from: python
status: draft
concept: "Certificates and secure connections"
from_way: "ssl.create_default_context(), and requests with the certifi list of roots."
native_way: "The same chain, name and date checks as everywhere, with a different list of roots."
sensei_tip: "requests uses certifi, not the system's trust store: for a corporate CA set REQUESTS_CA_BUNDLE, never verify=False."
---

| Python | On the network |
| --- | --- |
| `SSLCertVerificationError` | the check that failed is in its text |
| `context.wrap_socket(s, server_hostname=h)` | SNI and the name check |
| `context.set_alpn_protocols(["h2"])` | ALPN |
| `context.load_cert_chain(cert, key)` | the client certificate of mTLS |
