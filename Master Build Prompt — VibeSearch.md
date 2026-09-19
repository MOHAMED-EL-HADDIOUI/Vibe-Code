# Build VibeSearch — Multimodal UI & Code Search Engine

## 0. Mission

Build a production-grade open-source search engine called **VibeSearch**.

VibeSearch is a multimodal search engine for developers and designers.

A user can:

1. Upload a screenshot of a website, application, dashboard, landing page, or UI component.
2. Describe the desired UI in natural language.
3. Paste a URL.
4. Search using an existing image.
5. Search using visual characteristics such as:
   - minimal
   - glassmorphism
   - brutalist
   - dark SaaS
   - Apple-like
   - fintech
   - developer-tool
   - editorial
   - dashboard
   - futuristic
   - cyberpunk
   - enterprise
   - mobile-first

The system analyzes the visual input, searches a large indexed corpus of UI implementations, and returns the closest matches.

The important difference from a normal search engine:

> VibeSearch searches for **how an interface looks and is constructed**, not only what its text says.

The end product should feel like:

**Google Images + GitHub Search + shadcn registry + Dribbble + reverse image search + AI code generation**

for web interfaces.

---

# 1. Product Name

Primary name:

**VibeSearch**

Tagline:

> Search the web by interface.

Alternative internal terminology:

- Visual Query
- Vibe Fingerprint
- UI Fingerprint
- Component Fingerprint
- Code Fingerprint
- Similarity Search
- UI Genome

Do NOT brand the application as a generic "AI screenshot-to-code" product.

The core positioning is:

> **A search engine for finding the closest existing UI implementations from visual input.**

---

# 2. Core User Experience

The homepage should immediately communicate the product.

Hero:

```text
Find the interface you're looking for.

Search the web by screenshot, vibe, component,
or code.

[ Upload screenshot ] [ Paste URL ] [ Describe UI ]

                      or

Drop an image here
```

Example searches:

```text
"dark analytics dashboard with glass cards"

"minimal AI landing page with large typography"

"dashboard sidebar like Linear"

"glassmorphism pricing table"

"modern developer documentation"

"3D futuristic SaaS hero"
```

Below the hero, display example searches as visual cards.

---

# 3. Main Product Flow

## Flow A — Screenshot Search

User uploads:

```text
screenshot.png
```

Backend performs:

```text
Image
  ↓
Image preprocessing
  ↓
Vision analysis
  ↓
UI segmentation
  ↓
VLM description
  ↓
Visual embedding
  ↓
Layout embedding
  ↓
Component detection
  ↓
Style fingerprint
  ↓
Hybrid retrieval
  ↓
Reranking
  ↓
Results
```

Result page:

```text
Screenshot
      ↓
Detected UI
      ↓
Similar interfaces
      ↓
Repositories
      ↓
Components
      ↓
Code
      ↓
Live previews
      ↓
Design references
```

---

# 4. Search Modes

Implement four search modes.

## Mode 1 — Image

Input:

```text
PNG
JPG
WEBP
```

Return visually similar interfaces.

---

## Mode 2 — Text

Example:

```text
"dark modern developer dashboard with left sidebar and command palette"
```

Convert text into embeddings.

Search:

```text
text embedding
+
visual metadata
+
component metadata
```

---

## Mode 3 — URL

User submits:

```text
https://example.com
```

System uses Playwright to inspect the page.

Extract:

- screenshot
- viewport screenshots
- DOM
- CSS
- fonts
- colors
- spacing
- component hierarchy
- links
- metadata
- scripts
- framework signals

Then index the page.

---

## Mode 4 — Image + Text

Example:

Upload screenshot and write:

```text
"Find implementations like this but using Tailwind."
```

Fuse image and text embeddings.

---

# 5. Search Engine Architecture

Use a hybrid retrieval architecture.

Do NOT rely on one embedding.

Every indexed UI should have multiple representations.

For each page/component create:

```text
visual_embedding
semantic_embedding
layout_embedding
component_embedding
code_embedding
style_embedding
text_embedding
```

Conceptual vector:

```text
UI =
{
    visual,
    semantic,
    structure,
    layout,
    components,
    typography,
    color,
    spacing,
    code,
    framework
}
```

---

# 6. Vision Pipeline

Use a modern vision-language model abstraction.

Create an interface:

```python
class VisionProvider:
    async def analyze(image) -> UIAnalysis:
        ...

    async def embed(image) -> list[float]:
        ...
```

Providers should be pluggable.

Support:

- local Hugging Face models
- OpenAI-compatible APIs
- Qwen-VL class models
- SigLIP
- CLIP
- future providers

Do NOT hard-code the application to one model vendor.

---

# 7. UI Analysis Schema

The VLM should produce structured JSON.

Example:

