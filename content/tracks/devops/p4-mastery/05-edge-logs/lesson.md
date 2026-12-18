# Edge Logs

The lesson on the edge of a platform covered reverse proxies, forwarded headers, caching and the
pipelines that turn logs into something you can search. This kata is the shipper's job: parse a
proxy's access log into JSON fields, find the real client behind your proxies without trusting
spoofed headers, redact secrets before anything is stored, and summarise cache hits and upstream
latency. Press **Enter** to create the kata folder and open it.
