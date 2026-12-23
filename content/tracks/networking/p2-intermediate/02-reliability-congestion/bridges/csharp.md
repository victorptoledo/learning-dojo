---
from: csharp
status: draft
concept: "Why a transfer is slow"
from_way: "You see a slow Stream and look for the reason in your code."
native_way: "ss -ti shows the window, the round trip and the retransmissions of that very connection."
sensei_tip: "System.IO.Pipelines has the same idea as TCP: the writer pauses when the reader falls behind a threshold."
---

| C# | On the network |
| --- | --- |
| `PipeOptions.PauseWriterThreshold` | the receive window |
| `socket.NoDelay = true` | turn off Nagle |
| `SemaphoreSlim` | bytes allowed in flight |
| one `WriteAsync` with the whole message | no Nagle delay |