```json
{
  "page_type": "dashboard",
  "layout": {
    "structure": "sidebar + header + content",
    "columns": 2,
    "sidebar": true,
    "header": true,
    "footer": false,
    "responsive": "unknown"
  },
  "components": [
    {
      "type": "sidebar",
      "confidence": 0.98
    },
    {
      "type": "navbar",
      "confidence": 0.94
    },
    {
      "type": "metric_cards",
      "count": 4,
      "confidence": 0.91
    },
    {
      "type": "chart",
      "confidence": 0.89
    }
  ],
  "style": {
    "theme": "dark",
    "visual_style": [
      "minimal",
      "modern",
      "saas"
    ],
    "border_radius": "medium",
    "shadow": "subtle",
    "glassmorphism": false
  },
  "colors": [
    "#0B0B0F",
    "#17171D",
    "#FFFFFF",
    "#8B5CF6"
  ],
  "typography": {
    "heading_weight": 700,
    "body_weight": 400,
    "density": "compact"
  },
  "spacing": {
    "density": "medium"
  }
}
```

Persist this analysis.

---

# 8. UI Segmentation

Do not treat the screenshot as one image only.

Detect regions:

```text
page
 ├── navbar
 ├── hero
 │    ├── heading
 │    ├── paragraph
 │    └── CTA
 ├── feature-grid
 ├── pricing
 └── footer
```

Each region should optionally receive:

```text
region screenshot
region bounding box
region embedding
component type
semantic description
```

This enables component-level search.

---

# 9. Screenshot-to-Component Search

A user should be able to crop only:

```text
button
card
navbar
sidebar
pricing card
login form
hero
table
modal
```

and search for similar components.

Add:

```text
Search full page
Search component
```

---

# 10. Dataset / Index

Build a crawler/indexer architecture.

Sources should include legally indexable/public material.

Initial sources:

```text
GitHub repositories
public websites
open-source component libraries
public component registries
public design showcases
documentation sites
```

Do NOT blindly scrape paid or restricted content.

Respect:

- robots.txt
- rate limits
- terms of service
- licenses
- attribution
- copyright
- API limits

For GitHub, use the GitHub API when possible.

---

# 11. GitHub Indexer

Build:

```text
services/indexer/github
```

Search public repositories containing:

```text
React
Next.js
Vue
Svelte
HTML
Tailwind
shadcn
Radix
Material UI
Chakra
Ant Design
Bootstrap
CSS
```

Extract:

```text
repository
owner
stars
forks
license
language
framework
package.json
README
source files
component files
screenshots
```

Prioritize repositories that contain actual UI implementations.

---

# 12. Website Crawler

Build:

```text
services/crawler
```

Use Playwright.

For every page:

1. Open URL.
2. Wait for network idle.
3. Capture desktop screenshot.
4. Capture tablet screenshot.
5. Capture mobile screenshot.
6. Extract DOM.
7. Extract computed styles.
8. Extract visible text.
9. Detect semantic HTML.
10. detect interactive elements.
11. Detect framework.
12. Detect CSS framework.
13. Store normalized representation.

Example:

```json
{
  "url": "...",
  "title": "...",
  "framework": "Next.js",
  "css_framework": "Tailwind",
  "screenshot": "...",
  "mobile_screenshot": "...",
  "dom_snapshot": "...",
  "components": []
}
```

---

# 13. DOM Extraction

Build a DOM parser.

Normalize:

```html
<div class="...">
```

into a semantic representation.

Example:

```json
{
  "node": "card",
  "children": [
    {
      "node": "image"
    },
    {
      "node": "heading"
    },
    {
      "node": "paragraph"
    },
    {
      "node": "button"
    }
  ]
}
```

The goal is not to preserve arbitrary HTML.

The goal is to understand UI structure.

---

# 14. CSS Extraction

Extract:

```text
display
position
width
height
padding
margin
gap
border
border-radius
box-shadow
background
color
font
font-size
font-weight
line-height
grid
flex
```

Normalize styles into design tokens.

Example:

```json
{
  "colors": {},
  "spacing": {},
  "radii": {},
  "typography": {},
  "shadows": {},
  "layout": {}
}
```

---

# 15. UI Fingerprint

Every indexed interface must receive a deterministic fingerprint.

Example:

```json
{
  "page_type": "landing_page",
  "layout": "navbar+hero+feature_grid+footer",
  "density": "medium",
  "theme": "dark",
  "radius": "large",
  "typography": "display",
  "visual_style": [
    "minimal",
    "premium",
    "saas"
  ],
  "components": [
    "navbar",
    "hero",
    "button",
    "card",
    "feature_grid"
  ]
}
```

Use this for symbolic similarity.

---

# 16. Vector Database

Use:

**Qdrant**

for the first implementation.

Collections:

```text
ui_pages
ui_components
ui_repositories
ui_code
ui_screenshots
```

Payload should contain:

```json
{
  "id": "...",
  "source": "github",
  "url": "...",
  "repository": "...",
  "license": "MIT",
  "framework": "Next.js",
  "css_framework": "Tailwind",
  "component_type": "card",
  "visual_style": [],
  "tags": [],
  "embedding_model": "...",
  "created_at": "..."
}
```

