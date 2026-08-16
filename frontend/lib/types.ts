/** Tipos del API backend (espejo de los schemas FastAPI). */
export interface User {
  id: number;
  email: string;
  is_superadmin: boolean;
  created_at: string;
}

export interface Organization {
  id: number;
  name: string;
  plan: "free" | "intermediate" | "plus";
}

export interface Member {
  user: User;
  role: "owner" | "admin" | "member";
}

export interface Invitation {
  id: number;
  email: string;
  role: "owner" | "admin" | "member";
  status: string;
  expires_at: string;
}

export interface DocumentItem {
  id: number;
  filename: string;
  content_type: string;
  size_bytes: number;
  status: "pending" | "extracting" | "vector_processing" | "vector_ready" | "graph_processing" | "ready" | "failed" | string;
  processing_stage?: string | null;
  error_type?: string | null;
  error_message?: string | null;
  timings?: Record<string, number> | null;
  created_at: string;
}

export interface QueryResponse {
  answer: string | null;
  warning: string | null;
  citations: string[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}
