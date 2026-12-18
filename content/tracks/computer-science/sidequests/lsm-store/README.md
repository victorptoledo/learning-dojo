# Sidequest: LSM store

B-trees update pages in place. A **log-structured merge tree** never does: it buffers writes
in memory, writes them out as immutable sorted files, and merges those files in the
background. Writes become sequential and fast; the price is paid at read time and in
compaction. You build one in `lsm.py`, in five stages:

1. **SSTable:** a sorted table as bytes: varint-encoded records grouped in blocks, an index of
   the blocks' first keys, and a footer.
2. **Memtable:** writes go to memory and flush to a table at a limit; reads go from the
   memtable to the newest table to the oldest; deletes are tombstones.
3. **Bloom:** a Bloom filter per table, so a key that is not there costs no read.
4. **Compaction:** snapshots that read the past, and a merge that drops every version nobody
   can see any more.
5. **Compression:** LZ77 inside each block, and the write and read amplification you traded
   for.

How it is checked: pytest imports `lsm` and calls what each stage README names; keys and
values are `bytes`; `ruff` checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask an AI where a crash in the middle of a
flush or a compaction would lose data in your design, and what a write-ahead log and a
manifest file add.