---

# 17. Search Strategy

Do not perform only:

```text
nearest_vector()
```

Implement hybrid search.

Pipeline:

```text
Candidate Generation
        ↓
Vector Search
        +
Keyword Search
        +
Metadata Search
        +
Structural Search
        ↓
Candidate Merge
        ↓
Reranker
        ↓
Final Results
```

---

# 18. Similarity Score

Build a weighted similarity function.

Example:

```text
final_score =
    0.35 * visual_similarity
  + 0.20 * layout_similarity
  + 0.15 * component_similarity
  + 0.10 * semantic_similarity
  + 0.08 * style_similarity
  + 0.07 * code_similarity
  + 0.05 * metadata_similarity
```

Make weights configurable.

Never hard-code weights deep inside the codebase.

---

# 19. Reranking

Implement a reranking abstraction:

```python
class Reranker:
    async def rerank(query, candidates):
        ...
```

Initial reranker can combine deterministic signals.

Later support:

- cross-encoder
- VLM relevance scoring
- LLM reranking

Return:

```json
{
  "match_score": 0.94,
  "visual_score": 0.97,
  "structure_score": 0.91,
  "style_score": 0.89
}
```

---

# 20. Search Result Card

Each result must visually resemble a developer search result.

Show:

```text
┌─────────────────────────────┐
│                             │
│       UI Preview            │
│                             │
├─────────────────────────────┤
│ Dashboard / Analytics       │
│                             │
│ 94% visual match            │
│                             │
│ React · Tailwind · Next.js  │
│                             │
│ GitHub ⭐ 2.4k              │
│                             │
│ [Preview] [Code] [Source]   │
└─────────────────────────────┘
```

---

# 21. Result Page

Clicking a result opens:

```text
/inspect/:id
```

Layout:

```text
┌─────────────────────────────────────────────────────┐
│ Preview                                             │
│                                                     │
│             LIVE UI PREVIEW                         │
│                                                     │
├─────────────────────────────────────────────────────┤
│ Similarity                                          │
│                                                     │
│ Visual            96%                              │
│ Layout            91%                              │
│ Components        95%                              │
│ Style             89%                              │
├─────────────────────────────────────────────────────┤
│ Source                                              │
│                                                     │
│ GitHub                                              │
│ Framework: Next.js                                  │
│ CSS: Tailwind                                      │
│ License: MIT                                       │
└─────────────────────────────────────────────────────┘
```

---

# 22. Code Extraction

When possible, identify the actual implementation.

For GitHub sources:

Find relevant files:

```text
components/*
src/components/*
app/*
pages/*
```

Use structural relevance.

Example:

```text
Screenshot
    ↓
Detected "pricing card"
    ↓
Search repository
    ↓
Find PricingCard.tsx
    ↓
Extract component
```

Return:

```tsx
export function PricingCard() {
  ...
}
```

---

# 23. Code Tab

Result page should have:

```text
Preview | Code | Structure | Styles | Source
```

Code viewer:

- syntax highlighting
- line numbers
- copy button
- file path
- language
- framework
- dependency detection

---

# 24. Generated Reconstruction

Provide a secondary feature:

```text
Recreate this UI
```

The system generates:

```text
React
Next.js
Tailwind
```

from the screenshot.

Important:

Generated code MUST be visually validated.

Pipeline:

```text
Screenshot
   ↓
VLM
   ↓
Generate React
   ↓
Render with Playwright
   ↓
Screenshot
   ↓
Compare with target
   ↓
Calculate visual diff
   ↓
Improve code
   ↓
Repeat
```

Use an iterative visual optimization loop.

---

# 25. Visual Validation

Implement:

```text
services/visual-eval
```

Compare:

```text
target.png
generated.png
```

Calculate:

```text
SSIM
LPIPS
CLIP similarity
pixel difference
layout difference
```

Create:

```text
visual_score
```

Example:

```text
Initial render: 68%
Iteration 1:    79%
Iteration 2:    87%
Iteration 3:    93%
```

Stop when:

```text
score >= configurable_threshold
```

or max iterations reached.

---

# 26. Code Generation Prompt

Create a structured internal prompt for code generation.

The model should receive:

```text
Target UI screenshot
UI analysis
detected components
layout structure
design tokens
framework requirement
CSS requirement
```

Output:

```text
files
dependencies
code
```

Not one enormous HTML string.

---

# 27. Supported Generation Targets

Initial:

```text
React + Tailwind
Next.js + Tailwind
```

Architecture should make it possible to add:

```text
Vue
Svelte
HTML/CSS
React Native
```

later.

---

# 28. "Vibe" Query Engine

The user should be able to describe an interface abstractly.

Example:

```text
"Make it feel like Linear meets Arc,
but more futuristic and less corporate."
```

Convert the text into a structured vibe representation.

Example:

