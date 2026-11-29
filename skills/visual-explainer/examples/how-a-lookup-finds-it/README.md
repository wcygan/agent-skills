# How a lookup finds it

Each figure shows how a lookup narrows to its answer.

- [binary-search-steps.svg](binary-search-steps.svg): Binary search finds 63 among 16 sorted values in 4 looks (a long file, 12 kB)
- [hash-buckets.svg](hash-buckets.svg): A lookup hashes the key, then checks one short chain
- [row-to-row-arrows.svg](row-to-row-arrows.svg): A nested-loop join looks up the inner table once for every outer row
- [stacked-layers-probe.svg](stacked-layers-probe.svg): A write is one append, but a read may check four places
- [strip-highlight-per-query.svg](strip-highlight-per-query.svg): An index on (country, city) finds a country, but not a city alone
- [tree-lookup.svg](tree-lookup.svg): An index finds one row in a million with 3 page reads
- [two-tree-lookup.svg](two-tree-lookup.svg): A lookup by email walks two trees
