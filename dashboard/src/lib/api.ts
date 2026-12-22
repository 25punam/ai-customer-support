const KEY = "dashboard-login";

export type AuthMode = "demo" | "admin";

export function saveLogin(username: string, password: string) {
    sessionStorage.setItem(KEY, btoa(`${username}:${password}`));
}

export function logout() {
    sessionStorage.removeItem(KEY);
}

export function isLoggedIn() {
    return sessionStorage.getItem(KEY) !== null;
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
    const token = sessionStorage.getItem(KEY);
    const headers: Record<string, string> = {
        "Content-Type": "application/json",
    };
    if (token) {
        headers.Authorization = `Basic ${token}`;
    }

    const response = await fetch(`/api${path}`, {
        ...init,
        headers: {
            ...headers,
            ...init.headers,
        },
    });
    if (response.status === 401) {
        logout();
        throw new Error("Wrong username or password");
    }
    if (!response.ok) {
        throw new Error(await response.text());
    }
    return response.json() as Promise<T>;
}

export async function fetchSession(): Promise<AuthMode> {
    try {
        const result = await api<{ mode: AuthMode }>("/session");
        return result.mode;
    } catch {
        return "demo";
    }
}