```json
{
  "references": [
    "Linear",
    "Arc"
  ],
  "style": [
    "minimal",
    "premium",
    "dark",
    "futuristic"
  ],
  "density": "compact",
  "personality": "technical",
  "corporate": false
}
```

Do not rely entirely on literal keyword matching.

---

# 29. Vibe Vocabulary

Build a controlled vocabulary.

Categories:

```text
Aesthetic
Typography
Density
Motion
Color
Shape
Layout
Personality
Industry
Era
```

Example:

```text
glass
brutalist
editorial
neo-brutalist
minimal
maximalist
premium
playful
technical
futuristic
retro
cyberpunk
luxury
enterprise
consumer
experimental
```

---

# 30. Component Taxonomy

Create a normalized component ontology.

Initial taxonomy:

```text
navbar
sidebar
hero
button
input
search
card
pricing_card
feature_card
table
data_table
chart
stat
metric
avatar
badge
tag
tabs
accordion
modal
dialog
drawer
dropdown
tooltip
toast
pagination
footer
login
signup
form
profile
timeline
calendar
command_palette
navigation
breadcrumb
```

Add extensibility.

---

# 31. Frontend

Use:

```text
Next.js
TypeScript
Tailwind CSS
shadcn/ui
Framer Motion
```

Use a premium developer-tool visual language.

Design inspiration:

```text
Linear
Vercel
Raycast
Arc
Perplexity
GitHub
```

Do NOT copy their branding.

---

# 32. Frontend Information Architecture

Routes:

```text
/
 /search
 /search/[query]
 /inspect/[id]
 /component/[id]
 /repo/[id]
 /generate
 /collections
 /dashboard
 /settings
```

---

# 33. Homepage Design

The homepage should be visually impressive.

Requirements:

- dark/light mode
- animated search interface
- drag-and-drop image upload
- image preview
- example searches
- animated result previews
- keyboard shortcuts
- command palette
- responsive layout

Hero animation:

```text
UPLOAD SCREENSHOT
        ↓
ANALYZING UI...
        ↓
DETECTING COMPONENTS...
        ↓
SEARCHING 2.4M INTERFACES...
        ↓
MATCH FOUND
```

---

# 34. Search Interface

Create a unified search bar.

Features:

```text
[Image] [Text] [URL]
```

Keyboard:

```text
Ctrl/Cmd + K
```

Search modes:

```text
Visual
Code
Components
Websites
Repositories
```

Filters:

```text
Framework
CSS
Component
Style
License
Stars
Source
Similarity
```

---

# 35. Search Results UX

Support:

```text
Grid
List
Compare
```

Allow users to select multiple results.

Example:

```text
Compare 3 results
```

Then display:

```text
visual similarity
layout
framework
component composition
license
GitHub stars
code similarity
```

---

# 36. Image Upload

Implement:

```text
drag & drop
clipboard paste
file picker
camera/image input where available
```

Validate:

```text
max file size
supported MIME types
dimensions
corrupt images
```

Generate thumbnail.

Never expose raw filesystem paths.

---

# 37. Backend

Use:

```text
Python
FastAPI
Pydantic
asyncio
```

Services:

```text
api
search
vision
embeddings
crawler
indexer
code-analysis
generation
visual-evaluation
```

---

# 38. API Design

Build REST endpoints.

Examples:

```http
POST /api/v1/search/image
POST /api/v1/search/text
POST /api/v1/search/url
POST /api/v1/search/hybrid

GET /api/v1/results/:id

POST /api/v1/analyze/image

POST /api/v1/generate

POST /api/v1/evaluate

POST /api/v1/crawl
```

---

# 39. Search API Response

Example:

```json
{
  "query_id": "q_123",
  "mode": "image",
  "analysis": {},
  "results": [
    {
      "id": "ui_123",
      "score": 0.947,
      "visual_score": 0.96,
      "layout_score": 0.93,
      "component_score": 0.95,
      "title": "Analytics Dashboard",
      "source": "github",
      "framework": "Next.js",
      "css": "Tailwind",
      "preview_url": "...",
      "repository_url": "...",
      "license": "MIT"
    }
  ]
}
```

---

# 40. Storage

Use:

```text
PostgreSQL
```

for metadata.

Use:

```text
Qdrant
```

for vectors.

Use:

```text
Redis
```

for:

- caching
- queues
- rate limiting
- job states

Use object storage for:

```text
screenshots
cropped regions
generated previews
crawl artifacts
```

Support S3-compatible storage.

For local development use MinIO.

---

# 41. Background Jobs

Crawler and embedding operations MUST NOT block HTTP requests.

Use a queue architecture.

Possible implementation:

```text
Redis
+
Celery / Dramatiq / Arq
```

Choose one and isolate it behind:

```python
JobQueue
```

Jobs:

```text
crawl_page
extract_dom
extract_styles
generate_screenshot
analyze_ui
generate_embedding
index_document
generate_code
visual_evaluation
```

---

# 42. Repository Structure

Use a monorepo.

Example:

