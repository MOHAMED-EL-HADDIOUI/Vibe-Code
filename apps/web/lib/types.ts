// Mirrors apps/api/app/schemas (backend is authoritative; no manual drift).
export interface ComponentDetection {
  type: string;
  confidence: number;
  count?: number;
}

export interface UIAnalysis {
  page_type: string;
  layout: { structure: string; columns: number; sidebar: boolean; header: boolean; footer: boolean; responsive: string };
  components: ComponentDetection[];
  style: { theme: string; visual_style: string[]; border_radius: string; shadow: string; glassmorphism: boolean };
  colors: string[];
  typography: { heading_weight: number; body_weight: number; density: string };
  spacing: { density: string };
}

export interface SearchResultItem {
  id: string;
  match_score: number;
  visual_score: number;
  layout_score: number;
  component_score: number;
  semantic_score: number;
  style_score: number;
  code_score: number;
  why: string[];
  title: string;
  source: string;
  framework: string;
  css: string;
  preview_url: string | null;
  repository_url: string | null;
  license: string;
  stars: number;
}

export interface SearchResponse {
  query_id: string;
  mode: "image" | "text" | "url" | "hybrid";
  analysis: UIAnalysis | null;
  debug?: Record<string, unknown>;
  results: SearchResultItem[];
}

export interface SearchFilters {
  framework?: string;
  css?: string;
  component?: string;
  style?: string;
  license?: string;
  minStars?: number;
  source?: string;
  minSimilarity?: number;
}

export type ViewMode = "grid" | "list" | "compare";
export type SearchTab = "visual" | "code" | "components" | "websites" | "repositories";
