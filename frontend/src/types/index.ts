export type Role = "admin" | "manager" | "analyst" | "viewer";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  is_email_verified: boolean;
}

export type DocumentStatus = "pending" | "processing" | "completed" | "failed" | "needs_review";

export interface DocumentSummary {
  id: string;
  original_filename: string;
  file_type: string;
  file_size_bytes: number | null;
  status: DocumentStatus;
  category_id: number | null;
  detected_language: string | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentDetail extends DocumentSummary {
  ocr_text_preview: string | null;
  download_url: string | null;
}

export interface DocumentListResponse {
  total: number;
  page: number;
  page_size: number;
  items: DocumentSummary[];
}

export interface DashboardCounts {
  total: number;
  pending: number;
  processing: number;
  completed: number;
  failed: number;
  needs_review: number;
}

export interface CategoryBreakdownItem {
  category: string;
  count: number;
}

export interface DashboardSummary {
  counts: DashboardCounts;
  category_breakdown: CategoryBreakdownItem[];
}

export interface SearchResultItem {
  document_id: string;
  original_filename: string;
  category_id: number | null;
  status: DocumentStatus;
  summary: string | null;
  relevance_score: number | null;
}

export interface SearchResponse {
  query: string;
  mode: "fulltext" | "semantic";
  total: number;
  results: SearchResultItem[];
}

export interface NotificationItem {
  id: string;
  type: "processing_complete" | "processing_failed";
  title: string;
  message: string | null;
  is_read: boolean;
  created_at: string;
}

export interface ReviewQueueItem {
  extraction_id: string;
  document_id: string;
  original_filename: string;
  confidence_score: number | null;
  extracted_fields: Record<string, unknown>;
  summary: string | null;
}

export interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role: Role;
  is_active: boolean;
  is_email_verified: boolean;
  created_at: string;
}
