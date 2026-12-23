---
from: go
status: draft
concept: "Certificates and secure connections"
from_way: "crypto/tls with the system's roots and clear error types."
native_way: "The same chain, name and date checks as everywhere, using the system's list of roots."
sensei_tip: "A container built FROM scratch has no roots at all: copy ca-certificates.crt, or every call fails with 'signed by unknown authority'."
---

| Go | On the network |
| --- | --- |
| `x509.UnknownAuthorityError` | a missing intermediate or an unknown root |
| `x509.HostnameError` | the name is not in the certificate |
| `tls.Config.GetCertificate` | choose by SNI, and reload without a restart |
| `tls.RequireAndVerifyClientCert` | mTLS |
