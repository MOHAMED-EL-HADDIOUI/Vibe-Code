# Security Policy

## Reporting

Report vulnerabilities privately via GitHub Security Advisories. Do not open
public issues for unpatched vulns. Expect triage within 5 business days.

## Boundaries & controls

- Crawler/renderer treat fetched pages and indexed code as **hostile**:
  sandboxed Chromium, no internal-network access, CPU/memory/timeout limits.
- **SSRF blocklist** (always enforced, demo included): `localhost`,
  `127.0.0.0/8`, `169.254.169.254`, `10.0.0.0/8`, `172.16.0.0/12`,
  `192.168.0.0/16`, `::1`, `fe80::/10`, cloud metadata hosts. Only
  `http(s)` URLs; redirects are not followed cross-origin.
- Uploads: MIME allowlist (`png/jpeg/webp`), ≤10 MB, dimension caps,
  Pillow re-encode (bomb/deflate protection), never served as HTML.
- Indexed/generated code is **never executed** on the API server; previews run
  in an isolated container with network disabled by default.
- Auth: rate-limited endpoints (Redis or in-memory), security headers
  (CSP, HSTS, X-Content-Type-Options, Referrer-Policy), request IDs.
- Errors: generic messages to clients; stack traces stay in server logs.
- Secrets: `.env` never committed (see `.env.example`); rotate on exposure.

## Dependency hygiene

- One lockfile per ecosystem; CI installs frozen/immutable.
- Audit before release (`npm audit`, `pip audit`/`ruff`); triage by
  reachability, fix critical/high in runtime paths immediately.
