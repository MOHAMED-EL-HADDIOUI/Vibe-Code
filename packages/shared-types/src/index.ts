export type SearchMode = "image" | "text" | "url" | "hybrid";
export type SearchTab = "visual" | "code" | "components" | "websites" | "repositories";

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

export interface SavedItem {
  id: string;
  kind: "interface" | "component" | "repository" | "search";
  refId: string;
  title: string;
  createdAt: string;
}

export interface Collection {
  id: string;
  name: string;
  items: SavedItem[];
  createdAt: string;
}