```text
vibesearch/
│
├── apps/
│   ├── web/
│   │   ├── app/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── lib/
│   │   └── tests/
│   │
│   └── api/
│       ├── app/
│       │   ├── api/
│       │   ├── core/
│       │   ├── models/
│       │   ├── services/
│       │   └── main.py
│       └── tests/
│
├── services/
│   ├── crawler/
│   ├── indexer/
│   ├── vision/
│   ├── embeddings/
│   ├── retrieval/
│   ├── reranking/
│   ├── code-analysis/
│   ├── generation/
│   └── visual-eval/
│
├── packages/
│   ├── ui-schema/
│   ├── shared-types/
│   └── config/
│
├── infra/
│   ├── docker/
│   ├── compose/
│   ├── k8s/
│   └── terraform/
│
├── scripts/
│
├── docs/
│
└── README.md
```

Keep service boundaries clean.

---

# 43. Type Safety

Frontend:

```text
TypeScript strict mode
```

Backend:

```text
Python typing
Pydantic
mypy or pyright
```

Generate OpenAPI and use typed client generation where practical.

Do not duplicate API contracts manually.

---

# 44. Security

The crawler and generated-code renderer execute untrusted content.

Treat them as hostile.

Implement:

```text
sandboxed browser execution
network restrictions
resource limits
timeouts
process isolation
container isolation
URL validation
SSRF protection
malicious HTML handling
file upload validation
rate limiting
```

Do not allow arbitrary internal network access from crawled URLs.

Block:

```text
localhost
127.0.0.1
169.254.169.254
private RFC1918 networks
cloud metadata endpoints
```

and other dangerous internal targets.

---

# 45. Code Execution Sandbox

Never execute indexed repository code directly on the API server.

Generated UI previews should run in an isolated environment.

Use:

```text
container sandbox
CPU limits
memory limits
execution timeout
network disabled by default
```

---

# 46. Licensing

Every result should display its source and license when available.

Example:

```text
MIT
Apache-2.0
GPL-3.0
Unknown
```

For generated code:

```text
Generated reconstruction based on visual analysis.
Verify source licenses before reusing third-party implementations.
```

Never imply that visual similarity grants a user rights to proprietary code.

---

# 47. Database Models

Create models for:

```text
User
Project
SearchQuery
SearchResult
UIPage
UIComponent
Repository
RepositoryFile
Screenshot
Embedding
UIAnalysis
CrawlJob
GenerationJob
EvaluationRun
Collection
SavedItem
```

Add appropriate indexes.

---

# 48. UIPage Model

Example:

```text
id
source
url
title
description
framework
css_framework
license
repository_id
screenshot_url
mobile_screenshot_url
dom_hash
visual_fingerprint
style_fingerprint
layout_fingerprint
created_at
updated_at
```

---

# 49. UIComponent Model

Example:

```text
id
page_id
component_type
bbox
screenshot_url
dom_selector
semantic_description
visual_embedding_id
code_reference
style_tokens
```

---

# 50. Search Analytics

Track anonymized product metrics:

```text
searches
query type
result clicks
result saves
result previews
generation requests
visual similarity feedback
```

Provide:

```text
Was this result useful?
👍
👎
```

Use this to improve ranking.

---

# 51. Feedback Learning

Record:

```text
query
candidate
clicked
saved
copied
generated
liked
```

Later use these interactions to train/improve reranking.

Do not make ML training mandatory for MVP.

---

# 52. Evaluation Dataset

Create a benchmark dataset.

Example:

```text
queries/
  q001.png
  q002.png
  q003.png
```

Each query has known relevant results.

Evaluate:

```text
Recall@5
Recall@10
MRR
NDCG
visual similarity
component accuracy
```

---

# 53. Test Strategy

Minimum coverage:

### Frontend

```text
unit tests
component tests
search interaction tests
upload tests
Playwright E2E
```

### Backend

```text
unit tests
API tests
crawler tests
embedding tests
ranking tests
schema tests
security tests
```

### AI

Use mocked providers.

Never require external AI APIs for the test suite.

---

# 54. Mock AI Provider

Create:

```python
MockVisionProvider
MockEmbeddingProvider
MockReranker
```

Allow:

```text
USE_MOCK_AI=true
```

This means CI can run without API keys.

---

# 55. Local Development

Provide one-command startup.

Example:

```bash
git clone ...
cd vibesearch

cp .env.example .env

docker compose up -d

pnpm install

pnpm dev
```

Expected local stack:

```text
Next.js
FastAPI
PostgreSQL
Redis
Qdrant
MinIO
```

---

# 56. Docker

Create:

```text
Dockerfile.web
Dockerfile.api
Dockerfile.worker
Dockerfile.crawler
```

and:

```text
docker-compose.yml
docker-compose.dev.yml
```

---

# 57. Environment Variables

Create:

```text
.env.example
```

Include:

