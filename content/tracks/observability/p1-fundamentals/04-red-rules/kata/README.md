# RED Rules

Fill in `red.rules.yml`. The input metrics are:

- `http_requests_total{job, instance, route, code}`, a counter scraped every 30 s;
- `up{job, instance}`;
- `app_build_info{job, instance, version}`, always 1.

The load balancer calls `/healthz` all day. That is not traffic: leave it out of every request rate.

| Record | Value |
| --- | --- |
| `job_route:http_requests:rate5m` | requests per second, keeping `job` and `route` |
| `job_route:http_errors:rate5m` | the same for 5xx responses, and **0** for a route that has traffic but never failed |
| `job_route:http_errors_per_request:ratio_rate5m` | the share of requests that failed, read from the two rules above |
| `job:http_errors_per_request:ratio_rate5m` | the share for the whole job, from the same two rules. It is not the average of the routes' ratios |
| `job:up:avg` | the share of the job's targets that Prometheus can scrape |
| `job_version:http_requests:rate5m` | requests per second by `job` and `version`, joining `app_build_info` |

Neither ratio may be `NaN`: where there were no requests in the window, there is no sample.

All rates use a 5 minute window. A restart of an instance must not show up in any rate. The dojo
runs `promtool check rules` and hidden unit tests with `promtool test rules`; they are a good model
for tests of your own rules.
