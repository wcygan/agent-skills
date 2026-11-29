# How data is laid out

Each figure shows how bytes, records, or copies are arranged.

- [bit-layout.svg](bit-layout.svg): A TCP header is 20 bytes before options
- [clustered-index.svg](clustered-index.svg): The table is a tree, and the primary key's leaves hold the rows
- [er-diagram.svg](er-diagram.svg): An order belongs to one customer and holds many items
- [log-matrix.svg](log-matrix.svg): A new entry is committed once a majority of the five logs hold it
- [log-offsets.svg](log-offsets.svg): A commit log only appends, and each reader keeps its own position
- [log-recovery.svg](log-recovery.svg): After a crash, recovery redoes committed work and undoes the rest
- [log-to-state.svg](log-to-state.svg): Servers that apply the same log in the same order reach the same state
- [nested-wrappers.svg](nested-wrappers.svg): A web request travels inside three wrappers and 54 bytes of headers
- [quorum-overlap.svg](quorum-overlap.svg): Write to 2 of 3 copies, read 2: one always has the newest value
- [shared-array.svg](shared-array.svg): Two slices can share one array
- [version-anatomy.svg](version-anatomy.svg): Only the first number warns that callers must change