```text
DATABASE_URL=
REDIS_URL=
QDRANT_URL=
S3_ENDPOINT=
S3_BUCKET=
S3_ACCESS_KEY=
S3_SECRET_KEY=

OPENAI_API_KEY=
ANTHROPIC_API_KEY=

VISION_PROVIDER=
EMBEDDING_PROVIDER=
EMBEDDING_MODEL=

GITHUB_TOKEN=

NEXT_PUBLIC_API_URL=
```

No secrets in repository.

---

# 58. Observability

Implement:

```text
structured logging
request IDs
job IDs
metrics
traces
```

Use OpenTelemetry-compatible architecture.

Metrics:

```text
search_latency
embedding_latency
crawl_latency
reranking_latency
generation_latency
queue_depth
cache_hit_rate
```

---

# 59. Caching

Cache:

```text
image hashes
embeddings
URL crawls
VLM analysis
search results
```

Use Redis.

Avoid recomputing identical screenshot embeddings.

---

# 60. Deduplication

Different sources can contain the same UI.

Detect duplicate pages/components with:

```text
URL canonicalization
DOM hashing
visual similarity
image hash
repository fingerprint
```

Cluster duplicates.

Show:

```text
Same interface found in 7 sources
```

---

# 61. Search Result Explainability

Every result should explain why it matched.

Example:

```text
Why this matched

✓ Same two-column structure
✓ Similar sidebar geometry
✓ Similar dark palette
✓ Similar card composition
✓ Similar typography scale
✓ Similar component hierarchy
```

This is an important differentiator.

---

# 62. Visual Diff Viewer

Implement:

```text
Target
Candidate
Overlay
Difference
```

Modes:

```text
side-by-side
50/50 slider
overlay
heatmap
```

This helps users understand similarity.

---

# 63. Collections

Users can save:

```text
interfaces
components
repositories
searches
```

Create:

```text
Collections
```

Example:

```text
My SaaS inspiration
Dashboard ideas
AI agent interfaces
Landing pages
Navigation systems
```

---

# 64. Browser Extension — Phase 2

Prepare architecture for:

```text
Chrome extension
```

User right-click:

```text
Search similar UI
```

Capture selected element.

Send it to VibeSearch.

Return:

```text
similar components
source repositories
code
```

Do not make the extension required for MVP.

---

# 65. Figma Integration — Phase 2

Support imported/public Figma references when technically and legally possible.

Normalize:

```text
Figma frame
component
style
layout
```

Future:

```text
Screenshot
→ VibeSearch
→ Similar implementation
→ Figma-compatible recreation
```

---

# 66. Browser Developer Tool — Phase 3

Future browser DevTools panel:

```text
Inspect UI
Search Similar
Find Source
Extract Component
Generate React
```

Example workflow:

```text
Inspect button
      ↓
Search VibeSearch
      ↓
Find 50 similar buttons
      ↓
Filter React + Tailwind
      ↓
Copy implementation
```

---

# 67. CLI — Phase 3

Create:

```bash
vibesearch search screenshot.png
```

and:

```bash
vibesearch search "dark futuristic dashboard"
```

Also:

```bash
vibesearch inspect https://example.com
```

and:

```bash
vibesearch generate screenshot.png --framework nextjs
```

---

# 68. Performance Requirements

For MVP search:

Target:

```text
text search < 1s
cached image search < 2s
uncached image analysis < 10s
```

Crawler jobs are asynchronous.

Do not block search requests on crawling.

---

# 69. Search Result Ranking UX

Allow users to change ranking:

```text
Most visually similar
Best code match
Most popular
Newest
Best open-source
```

Filters:

```text
React
Next.js
Vue
Svelte

Tailwind
shadcn
CSS
MUI
```

---

# 70. AI Cost Management

Do not invoke expensive VLMs unnecessarily.

Use:

```text
hash → cache → cheap model → expensive model only if necessary
```

Use embeddings for first-pass retrieval.

Use VLM only for:

```text
deep analysis
reranking
generation
```

Track cost per search.

---

# 71. API Rate Limiting

Implement:

```text
anonymous rate limit
authenticated rate limit
crawler rate limit
generation rate limit
```

Use Redis.

---

# 72. Demo Dataset

The MVP MUST ship with a small local dataset.

Include approximately:

```text
100+ pages
300+ components
50+ repositories
```

The demo dataset must work without external crawling.

This makes the project immediately demonstrable.

---

# 73. Seed Dataset

Create scripts:

```bash
pnpm seed
```

which performs:

```text
load demo metadata
load screenshots
generate embeddings
insert Qdrant vectors
insert PostgreSQL records
```

Use deterministic mock embeddings when real embedding providers are unavailable.

---

# 74. Demo Mode

Add:

```text
DEMO_MODE=true
```

In demo mode:

```text
no external credentials required
```

The user can upload an image and search the local index.

---

# 75. Admin Dashboard

Create:

```text
/admin
```

Show:

```text
indexed pages
indexed components
repositories
crawler jobs
failed jobs
embedding count
search volume
average latency
storage usage
```

---

# 76. Error Handling

Design polished error states.

