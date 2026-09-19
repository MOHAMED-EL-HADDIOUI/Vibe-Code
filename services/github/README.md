# service: github

Implementation: `scripts/index_github.py` + `POST /api/v1/index/github`.

Public-repo indexing via the GitHub API (token raises limits): React/Next.js/
Vue/Svelte/Tailwind/shadcn signals, owner/stars/forks/license/language,
component-file extraction with structural relevance (spec §11).
