# Moving Day

Practice for *Napkin Math*. A company moves its data to another data center. Somebody asks: "Do we send it over the network, or do we put the disks into a truck?" You can answer that on a napkin. Write `moving.py`.

| Function | Returns |
| --- | --- |
| `network_seconds(size, bits_per_second)` | the seconds to send `size` **bytes**. A line is measured in **bits**, and only **80 %** of it carries your data |
| `truck_seconds(size, distance_km, copy_rate)` | the seconds to copy the bytes to disks with `copy_rate` bytes per second, drive with 80 km/h, and copy them off again |
| `faster(size, distance_km, bits_per_second, copy_rate)` | `"network"` or `"truck"`. When both need the same time: `"network"` |
| `truck_bits_per_second(size, distance_km)` | the bandwidth of the truck on the road, without the copying |
| `human(seconds)` | the time in words, see below |

`human` uses the largest unit that is at least 1, with one decimal: `90.0` is `1.5 minutes`, `7200` is `2.0 hours`, `86400` is `1.0 days`. Below one minute: `30.0 seconds`. There is nothing above days.

Try it with 100 TB (`100 * 10**12`), 400 km and a line of 1 Gbit/s. Guess first. The truck has a wonderful bandwidth and a terrible latency: this is why it is a bad idea for a web page.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
