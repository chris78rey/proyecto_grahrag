/** Cliente tipado del API backend FastAPI. */
import type {
  DocumentItem,
  Member,
  Organization,
  QueryResponse,
  TokenResponse,
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("grahrag_token");
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = (await res.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      // cuerpo no JSON
    }
    throw new ApiError(res.status, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

export const api = {
  loginGoogle(email: string): Promise<TokenResponse> {
    return request<TokenResponse>("/auth/google", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
  },

  me(): Promise<{ id: number; email: string; is_superadmin: boolean; created_at: string }> {
    return request("/auth/me");
  },

  createOrganization(name: string): Promise<Organization> {
    return request<Organization>("/organizations", {
      method: "POST",
      body: JSON.stringify({ name }),
    });
  },

  listOrganizations(): Promise<Organization[]> {
    return request<Organization[]>("/organizations");
  },

  listMembers(orgId: number): Promise<Member[]> {
    return request<Member[]>(`/organizations/${orgId}/members`);
  },

  inviteMember(orgId: number, email: string, role: "member" | "admin"): Promise<unknown> {
    return request(`/organizations/${orgId}/invitations`, {
      method: "POST",
      body: JSON.stringify({ email, role }),
    });
  },

  async listDocuments(orgId: number): Promise<DocumentItem[]> {
    return request<DocumentItem[]>(`/organizations/${orgId}/documents`);
  },

  async uploadDocument(orgId: number, file: File): Promise<DocumentItem> {
    const token = getToken();
    const form = new FormData();
    form.append("file", file);
    const headers: Record<string, string> = {};
    if (token) headers["Authorization"] = `Bearer ${token}`;
    const res = await fetch(`${API_URL}/organizations/${orgId}/documents`, {
      method: "POST",
      body: form,
      headers,
    });
    if (!res.ok) {
      throw new ApiError(res.status, (await res.json().catch(() => ({ detail: res.statusText }))).detail);
    }
    return res.json() as Promise<DocumentItem>;
  },

  deleteDocument(orgId: number, documentId: number): Promise<void> {
    return request<void>(`/organizations/${orgId}/documents/${documentId}`, {
      method: "DELETE",
    });
  },

  async runQuery(orgId: number, question: string): Promise<QueryResponse> {
    return request<QueryResponse>(`/organizations/${orgId}/queries`, {
      method: "POST",
      body: JSON.stringify({ question }),
    });
  },
};
