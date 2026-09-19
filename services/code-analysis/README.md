# service: code-analysis

Implementation: `apps/api/app/api/v1/inspect.py` (`GET /code/{page_id}`) +
`scripts/index_github.py`.

Structural file matching (screenshot → detected component → `PricingCard.tsx`
etc.), syntax-highlighted viewer with copy/file-path/deps (spec §22-23).
