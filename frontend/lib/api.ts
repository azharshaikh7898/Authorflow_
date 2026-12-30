export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export function getKey(): string {
  try { return localStorage.getItem("apiKey") || process.env.NEXT_PUBLIC_DEMO_KEY || ""; } catch { return process.env.NEXT_PUBLIC_DEMO_KEY || ""; }
}
export function setKey(key: string) {
  try { localStorage.setItem("apiKey", key); } catch { /* storage blocked */ }
}

async function request(path: string, method = "GET", body?: unknown): Promise<Response> {
  let res: Response;
  try {
    res = await fetch(API_URL + path, {
      method,
      headers: { "X-API-Key": getKey(), ...(body ? { "Content-Type": "application/json" } : {}) },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Cannot reach the API. Is the backend running?");
  }
  if (!res.ok) {
    if (res.status === 401) throw new Error("Add a valid API key in Settings.");
    const data = await res.json().catch(() => ({}));
    throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
  }
  return res;
}

export async function api<T = any>(path: string, method = "GET", body?: unknown): Promise<T> {
  return (await request(path, method, body)).json();
}

export async function download(path: string, filename: string) {
  const blob = await (await request(path)).blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}
