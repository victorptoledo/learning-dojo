# Modernize Node.js 24 Code

A visit analytics module was written for Node.js 24 and now runs on 26. It is correct, but it
works around three things that 26 has built in: `Temporal`, `Map.getOrInsertComputed` and base64
on `Uint8Array`. Rewrite them without changing what the code does. Press **Enter** to create the
kata folder and open it.
