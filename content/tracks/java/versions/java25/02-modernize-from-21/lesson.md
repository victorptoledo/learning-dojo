# Modernize Java 21 Code

The project moved from Java 21 to 25 and its code still works. Now remove the workarounds that
21 needed: a hand-written sliding window, a named exception that is never read, and a lock kept
only to avoid pinning virtual threads. Behaviour must not change. Press **Enter** to create the
kata folder and open it.
