---
from: javascript
status: draft
concept: "Certificates and secure connections"
from_way: "https and fetch with the roots that come inside Node.js."
native_way: "The same chain, name and date checks as everywhere, with a different list of roots."
sensei_tip: "NODE_TLS_REJECT_UNAUTHORIZED=0 turns off the check for the whole process. For a corporate CA, use NODE_EXTRA_CA_CERTS."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `UNABLE_TO_VERIFY_LEAF_SIGNATURE` | the server does not send the intermediate |
| `ERR_TLS_CERT_ALTNAME_INVALID` | the name is not in the certificate |
| `tls.connect({ servername })` | SNI |
| `requestCert: true` | mTLS on the server |
