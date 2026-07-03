// Typed client for the NexusAI HTTP API. Requests are proxied via /api (see
// next.config.mjs) to the FastAPI backend.

export interface TokenView {
  access_token: string;
  expires_at: string;
  token_type: string;
}

export interface WorkflowRunView {
  id: string;
  graph_name: string;
  status: string;
  error: string | null;
  outputs: Record<string, unknown>;
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init.headers ?? {}) },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = body?.error?.detail ?? response.statusText;
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export function register(email: string, displayName: string, password: string) {
  return request("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, display_name: displayName, password }),
  });
}

export function login(email: string, password: string): Promise<TokenView> {
  return request<TokenView>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function startWorkflow(
  token: string,
  projectId: string,
  graphName: string,
  inputs: Record<string, unknown>,
): Promise<WorkflowRunView> {
  return request<WorkflowRunView>("/workflows", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify({ project_id: projectId, graph_name: graphName, inputs }),
  });
}