Examples:

```text
Image too large
Unsupported image
No visually similar results
Crawler blocked
Invalid URL
Repository unavailable
Generation failed
Vision provider unavailable
```

Never expose stack traces to normal users.

---

# 77. Accessibility

Support:

```text
keyboard navigation
screen readers
focus states
ARIA
reduced motion
contrast
```

---

# 78. Responsive Design

The application itself must support:

```text
mobile
tablet
desktop
ultrawide
```

Search results must remain useful at smaller widths.

---

# 79. Command Palette

Implement:

```text
Ctrl/Cmd + K
```

Commands:

```text
Search screenshot
Search text
Search URL
Open collections
Toggle theme
Open settings
Keyboard shortcuts
```

---

# 80. Keyboard Shortcuts

Examples:

```text
Ctrl/Cmd + K → search
Ctrl/Cmd + U → upload
Ctrl/Cmd + Enter → execute search
Esc → close modal
```

---

# 81. UI Quality Bar

The application itself must demonstrate excellent UI engineering.

Avoid:

```text
generic SaaS dashboard
generic gradients
template-looking cards
excessive rounded rectangles
random animations
```

Use:

```text
precise spacing
strong typography
subtle motion
high information density
excellent hover states
intentional empty states
developer-centric aesthetics
```

---

# 82. Motion Design

Use motion sparingly.

Examples:

```text
image upload → analysis transition
search → results reveal
result hover → subtle preview zoom
similarity score → animated count
code panel → smooth transitions
```

Use reduced-motion preference.

---

# 83. Architecture Principle

Keep the system modular.

The following must be replaceable:

```text
vision provider
embedding provider
vector database
LLM provider
reranker
job queue
object storage
```

Implement provider interfaces.

---

# 84. Provider Interfaces

Create abstractions:

```python
class VisionProvider:
    ...

class EmbeddingProvider:
    ...

class RerankingProvider:
    ...

class LLMProvider:
    ...

class ObjectStorage:
    ...

class SearchIndex:
    ...

class JobQueue:
    ...
```

Do not couple business logic directly to vendor SDKs.

---

# 85. Observability of AI Pipeline

Expose an internal debug mode:

```text
Search ID
↓
Image hash
↓
VLM analysis
↓
Embedding IDs
↓
Candidate IDs
↓
Similarity scores
↓
Reranking
↓
Final results
```

This makes the system easy to debug.

---

# 86. Search Debug Panel

Admin/debug mode should show:

```text
Query embedding
Top 50 candidate scores
Score breakdown
Reranking changes
Metadata filters
Latency per stage
Token usage
Estimated cost
```

---

# 87. Database Migrations

Use migrations.

Never manually modify production schemas.

---

# 88. Documentation

Create excellent docs:

```text
README.md
ARCHITECTURE.md
CONTRIBUTING.md
SECURITY.md
LICENSE
docs/getting-started.md
docs/search-engine.md
docs/crawler.md
docs/vision.md
docs/embeddings.md
docs/ranking.md
docs/deployment.md
docs/evaluation.md
```

---

# 89. Architecture Diagram

README should include an architecture diagram similar to:

```text
                    ┌───────────────────┐
                    │      Browser      │
                    └─────────┬─────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │    Next.js Web    │
                    └─────────┬─────────┘
                              │
                              ▼
                    ┌───────────────────┐
                    │      FastAPI      │
                    └──────┬────┬───────┘
                           │    │
              ┌────────────┘    └─────────────┐
              ▼                               ▼
       ┌──────────────┐               ┌──────────────┐
       │ Vision Layer │               │ Search Layer │
       └──────┬───────┘               └──────┬───────┘
              │                              │
              ▼                              ▼
       ┌──────────────┐               ┌──────────────┐
       │  Embeddings  │               │    Qdrant    │
       └──────────────┘               └──────────────┘
                                             │
                         ┌───────────────────┘
                         ▼
                  ┌──────────────┐
                  │  PostgreSQL  │
                  └──────────────┘

Crawler → Playwright → Extractor → Embeddings → Qdrant
```

---

# 90. MVP Scope

DO NOT attempt to build every future feature immediately.

The MVP MUST contain:

## MVP-1

```text
✅ Next.js frontend
✅ FastAPI backend
✅ Image upload
✅ Text search
✅ URL search
✅ Screenshot analysis
✅ UI structured analysis
✅ CLIP/SigLIP-style visual embeddings
✅ Qdrant
✅ PostgreSQL
✅ Hybrid retrieval
✅ Result cards
✅ Search filters
✅ Result detail page
✅ Source URL
✅ GitHub source
✅ Code viewer
✅ Demo dataset
✅ Docker Compose
✅ Tests
```

Do NOT require:

```text
Chrome extension
Figma integration
mobile app
multi-region cloud
large-scale crawling
fine-tuned custom model
```

for MVP.

---

# 91. MVP Search Pipeline

Implement this exact flow first:

