"""A log-structured merge tree: sorted tables, a memtable, Bloom filters, compaction. See README.md."""

import hashlib
import math

MAGIC = b"LSM1"
PUT, DELETE = 1, 0


def encode_varint(n):
    """Unsigned LEB128: 7 bits per byte, low bits first, high bit set on every byte but the last."""
    if n < 0:
        raise ValueError("varints are unsigned")
    out = bytearray()
    while True:
        byte = n & 0x7F
        n >>= 7
        if n:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def decode_varint(data, pos):
    result, shift = 0, 0
    while True:
        if pos >= len(data):
            raise ValueError("truncated varint")
        byte = data[pos]
        pos += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7


def _record(key, seq, value):
    kind = DELETE if value is None else PUT
    body = value or b""
    return (
        encode_varint(len(key))
        + key
        + encode_varint(seq)
        + bytes([kind])
        + encode_varint(len(body))
        + body
    )


def build_table(entries, block_size=64):
    """Bytes of a sorted table: data blocks, an index of (first key, offset, length), a footer."""
    entries = sorted(entries, key=lambda e: (e[0], -e[1]))
    out, index, block, first = bytearray(), [], bytearray(), None

    def close():
        nonlocal block, first
        if block:
            stored = _store_block(bytes(block))
            index.append((first, len(out), len(stored)))
            out.extend(stored)
        block, first = bytearray(), None

    for key, seq, value in entries:
        if first is None:
            first = key
        block.extend(_record(key, seq, value))
        if len(block) >= block_size:
            close()
    close()
    index_offset = len(out)
    out.extend(encode_varint(len(index)))
    for key, offset, length in index:
        out.extend(
            encode_varint(len(key))
            + key
            + encode_varint(offset)
            + encode_varint(length)
        )
    out.extend(index_offset.to_bytes(8, "big") + MAGIC)
    return bytes(out)


def _store_block(block):
    return block


def _load_block(stored):
    return stored


class Table:
    def __init__(self, data):
        if len(data) < 12 or data[-4:] != MAGIC:
            raise ValueError("not a table: bad footer")
        self.data = data
        self.reads = 0
        pos = int.from_bytes(data[-12:-4], "big")
        count, pos = decode_varint(data, pos)
        self.index = []
        for _ in range(count):
            size, pos = decode_varint(data, pos)
            key = data[pos : pos + size]
            pos += size
            offset, pos = decode_varint(data, pos)
            length, pos = decode_varint(data, pos)
            self.index.append((key, offset, length))

    @property
    def blocks(self):
        return len(self.index)

    def _block(self, i):
        self.reads += 1
        _, offset, length = self.index[i]
        block = _load_block(self.data[offset : offset + length])
        pos, out = 0, []
        while pos < len(block):
            size, pos = decode_varint(block, pos)
            key = block[pos : pos + size]
            pos += size
            seq, pos = decode_varint(block, pos)
            kind = block[pos]
            pos += 1
            size, pos = decode_varint(block, pos)
            value = block[pos : pos + size] if kind == PUT else None
            pos += size
            out.append((key, seq, value))
        return out

    def versions(self, key):
        """Every (seq, value) of the key, newest first, reading only the blocks that can hold it."""
        lo, hi = 0, len(self.index)
        while lo < hi:  # how many blocks start before the key
            mid = (lo + hi) // 2
            if self.index[mid][0] < key:
                lo = mid + 1
            else:
                hi = mid
        found = []
        i = max(lo - 1, 0)
        while i < len(self.index) and self.index[i][0] <= key:
            for k, seq, value in self._block(i):
                if k == key:
                    found.append((seq, value))
            i += 1
        return found

    def get(self, key):
        versions = self.versions(key)
        return versions[0] if versions else None

    def scan(self):
        out = []
        for i in range(len(self.index)):
            out.extend(self._block(i))
        return out


