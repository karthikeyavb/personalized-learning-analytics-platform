const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000/ws/updates/";

export type AuthPayload = {
  access: string;
  refresh: string;
  user: {
    id: number;
    role: "student" | "teacher" | "admin";
    display_name: string;
    email: string;
  };
};

export async function apiFetch<T>(path: string, token?: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init?.headers || {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || "Request failed");
  }

  return response.json();
}

export async function login(username: string, password: string): Promise<AuthPayload> {
  return apiFetch<AuthPayload>("/api/auth/login/", undefined, {
    method: "POST",
    body: JSON.stringify({ username, password })
  });
}

export function connectLiveUpdates(onMessage: (payload: unknown) => void) {
  const socket = new WebSocket(WS_URL);
  socket.onmessage = (event) => onMessage(JSON.parse(event.data));
  return socket;
}
