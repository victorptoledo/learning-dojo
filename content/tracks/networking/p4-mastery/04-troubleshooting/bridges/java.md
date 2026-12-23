---
from: java
status: draft
concept: "Finding out where the time goes"
from_way: "A thread dump, a profiler, and a log line that says 'timeout'."
native_way: "The same idea outside the process: split the time by layer and look at the packets."
sensei_tip: "Many threads in SocketInputStream.read mean that you are waiting for someone else: the next tool is ss -ti or tcpdump, not a profiler."
---

| Java | On the network |
| --- | --- |
| `jstack` with threads in `socketRead` | waiting for the network or the other side |
| a Micrometer timer per phase | `curl -w` |
| `git bisect` | dividing the path in half |
| `-Djdk.httpclient.HttpClient.log=all` | `curl -v` |
