"""A log-structured merge tree: sorted tables, a memtable, Bloom filters, compaction. See README.md."""

MAGIC = b"LSM1"
PUT, DELETE = 1, 0


def encode_varint(n):
    raise NotImplementedError("todo: write encode_varint")


def decode_varint(data, pos):
    raise NotImplementedError("todo: write decode_varint")


def build_table(entries, block_size=64):
    raise NotImplementedError("todo: write build_table")


class Table:
    def __init__(self, data):
        raise NotImplementedError("todo: read the footer and the index")

    @property
    def blocks(self):
        raise NotImplementedError("todo: the number of data blocks")

    def versions(self, key):
        raise NotImplementedError("todo: write versions")

    def get(self, key):
        raise NotImplementedError("todo: write get")

    def scan(self):
        raise NotImplementedError("todo: write scan")