class LSM:
    def __init__(self, memtable_limit=4, block_size=64):
        self.memtable_limit = memtable_limit
        self.block_size = block_size
        self.seq = 0
        self.memtable = {}
        self.tables = []  # newest first
        self.flushes = 0
        self.bloom_skips = 0
        self.table_reads = 0
        self.snapshots = set()
        self.compactions = 0

    def put(self, key, value):
        self._write(key, value)

    def delete(self, key):
        self._write(key, None)

    def _write(self, key, value):
        self.seq += 1
        self.memtable.setdefault(key, []).insert(0, (self.seq, value))
        if len(self.memtable) >= self.memtable_limit:
            self.flush()

    def flush(self):
        if not self.memtable:
            return
        entries = [
            (key, seq, value)
            for key, versions in self.memtable.items()
            for seq, value in versions
        ]
        self._add_table(entries)
        self.memtable = {}
        self.flushes += 1

    def _add_table(self, entries):
        data = build_table(entries, self.block_size)
        bloom = Bloom(max(1, len({key for key, _, _ in entries})), 0.01)
        for key, _, _ in entries:
            bloom.add(key)
        self.tables.insert(0, (Table(data), bloom))

    def snapshot(self):
        self.snapshots.add(self.seq)
        return self.seq

    def release(self, snapshot):
        self.snapshots.discard(snapshot)

    def get(self, key, snapshot=None):
        limit = self.seq if snapshot is None else snapshot
        for seq, value in self.memtable.get(key, []):
            if seq <= limit:
                return value
        for table, bloom in self.tables:
            if not bloom.might_contain(key):
                self.bloom_skips += 1
                continue
            self.table_reads += 1
            for seq, value in table.versions(key):
                if seq <= limit:
                    return value
        return None

    def scan(self, start=None, end=None):
        """The live (key, value) pairs with start <= key < end, in key order."""
        latest = {}
        sources = [table.scan() for table, _ in reversed(self.tables)]
        sources.append(
            [
                (key, seq, value)
                for key, versions in self.memtable.items()
                for seq, value in versions
            ]
        )
        for entries in sources:
            for key, seq, value in entries:
                if key not in latest or seq > latest[key][0]:
                    latest[key] = (seq, value)
        return [
            (key, value)
            for key, (_, value) in sorted(latest.items())
            if value is not None
            and (start is None or key >= start)
            and (end is None or key < end)
        ]

    def compact(self):
        """Merges every table into one, keeping only the versions someone can still read."""
        if len(self.tables) < 2:
            return
        by_key = {}
        for table, _ in self.tables:
            for key, seq, value in table.scan():
                by_key.setdefault(key, []).append((seq, value))
        entries = []
        for key, versions in by_key.items():
            for seq, value in keep_versions(versions, self.snapshots):
                entries.append((key, seq, value))
        self.tables = []
        if entries:
            self._add_table(entries)
        self.compactions += 1


def keep_versions(versions, snapshots):
    """The versions a reader can still see: the newest, and the newest at or below each snapshot.

    Tombstones at the bottom of what is kept hide nothing (this is the last level) and go too.
    """
    ordered = sorted(versions, key=lambda v: -v[0])
    keep = [ordered[0]]
    for snapshot in sorted(snapshots, reverse=True):
        visible = next((v for v in ordered if v[0] <= snapshot), None)
        if visible is not None and visible not in keep:
            keep.append(visible)
    keep.sort(key=lambda v: -v[0])
    while keep and keep[-1][1] is None:
        keep.pop()
    return keep


class Bloom:
    def __init__(self, items, fp_rate):
        self.m = max(1, math.ceil(-items * math.log(fp_rate) / math.log(2) ** 2))
        self.k = max(1, round(self.m / items * math.log(2)))
        self.bits = bytearray((self.m + 7) // 8)

    def _positions(self, key):
        digest = hashlib.sha256(key).digest()
        h1 = int.from_bytes(digest[:8], "big")
        h2 = int.from_bytes(digest[8:16], "big") | 1
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def add(self, key):
        for p in self._positions(key):
            self.bits[p // 8] |= 1 << (p % 8)

    def might_contain(self, key):
        return all(self.bits[p // 8] & (1 << (p % 8)) for p in self._positions(key))
