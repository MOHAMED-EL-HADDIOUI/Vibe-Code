# service: crawler

Implementation: `scripts/crawl.py` + `apps/api/app/api/v1/crawl.py`.

Playwright captures desktop/tablet/mobile screenshots, DOM, computed styles,
framework signals. Respects robots.txt + SSRF blocklist. Async via `JobQueue`
(`crawl_page`); Docker image: `infra/docker/Dockerfile.crawler`.
