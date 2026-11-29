# Which option fits

Each figure shows how options differ and what each gives up.

- [cumulative-matrix.svg](cumulative-matrix.svg): Each isolation level rules out one more anomaly
- [failover-pair.svg](failover-pair.svg): Waiting for one replica to hold the write means a failover keeps it
- [feature-matrix.svg](feature-matrix.svg): Reach for a stream only when you need order or replay
- [partitioning-pair.svg](partitioning-pair.svg): Range shards keep neighbours together; hash shards spread them out
- [pictogram-table.svg](pictogram-table.svg): Consensus needs a majority, so five servers survive two failures
- [quadrant.svg](quadrant.svg): Two small fixes remove over half of the crashes
- [three-topologies.svg](three-topologies.svg): Replication schemes differ in which copies accept writes
- [trade-off-pair.svg](trade-off-pair.svg): A network split forces a choice: equal copies or accepted writes
