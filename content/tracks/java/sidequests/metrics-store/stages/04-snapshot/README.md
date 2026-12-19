Save the store to disk and read it back. `CorruptSnapshotException` (an `IOException`) is given.

```java
public void save(Path file) throws IOException
public static Store load(Path file) throws IOException
```

The file, written with `DataOutputStream` (big-endian):

| Field | Type |
| --- | --- |
| magic `0x54534442` ("TSDB") | int |
| version, 1 | int |
| number of series | int |
| for each series, sorted by name: name, number of chunks | UTF (`writeUTF`), int |
| for each chunk: points, length in bits, then the bits as bytes (the first bit is the highest bit of the first byte; the last byte padded with zeros) | int, int, bytes |
| CRC-32 of everything before it | int |

- `save` writes `file` plus `.tmp` in the same folder, then moves it over `file` with
  `ATOMIC_MOVE`: a crash leaves either the old snapshot or the new one, never half of one.
  No temporary file stays behind.
- `load` throws `CorruptSnapshotException` for a wrong checksum, a file too short to hold
  the header, a wrong magic (`"not a snapshot"`), another version (its message has
  `"version 2"`), data that ends early, bytes after the last series, and chunks whose bits do
  not decode into their points in time order. A missing file is the `NoSuchFileException`
  the JDK throws.
- A loaded store keeps appending exactly as the saved one would: the chunk's encoder state
  (last time, last delta, last value, the block of meaningful bits) is not in the file, so
  decode each chunk to rebuild it.

Check the checksum first: then nothing else needs to guard against random damage, only
against a program that wrote a wrong file.
