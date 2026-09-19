// Shared frontend/backend-agnostic constants. Backend weights come from env.
export const SEARCH_WEIGHTS = {
  visual: 0.35,
  layout: 0.2,
  component: 0.15,
  semantic: 0.1,
  style: 0.08,
  code: 0.07,
  metadata: 0.05,
} as const;

export const FRAMEWORKS = ["React", "Next.js", "Vue", "Svelte", "HTML"] as const;
export const CSS_FRAMEWORKS = ["Tailwind", "shadcn", "CSS", "MUI", "Chakra", "Bootstrap"] as const;
export const LICENSES = ["MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause", "Unknown"] as const;

export const VIBE_VOCABULARY: Record<string, string[]> = {
  aesthetic: ["minimal", "maximalist", "brutalist", "neo-brutalist", "glass", "glassmorphism", "editorial", "premium", "playful", "experimental"],
  typography: ["display", "grotesk", "serif", "mono", "condensed"],
  density: ["compact", "comfortable", "spacious"],
  motion: ["static", "subtle", "expressive"],
  color: ["dark", "light", "duotone", "neon", "pastel", "monochrome"],
  shape: ["sharp", "rounded", "pill", "organic"],
  layout: ["sidebar", "topnav", "grid", "asymmetric", "single-column"],
  personality: ["technical", "friendly", "luxury", "corporate", "rebellious"],
  industry: ["fintech", "developer-tool", "saas", "ecommerce", "portfolio", "docs"],
  era: ["retro", "y2k", "modern", "futuristic", "cyberpunk"],
};
