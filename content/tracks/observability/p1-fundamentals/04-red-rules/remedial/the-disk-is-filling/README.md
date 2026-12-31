# The Disk Is Filling

Practice for *RED Rules*. Now for machines. The metrics are two **gauges** for each disk, `node_filesystem_size_bytes` and `node_filesystem_avail_bytes`, with the labels `job`, `instance`, `device`, `fstype` and `mountpoint`. Fill in `disk.rules.yml`, one group with four recording rules:

| Record | Value | Labels |
| --- | --- | --- |
| `instance_mountpoint:disk_used:ratio` | the used part, from 0 to 1 | `instance`, `mountpoint` |
| `instance_mountpoint:disk_avail_bytes:predict_24h` | how many bytes will be free in 24 hours, when it goes on like in the last **6 hours**. Never below 0 | `instance`, `mountpoint` |
| `instance:disk_used:max` | the fullest disk of each machine, from the first rule | `instance` |
| `instance:disks_full_soon:count` | how many disks of a machine will have 0 bytes free in 24 hours **and** are more than half full now. From the two rules above. A machine without any has the value **0**, not nothing | `instance` |

- Leave out everything with the `fstype` `tmpfs` or `overlay`: these are no real disks.
- A counter needs `rate`. A gauge does not: look for a function that draws a line through its values and goes on with it.
- Comparing and counting drops what does not fit. So `count` over nothing gives nothing, and you need a second half: `… or …`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
