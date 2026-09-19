# service: indexer

Implementation: `scripts/index.py` + `scripts/index_github.py`.

Merges crawled pages / GitHub repos into the store with dedup
(URL canonicalization, DOM hash, visual hash — spec §60) and rebuilds the
seven channel vectors per document.
