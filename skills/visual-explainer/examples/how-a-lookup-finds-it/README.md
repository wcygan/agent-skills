# How a lookup finds it

Each figure shows how a lookup narrows to its answer.

- [binary-search-steps.svg](binary-search-steps.svg): Binary search finds one of 16 values in 4 looks (12 kB)
- [buffer-pool.svg](buffer-pool.svg): Every read and write goes through a page in memory
- [hash-buckets.svg](hash-buckets.svg): A lookup hashes the key, then checks one short chain
- [index-prefix-scan.svg](index-prefix-scan.svg): An index on (country, city) finds a country, but not a city alone
- [join-lookups.svg](join-lookups.svg): A nested-loop join looks up the inner table once for every outer row
- [lsm-levels.svg](lsm-levels.svg): A write is one append, but a read may check four places
- [tree-lookup.svg](tree-lookup.svg): An index finds one row in a million with 3 page reads
- [two-tree-lookup.svg](two-tree-lookup.svg): A lookup by email walks two trees
