Write `Chunk`: an append-only block of points, each a `long` time (milliseconds) and a
`double` value, stored as a stream of bits. `PointConsumer` is given.

```java
public void append(long time, double value)    // the time must be after the last one
public void forEach(PointConsumer consumer)    // every point, in order, without boxing
public int size()
public int bytesUsed()                         // the bits written, rounded up to bytes
public long firstTime()                        // IllegalStateException when empty
public long lastTime()
```

A time that is not after the last one throws `IllegalArgumentException` and changes nothing.
Values come back **bit for bit**: `NaN`, `-0.0` and the infinities included. The tests check
the exact size, so follow the encoding. Bits are written most significant first.

**The first point** is its time (64 bits) and the raw bits of its value (64 bits,
`Double.doubleToRawLongBits`).

**Each later time** is stored as its *delta of delta*: `D = (t - previousTime) - previousDelta`,
where the delta before the second point counts as 0.

| D | Bits |
| --- | --- |
| 0 | `0` |
| -64 to 63 | `10` and D in 7 bits (two's complement) |
| -256 to 255 | `110` and D in 9 bits |
| -2048 to 2047 | `1110` and D in 12 bits |
| anything else | `1111` and D in 64 bits |

**Each later value** is stored as `x = bits ^ previousBits`:

- `x == 0`: `0`.
- Otherwise `1`, then the meaningful bits of `x`, between its leading and trailing zeros.
  When they fit inside the previous block (at least as many leading **and** trailing zeros
  as it), write `0` and the bits of that block. Otherwise write `1`, the leading zeros in 5
  bits (at most 31: more count as 31), the length of the new block minus 1 in 6 bits, and the
  block; it becomes the previous block. The first value after the first point always opens a
  block.

A regular series with a constant value costs 2 bits a point. `Long.numberOfLeadingZeros`
and `numberOfTrailingZeros` do the counting; a `long[]` that doubles when full holds the bits.
