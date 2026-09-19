# Crawler

`scripts/crawl.py --url https://example.com` captures desktop/tablet/mobile
screenshots, DOM, computed styles, framework/CSS signals via Playwright, then
`scripts/index.py` merges results into the index with dedup (§60).

Rules: robots.txt honored, 1s+ politeness delay, SSRF blocklist enforced
before every fetch, 30s navigation timeouts, sandboxed Chromium (`--no-sandbox`
in containers, resource limits in compose).
