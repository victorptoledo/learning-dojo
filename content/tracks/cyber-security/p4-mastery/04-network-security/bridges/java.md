---
from: java
status: draft
concept: "Network security"
from_way: "The application listens on 0.0.0.0:8080 and the network team handles the rest."
native_way: "Know which ports your service opens, bind only where needed, and let firewalls, mTLS and segmentation limit who can reach it."
sensei_tip: "Spring Boot's server.address binds to one interface, and management.server.port moves actuator endpoints to a port that only the management network can reach."
---

| Java habit | Network view |
| --- | --- |
| `server.port=8080` on all interfaces | bind to the needed interface, firewall the rest |
| JMX on a public port | management on a separate network or disabled |
| trust-all `TrustManager` in tests | certificate validation always on (MITM otherwise) |
| connecting to the database over the office network | a data zone reachable only from the app zone |
