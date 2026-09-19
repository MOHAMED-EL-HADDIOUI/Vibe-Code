// Canonical UI analysis schema — mirrors apps/api/app/schemas/ui.py.
// Single source of truth for TypeScript consumers; Python is authoritative.

export const PAGE_TYPES = [
  "landing_page", "dashboard", "docs", "pricing", "auth", "blog",
  "ecommerce", "portfolio", "admin", "settings", "profile", "feed", "unknown",
] as const;
export type PageType = (typeof PAGE_TYPES)[number];

export const COMPONENT_TYPES = [
  "navbar", "sidebar", "hero", "button", "input", "search", "card",
  "pricing_card", "feature_card", "table", "data_table", "chart", "stat",
  "metric", "metric_cards", "avatar", "badge", "tag", "tabs", "accordion",
  "modal", "dialog", "drawer", "dropdown", "tooltip", "toast", "pagination",
  "footer", "login", "signup", "form", "profile", "timeline", "calendar",
  "command_palette", "navigation", "breadcrumb", "feature_grid", "cta",
  "heading", "paragraph", "image", "logo",
] as const;
export type ComponentType = (typeof COMPONENT_TYPES)[number];

export const VISUAL_STYLES = [
  "minimal", "glass", "glassmorphism", "brutalist", "neo-brutalist", "editorial",
  "minimalist", "maximalist", "premium", "playful", "technical", "futuristic",
  "retro", "cyberpunk", "luxury", "enterprise", "consumer", "experimental",
  "modern", "saas", "dark", "light", "developer-tool", "fintech", "mobile-first",
] as const;

export interface ComponentDetection {
  type: string;
  confidence: number;
  count?: number;
  bbox?: [number, number, number, number];
}

export interface UIAnalysis {
  page_type: string;
  layout: {
    structure: string;
    columns: number;
    sidebar: boolean;
    header: boolean;
    footer: boolean;
    responsive: string;
  };
  components: ComponentDetection[];
  style: {
    theme: "dark" | "light" | "unknown";
    visual_style: string[];
    border_radius: string;
    shadow: string;
    glassmorphism: boolean;
  };
  colors: string[];
  typography: { heading_weight: number; body_weight: number; density: string };
  spacing: { density: string };
}

export interface Fingerprint {
  page_type: string;
  layout: string;
  density: string;
  theme: string;
  radius: string;
  typography: string;
  visual_style: string[];
  components: string[];
}

export interface ScoreBreakdown {
  match_score: number;
  visual_score: number;
  layout_score: number;
  component_score: number;
  semantic_score: number;
  style_score: number;
  code_score: number;
  why: string[];
}

export interface SearchResultItem extends ScoreBreakdown {
  id: string;
  title: string;
  source: string;
  framework: string;
  css: string;
  preview_url: string | null;
  repository_url: string | null;
  license: string;
  stars: number;
}
