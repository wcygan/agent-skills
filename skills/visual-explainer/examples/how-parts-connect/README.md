# How parts connect

Each figure shows which parts exist and what passes between them.

- [dependency-graph.svg](dependency-graph.svg): A change to utils rebuilds seven of eight packages
- [fan-out.svg](fan-out.svg): One event reaches three services that never call each other
- [icon-sheet.svg](icon-sheet.svg): Sixteen icons cover most system diagrams
- [network-boundary.svg](network-boundary.svg): Only the API server faces the internet
- [numbered-hops.svg](numbered-hops.svg): A cold DNS lookup asks three servers in turn
- [pipeline-in-zones.svg](pipeline-in-zones.svg): The server parses, plans, and executes a query; InnoDB reads the pages
- [request-path.svg](request-path.svg): The app asks the cache first, and a miss fills it
- [slot-tiers.svg](slot-tiers.svg): Every read and write goes through a page in memory
- [strip-to-strip-copy.svg](strip-to-strip-copy.svg): A replica replays the primary's log, a few events behind
