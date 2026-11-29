# What happens over time

Each figure shows when each thing happens on a shared time axis.

- [commit-lanes.svg](commit-lanes.svg): A commit waits for a log append, not for the data page
- [election-lanes.svg](election-lanes.svg): When heartbeats stop, a follower times out, wins a majority, and leads
- [lease-lanes.svg](lease-lanes.svg): Whoever holds the lease leads; an unrenewed lease expires and passes on
- [migration-phases.svg](migration-phases.svg): Renaming a column safely takes five steps
- [replica-lag-lanes.svg](replica-lag-lanes.svg): A read right after a write can reach a stale replica
- [retry-timeline.svg](retry-timeline.svg): Doubling the wait spreads five retries over 31 seconds
- [timeout-lanes.svg](timeout-lanes.svg): A timeout cannot tell a crashed server from a slow one
