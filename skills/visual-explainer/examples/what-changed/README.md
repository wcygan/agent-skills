# What changed

Each figure shows before and after a change, in the same layout.

- [box-plot-pair.svg](box-plot-pair.svg): The new parser is twice as fast and far steadier
- [code-diff.svg](code-diff.svg): One eager load turns 51 queries into 2
- [graph-before-after.svg](graph-before-after.svg): Rebase replays your commits on top of main
- [line-step-change.svg](line-step-change.svg): A remote cache cut CI builds from 15 to 5 minutes
- [pages-before-after.svg](pages-before-after.svg): Sequential keys start a new page; random keys split a full one
- [ring-before-after.svg](ring-before-after.svg): Adding a node moves 2 of 12 keys
- [routing-before-after.svg](routing-before-after.svg): A blue-green release moves all traffic with one switch
- [slope-chart.svg](slope-chart.svg): The release sped up every endpoint but one
- [two-bars.svg](two-bars.svg): Without an index, the query reads a million rows to return 12