```text
User uploads screenshot
        ↓
Create SHA256 hash
        ↓
Check cache
        ↓
Vision analysis
        ↓
Generate image embedding
        ↓
Generate semantic representation
        ↓
Qdrant search
        ↓
Metadata filtering
        ↓
Weighted reranking
        ↓
Return top 20
        ↓
Frontend result grid
```

---

# 92. MVP Dataset Strategy

Do NOT start by crawling millions of pages.

Start with a curated index.

Target:

```text
100–1000 high-quality UI samples
```

Verify their source/license information.

The initial objective is:

> prove that screenshot → meaningful UI retrieval works.

Scale the crawler only after ranking quality is good.

---

# 93. MVP Search Quality

A screenshot search should NOT simply return color-similar screenshots.

For example:

Input:

```text
dark SaaS analytics dashboard
```

The results should approximately preserve:

```text
sidebar
top navigation
metric cards
chart region
dark theme
dense layout
```

Therefore structure-aware ranking is mandatory.

---

# 94. Future Intelligence

Prepare the codebase to eventually support:

```text
UI understanding models
visual-language agents
self-improving ranking
user preference embeddings
personalized search
style clustering
design-system detection
framework detection
component lineage
```

---

# 95. Build Order

The coding agent MUST implement in phases.

## Phase 1 — Foundation

Build:

```text
monorepo
Next.js
FastAPI
PostgreSQL
Qdrant
Redis
Docker
config
logging
tests
```

---

## Phase 2 — Basic Search

Build:

```text
text search
embedding provider
vector storage
hybrid search
result API
search UI
```

---

## Phase 3 — Screenshot Search

Build:

```text
upload
image preprocessing
vision analysis
visual embeddings
screenshot retrieval
```

---

## Phase 4 — UI Intelligence

Build:

```text
component detection
layout fingerprint
style fingerprint
component search
explainable ranking
```

---

## Phase 5 — Web Indexing

Build:

```text
Playwright crawler
DOM extraction
CSS extraction
screenshot capture
framework detection
indexing pipeline
```

---

## Phase 6 — GitHub Integration

Build:

```text
repository crawler
source extraction
license detection
component matching
code viewer
```

---

## Phase 7 — Reconstruction

Build:

```text
screenshot → React
render
visual evaluation
iterative improvement
```

---

# 96. Development Rules

The coding agent MUST:

1. Inspect the existing repository before modifying anything.
2. Preserve working functionality.
3. Use small, logically grouped commits or patches.
4. Write tests with each major feature.
5. Avoid placeholder implementations.
6. Avoid fake search results in production code.
7. Avoid hard-coded demo data outside the demo seed system.
8. Validate all external inputs.
9. Keep provider integrations replaceable.
10. Document architectural decisions.

---

# 97. Definition of Done

The project is considered complete only when:

```text
[ ] npm/pnpm install works
[ ] Docker Compose starts all services
[ ] frontend starts
[ ] backend starts
[ ] database migration works
[ ] Qdrant works
[ ] Redis works
[ ] image upload works
[ ] text search works
[ ] screenshot search works
[ ] results are visually useful
[ ] result detail pages work
[ ] source links work
[ ] code viewer works
[ ] filters work
[ ] demo seed works
[ ] tests pass
[ ] type checks pass
[ ] lint passes
[ ] README works for a fresh developer
```

---

# 98. Commands

The project should support:

```bash
pnpm dev
pnpm build
pnpm test
pnpm test:e2e
pnpm lint
pnpm typecheck
pnpm seed
pnpm crawl
pnpm index
```

For Python services:

```bash
uv run pytest
uv run ruff check .
uv run mypy .
```

Adjust commands to the final package manager/tooling selected by the implementation.

---

# 99. Final Product Standard

The final result should NOT feel like:

> "another AI demo."

It should feel like:

> **an actual search engine product for developers.**

The UI must be polished enough to publish publicly.

The architecture must be strong enough to evolve into:

```text
VibeSearch
    ↓
Visual UI Search
    ↓
Component Search
    ↓
Code Search
    ↓
Reverse Engineering
    ↓
AI UI Reconstruction
    ↓
Developer Browser Extension
    ↓
Design Intelligence Platform
```

---

# 100. Start Now

Before coding:

1. Inspect the repository.
2. Detect the current tech stack.
3. Produce a concise architecture plan.
4. Identify reusable existing code.
5. Create the monorepo/service boundaries.
6. Implement the MVP first.
7. Run tests continuously.
8. Launch the complete system locally.
9. Verify screenshot → search → results end-to-end.
10. Only then add advanced capabilities.

Do not stop at architecture diagrams.

Build the working product.

At the end provide:

```text
1. What was implemented
2. Repository structure
3. How the search pipeline works
4. How to run locally
5. Environment variables
6. Test results
7. Known limitations
8. Next recommended engineering steps
```

The first milestone is:

> **Upload a screenshot → analyze it → search a real indexed UI dataset → return visually and structurally similar interfaces with source/code information.**